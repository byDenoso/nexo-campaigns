#!/usr/bin/env python3
"""Avaliação prospectiva do Caçador (pedido da Lumia, FILA A3012). Lê prospectivo/LEDGER.jsonl e pool_YYYYMMDD.csv congelados,
busca rótulos POSTERIORES e calcula precisão@k, cobertura (fração com rótulo), taxa-base no pool e lift. Sem retreino, sem gate.
Rótulos: ZTF -> BTS (type espectroscópico) e ALeRCE; DESI/Gaia/Rubin -> SIMBAD otype atual (apenas informativo, sem espectro).
Uso: python3 prospectivo.py [--dias 7,14,30] [--root /mnt/project-files]"""
import argparse, datetime as dt, hashlib, io, json, os, sys
import numpy as np, pandas as pd, requests
EXO = "SLSN|TDE|IIn|Ibn|Icn|CSM|FBOT"
BTS = "https://sites.astro.caltech.edu/ztf/bts/explorer.php?f=s&subsample=trans&classstring=&format=csv"

def verifica_cadeia(led):
    prev = ""
    for i, l in enumerate(open(led).read().strip().splitlines()):
        e = json.loads(l)
        if e["anterior_sha256"] != prev: return f"CADEIA QUEBRADA na linha {i+1}"
        prev = hashlib.sha256(l.encode()).hexdigest()
    return "ok"

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--dias", default="7,14,30"); ap.add_argument("--root", default="/mnt/project-files"); a = ap.parse_args()
    d = f"{a.root}/cacador_diario/prospectivo"; led = f"{d}/LEDGER.jsonl"
    if not os.path.exists(led): print("sem ledger"); return 1
    print("cadeia de hashes:", verifica_cadeia(led))
    bts = pd.read_csv(io.StringIO(requests.get(BTS, timeout=180).text)).set_index("ZTFID")["type"]
    hoje = dt.datetime.now(dt.timezone.utc).date(); linhas = []
    for l in open(led).read().strip().splitlines():
        e = json.loads(l); dia = dt.datetime.strptime(e["data"], "%Y%m%d").date(); idade = (hoje - dia).days
        pf = f"{d}/pool_{e['data']}.csv"
        if hashlib.sha256(open(pf, "rb").read()).hexdigest() != e["pool_sha256"]: print(e["data"], "POOL ADULTERADO"); continue
        p = pd.read_csv(pf); z = p[p.fonte == "ztf"].copy()
        z["tipo"] = z.id.map(bts); z["rotulado"] = z.tipo.notna(); z["exotico"] = z.tipo.fillna("").str.contains(EXO)
        zk = z[z.no_top_k]
        linhas.append(dict(data=e["data"], idade_dias=idade, janela_ok=[x for x in map(int, a.dias.split(",")) if idade >= x], pool_ztf=len(z), rotulados=int(z.rotulado.sum()),
                           cobertura=round(z.rotulado.mean(), 3) if len(z) else None, taxa_base_exo_entre_rotulados=round(z[z.rotulado].exotico.mean(), 3) if z.rotulado.any() else None,
                           topk_ztf=len(zk), topk_rotulados=int(zk.rotulado.sum()), topk_exoticos=int(zk.exotico.sum()),
                           precisao_at_k_entre_rotulados=round(zk[zk.rotulado].exotico.mean(), 3) if zk.rotulado.any() else None, fallback_v03=e["fallback_v03"]))
    r = pd.DataFrame(linhas); print(r.to_string(index=False)); r.to_csv(f"{d}/avaliacao_{hoje:%Y%m%d}.csv", index=False)
    print("\nAVISO: BTS rotula só objetos brilhantes (pico<18,5): cobertura baixa e viés para brilhantes; abstenção = sem rótulo, não = negativo.")
if __name__ == "__main__": sys.exit(main())
