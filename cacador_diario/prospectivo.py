#!/usr/bin/env python3
"""Avaliação prospectiva do Caçador (FILA A3012/A3014). Rótulos só pela DATA-LIMITE real: para o lote congelado em D e a janela w,
usa o snapshot datado do BTS mais recente com data <= D+w (e >= D). Objetos já rotulados no snapshot de D (dia do congelamento) são excluídos
(rótulo pré-existente). Janela ainda imatura ou sem snapshot verificável => 'nao_avaliavel' (nunca usa rótulo atual). Cadeia ou hash quebrados
=> a avaliação é INVALIDADA (exit 2, nada é calculado). Sem retreino, sem gate.
Uso: python3 prospectivo.py [--dias 7,14,30] [--root /mnt/project-files] [--hoje YYYYMMDD]"""
import argparse, datetime as dt, gzip, hashlib, io, json, os, sys
import numpy as np, pandas as pd
EXO = "SLSN|TDE|IIn|Ibn|Icn|CSM|FBOT"
MAX_NAO_CHECADO = 0.10

def sha(f): return hashlib.sha256(open(f, "rb").read()).hexdigest()

def valida(d):
    """Retorna lista de erros (vazia = válido): cadeia do ledger, hash de cada pool e de cada snapshot."""
    err = []; led = f"{d}/LEDGER.jsonl"; prev = ""
    for i, l in enumerate(open(led).read().strip().splitlines()):
        e = json.loads(l)
        if e["anterior_sha256"] != prev: err.append(f"cadeia quebrada na linha {i+1}")
        prev = hashlib.sha256(l.encode()).hexdigest()
        pf = f"{d}/pool_{e['data']}.csv"
        if not os.path.exists(pf) or sha(pf) != e["pool_sha256"]: err.append(f"pool {e['data']} ausente/adulterado")
    sf = f"{d}/bts_snapshots/SNAPSHOTS.jsonl"
    if os.path.exists(sf):
        for l in open(sf).read().strip().splitlines():
            e = json.loads(l); f = f"{d}/bts_snapshots/bts_{e['data']}.csv.gz"
            if not os.path.exists(f) or sha(f) != e["sha256_gz"]: err.append(f"snapshot {e['data']} ausente/adulterado")
    return err

def snapshots(d):
    sf = f"{d}/bts_snapshots/SNAPSHOTS.jsonl"
    return sorted(json.loads(l)["data"] for l in open(sf).read().strip().splitlines()) if os.path.exists(sf) else []

def tipos(d, data):
    with gzip.open(f"{d}/bts_snapshots/bts_{data}.csv.gz", "rt") as g: b = pd.read_csv(g)
    return b.set_index("ZTFID")["type"]

def veto_incompleto(d, data):
    """Maior fração de objetos sem resposta do veto (Gaia, SIMBAD/NED) numa fonte, lida do ledger da rodada. None se não houver ledger."""
    f = f"{os.path.dirname(d)}/rodada_{data}/ledger_{data}.json"
    if not os.path.exists(f): return None
    fr = [x["nao_checados"] / x["consultados"] for x in json.load(open(f)) if x.get("etapa") == "filtro_conhecido" and x["consultados"]]
    return round(max(fr), 3) if fr else None

def resumo_por_versao(r):
    """Precisão@k somada por versão do Caçador e janela; lotes com veto incompleto ficam em grupo próprio."""
    if r is None or not len(r) or "topk_rotulados" not in r: return pd.DataFrame()
    a = r[r.estado == "avaliado"].copy()
    if not len(a): return pd.DataFrame()
    a["veto_ok"] = ~(a.veto_max_sem_checagem > MAX_NAO_CHECADO)
    g = a.groupby(["versao", "veto_ok", "janela_d"], as_index=False)[["topk_ztf", "topk_rotulados", "topk_exoticos"]].sum()
    g["precisao_at_k"] = (g.topk_exoticos / g.topk_rotulados.where(g.topk_rotulados > 0)).round(3)
    return g

def avalia(d, dias, hoje):
    err = valida(d)
    if err: return None, err
    snaps = snapshots(d); linhas = []
    for l in open(f"{d}/LEDGER.jsonl").read().strip().splitlines():
        e = json.loads(l); D = dt.datetime.strptime(e["data"], "%Y%m%d").date(); p = pd.read_csv(f"{d}/pool_{e['data']}.csv"); z = p[p.fonte == "ztf"]
        base_snap = next((s for s in snaps if s == e["data"]), None)
        pre = set(tipos(d, base_snap).dropna().index) if base_snap else set()   # rotulados já no congelamento
        for w in dias:
            lim = D + dt.timedelta(days=w); row = dict(data=e["data"], versao=e.get("versao", "0.4"), veto_max_sem_checagem=veto_incompleto(d, e["data"]), janela_d=w, data_limite=lim.isoformat())
            if hoje < lim: linhas.append({**row, "estado": "imaturo"}); continue
            cand = [s for s in snaps if e["data"] <= s <= lim.strftime("%Y%m%d")]
            if not base_snap or not cand: linhas.append({**row, "estado": "nao_avaliavel_sem_snapshot"}); continue
            s = cand[-1]; t = tipos(d, s); zz = z[~z.id.isin(pre)].copy()
            zz["tipo"] = zz.id.map(t); zz["rot"] = zz.tipo.notna(); zz["exo"] = zz.tipo.fillna("").str.contains(EXO); zk = zz[zz.no_top_k]
            linhas.append({**row, "estado": "avaliado", "snapshot": s, "pool_ztf_sem_pre_rotulo": len(zz), "rotulados": int(zz.rot.sum()),
                           "cobertura": round(float(zz.rot.mean()), 3) if len(zz) else None, "taxa_base_exo": round(float(zz[zz.rot].exo.mean()), 3) if zz.rot.any() else None,
                           "topk_ztf": len(zk), "topk_rotulados": int(zk.rot.sum()), "topk_exoticos": int(zk.exo.sum()),
                           "precisao_at_k": round(float(zk[zk.rot].exo.mean()), 3) if zk.rot.any() else None, "fallback_v03": e["fallback_v03"]})
    return pd.DataFrame(linhas), []

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--dias", default="7,14,30"); ap.add_argument("--root", default="/mnt/project-files"); ap.add_argument("--hoje", default=None); a = ap.parse_args()
    d = f"{a.root}/cacador_diario/prospectivo"
    if not os.path.exists(f"{d}/LEDGER.jsonl"): print("sem ledger"); return 1
    hoje = dt.datetime.strptime(a.hoje, "%Y%m%d").date() if a.hoje else dt.datetime.now(dt.timezone.utc).date()
    r, err = avalia(d, [int(x) for x in a.dias.split(",")], hoje)
    if err: print("AVALIAÇÃO INVALIDADA:", "; ".join(err)); return 2
    print(r.to_string(index=False)); r.to_csv(f"{d}/avaliacao_{hoje:%Y%m%d}.csv", index=False)
    g = resumo_por_versao(r)
    print("\nPor versão:\n" + g.to_string(index=False) if len(g) else "\nPor versão: nenhuma janela avaliada ainda.")
    ruins = r[r.veto_max_sem_checagem > MAX_NAO_CHECADO][["data", "veto_max_sem_checagem"]].drop_duplicates()
    for x in ruins.itertuples(): print(f"ATENÇÃO: lote {x.data} congelado com até {x.veto_max_sem_checagem:.0%} dos objetos sem checagem de veto numa fonte.")
    print("\nPrecisão só no horizonte (snapshot <= data-limite). Cobertura baixa: BTS rotula só objetos brilhantes; abstenção = sem rótulo, não negativo.")
    return 0
if __name__ == "__main__": sys.exit(main())
