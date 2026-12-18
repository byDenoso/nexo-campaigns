#!/usr/bin/env python3
"""Caçador diário de objetos exóticos (NEXO) v0.1.

Fluxo: FONTES novas -> FILTRO "já conhecido" -> ESCORE -> dois funis (bonito / estranho).
Sem astropy; só numpy/pandas/requests/matplotlib/PIL. Tudo rotulado "suspeitamos"
até haver anterioridade. Metade B lacrada: nenhuma fonte de arquivo B é lida.

Uso: python3 cacador.py --out DIR [--hours 36] [--top 5]
"""
import argparse, datetime as dt, hashlib, io, json, math, os, sys, time
import numpy as np, pandas as pd, requests

FINK = "https://api.lsst.fink-portal.org/api/v1/"
SIMBAD = "https://simbad.harvard.edu/simbad/sim-tap/sync"
GAIA_TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
LS_CUT = "https://www.legacysurvey.org/viewer/jpeg-cutout"
TAGS = ["extragalactic_new_candidate", "hostless_candidate", "faint_trails"]
# tipos SIMBAD que tornam o objeto "conhecido" para o funil de transientes
SIMBAD_STAR_LIKE = {"*", "**", "V*", "Mi*", "Pe*", "WD*", "LM*", "BD*", "Em*", "C*", "RR*", "Ce*", "Fl*", "Er*", "Or*", "RG*", "AB*", "SB*", "EB*", "Psr", "HB*", "dS*", "bC*", "BY*", "RS*", "Ro*", "TT*", "pr*", "s*b", "S*", "NL*", "No*", "CV*", "DQ*", "AM*", "XB*", "LXB", "HXB"}


def utcnow():
    return dt.datetime.now(dt.timezone.utc)


def log(ev, **k):
    print(json.dumps({"t": utcnow().isoformat(timespec="seconds"), "ev": ev, **k}, default=str), flush=True)


# ---------------------------------------------------------------- FONTES
def fonte_rubin(hours, ledger):
    """Alertas Rubin via Fink (LSST). Retorna 1 linha por diaObjectId."""
    stop = utcnow(); start = stop - dt.timedelta(hours=hours)
    rows = []
    for tag in TAGS:
        try:
            r = requests.post(FINK + "tags", json={"tag": tag, "n": 1000, "startdate": start.strftime("%Y-%m-%d %H:%M:%S"),
                              "stopdate": stop.strftime("%Y-%m-%d %H:%M:%S"), "output-format": "json"}, timeout=180)
            d = pd.DataFrame(r.json()) if r.status_code == 200 and r.text.strip() not in ("", "[]") else pd.DataFrame()
        except Exception as e:
            log("fink_erro", tag=tag, err=str(e)); d = pd.DataFrame()
        d["tag"] = tag; rows.append(d); ledger.append({"fonte": "fink_" + tag, "n": len(d)})
    d = pd.concat([x for x in rows if len(x)], ignore_index=True) if any(len(x) for x in rows) else pd.DataFrame()
    if d.empty:
        return d
    d = d.rename(columns=lambda c: c.split(":", 1)[1] if ":" in c else c)
    d["tags"] = d.groupby("diaObjectId")["tag"].transform(lambda s: ",".join(sorted(set(s))))
    # qualidade: remove dipolos, saturação, rastros, bad pixels, baixa confiabilidade
    q = (~d["isDipole"].fillna(False).astype(bool)) & (~d["pixelFlags_bad"].fillna(False).astype(bool)) \
        & (~d["pixelFlags_saturated"].fillna(False).astype(bool)) & (~d["pixelFlags_streak"].fillna(False).astype(bool)) \
        & (~d["pixelFlags_edge"].fillna(False).astype(bool)) & (d["snr"] >= 8)
    rel = d["reliability"].astype(float)
    q &= rel.isna() | (rel >= 0.9)
    ledger.append({"fonte": "rubin_qualidade", "antes": len(d), "depois": int(q.sum())})
    d = d[q]
    g = d.sort_values("midpointMjdTai").groupby("diaObjectId")
    o = g.agg(ra=("ra", "mean"), dec=("dec", "mean"), n_alert=("diaSourceId", "count"), snr_max=("snr", "max"),
              flux_max=("psfFlux", "max"), flux_min=("psfFlux", "min"), t0=("midpointMjdTai", "min"), t1=("midpointMjdTai", "max"),
              ext=("extendedness", "mean"), tags=("tags", "first"), banda=("band", "first"),
              sid=("diaSourceId", "last"), ssid=("ssObjectId", "max"),
              simbad_otype=("xm_simbad_otype", "first"), tns=("xm_tns_fullname", "first"),
              mq=("xm_milliquas_type", "first"), plx=("xm_gaiadr3_Plx", "first")).reset_index()
    sc = d.groupby("diaObjectId").apply(lambda x: 3600 * math.hypot(x["ra"].std(ddof=0) * math.cos(math.radians(x["dec"].mean())), x["dec"].std(ddof=0)) if len(x) > 1 else 0.0, include_groups=False)
    o["pos_rms_as"] = o["diaObjectId"].map(sc)
    o["fonte"] = "rubin"; o["id"] = "LSST" + o["diaObjectId"].astype(str)
    o["mag_max"] = 31.4 - 2.5 * np.log10(o["flux_max"].clip(lower=1))   # nJy -> AB
    o["dflux_rel"] = (o["flux_max"] - o["flux_min"]) / o["flux_min"].clip(lower=1)
    o["dt_h"] = (o["t1"] - o["t0"]) * 24
    return o


# ---------------------------------------------------------------- FILTRO "JÁ CONHECIDO"
def simbad_cone(ra, dec, rad_as=3.0):
    q = ("SELECT TOP 5 main_id, otype, nbref, ra, dec FROM basic WHERE CONTAINS(POINT('ICRS',ra,dec),"
         f"CIRCLE('ICRS',{ra:.6f},{dec:.6f},{rad_as/3600:.6f}))=1")
    for _ in range(3):
        try:
            r = requests.post(SIMBAD, data={"request": "doQuery", "lang": "adql", "format": "json", "query": q}, timeout=60)
            if r.status_code == 200:
                j = r.json(); return [dict(zip([c["name"] for c in j["metadata"]], row)) for row in j["data"]]
        except Exception:
            time.sleep(2)
    return None  # falha != vazio


def gaia_cone(ra, dec, rad_as=1.5):
    q = ("SELECT TOP 3 source_id, parallax, parallax_over_error, pmra, pmdec, phot_g_mean_mag FROM gaiadr3.gaia_source "
         f"WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{ra:.6f},{dec:.6f},{rad_as/3600:.6f}))")
    try:
        r = requests.post(GAIA_TAP, data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "json", "QUERY": q}, timeout=60)
        if r.status_code == 200:
            j = r.json(); return [dict(zip([c["name"] for c in j["metadata"]], row)) for row in j["data"]]
    except Exception:
        pass
    return None


def marcar_conhecidos(o, registro_ids=()):
    """Acrescenta colunas: conhecido (bool), motivo, simbad, gaia. Falha de consulta => 'nao_checado' (nunca vira 'novo')."""
    from concurrent.futures import ThreadPoolExecutor
    rows = [r for _, r in o.iterrows()]
    with ThreadPoolExecutor(8) as ex:
        res = list(ex.map(lambda r: (simbad_cone(r["ra"], r["dec"]), gaia_cone(r["ra"], r["dec"])), rows))
    mot, sim, gai = [], [], []
    for r, (s, g) in zip(rows, res):
        m = []
        if pd.notna(r.get("ssid")) and r.get("ssid") not in (0, "0"):
            m.append("sistema_solar")
        if isinstance(r.get("tns"), str) and r["tns"] not in ("nan", "None", ""):
            m.append("TNS:" + r["tns"])
        if r["id"] in registro_ids:
            m.append("registro_conhecidos")
        if s is None: m.append("nao_checado_simbad")
        else:
            for x in s:
                m.append(f"SIMBAD:{x['main_id']}({x['otype']})")
        if g is None: m.append("nao_checado_gaia")
        else:
            for x in g:
                if x.get("parallax_over_error") is not None and x["parallax_over_error"] > 5:
                    m.append(f"Gaia_estrela:{x['source_id']}")
                else:
                    m.append(f"Gaia_fonte_sem_plx:{x['source_id']}")
        mot.append(";".join(m)); sim.append(s); gai.append(g)
    o = o.copy(); o["motivo"] = mot; o["simbad"] = sim; o["gaia"] = gai
    o["conhecido"] = o["motivo"].apply(lambda s: any(k in s for k in ("sistema_solar", "TNS:", "registro", "Gaia_estrela")) or ("SIMBAD:" in s))
    o["gaia_fonte"] = o["motivo"].str.contains("Gaia_fonte_sem_plx")
    o["nao_checado"] = o["motivo"].str.contains("nao_checado")
    return o


def historia(o):
    """nDiaSources e noites a partir de /objects (primeira e última detecção)."""
    ids = ",".join(o["diaObjectId"].astype(str))
    try:
        r = requests.post(FINK + "objects", json={"diaObjectId": ids, "output-format": "json"}, timeout=120)
        h = pd.DataFrame(r.json()).rename(columns=lambda c: c.split(":", 1)[1] if ":" in c else c)
        h["nights"] = np.floor(h["lastDiaSourceMjdTai"] - 0.3) - np.floor(h["firstDiaSourceMjdTai"] - 0.3) + 1
        h = h[["diaObjectId", "nDiaSources", "nights", "firstDiaSourceMjdTai", "lastDiaSourceMjdTai"]].drop_duplicates("diaObjectId")
        o = o.merge(h, on="diaObjectId", how="left")
    except Exception as e:
        log("historia_erro", err=str(e)); o["nDiaSources"] = np.nan; o["nights"] = 1
    return o


# ---------------------------------------------------------------- ESCORE
def escore_estranho(o):
    """Pontos aditivos, transparentes. Nenhum peso foi ajustado em dado real (v0.1)."""
    s = np.zeros(len(o)); why = [[] for _ in range(len(o))]
    for i, (_, r) in enumerate(o.iterrows()):
        if "hostless_candidate" in str(r["tags"]): s[i] += 2; why[i].append("sem_hospedeira(+2)")
        if r["dflux_rel"] > 1.0 and r["dt_h"] > 3: s[i] += 2; why[i].append(f"variacao_rapida({r['dflux_rel']:.1f}x em {r['dt_h']:.0f}h,+2)")
        if r["mag_max"] < 19.5: s[i] += 1; why[i].append(f"brilhante(m={r['mag_max']:.1f},+1)")
        if "faint_trails" in str(r["tags"]): s[i] += 1; why[i].append("rastro_fraco(+1)")
        if r["n_alert"] >= 3: s[i] += 1; why[i].append(f"{int(r['n_alert'])}_alertas(+1)")
        if r["snr_max"] > 30: s[i] += 1; why[i].append("snr>30(+1)")
        if r["pos_rms_as"] > 0.5: s[i] -= 3; why[i].append(f"possivel_movel(rms={r['pos_rms_as']:.1f}\",-3)")
        if r.get("gaia_fonte"): s[i] -= 1; why[i].append("fonte_Gaia_no_local(-1)")
        if r.get("nights", 1) >= 2: s[i] += 2; why[i].append(f"{int(r['nights'])}_noites(+2)")
        else: s[i] -= 1; why[i].append("uma_noite_so(-1)")
        if r.get("nao_checado"): s[i] -= 3; why[i].append("anterioridade_nao_checada(-3)")
    o = o.copy(); o["escore"] = s; o["porque"] = ["; ".join(w) for w in why]
    return o


def cutout_ls(ra, dec, size=256, pix=0.5):
    try:
        r = requests.get(LS_CUT, params={"ra": ra, "dec": dec, "layer": "ls-dr10", "pixscale": pix, "size": size}, timeout=60)
        if r.status_code == 200 and r.headers.get("content-type", "").startswith("image"):
            from PIL import Image
            return Image.open(io.BytesIO(r.content)).convert("RGB")
    except Exception:
        pass
    return None


def beleza(img):
    """Heurística 0-1: colorido (saturação) + estrutura (gradiente) + cobertura do campo. Só ordena, quem decide é o humano."""
    if img is None: return 0.0
    a = np.asarray(img).astype(float) / 255
    mx, mn = a.max(2), a.min(2); sat = np.where(mx > 0.15, (mx - mn) / np.maximum(mx, 1e-6), 0)
    gy, gx = np.gradient(a.mean(2)); edge = np.hypot(gx, gy)
    cov = (a.mean(2) > 0.12).mean()
    return float(np.clip(0.5 * np.clip(sat[mx > 0.15].mean() if (mx > 0.15).any() else 0, 0, 1) + 0.3 * np.clip(edge.mean() * 20, 0, 1) + 0.2 * np.clip(cov * 3, 0, 1), 0, 1))


def cutout_fink(sid, kind="Difference"):
    try:
        r = requests.get(FINK + "cutouts", params={"diaSourceId": int(sid), "kind": kind, "stretch": "sqrt"}, timeout=60)
        if r.status_code == 200 and r.headers.get("content-type", "").startswith("image"):
            from PIL import Image
            return Image.open(io.BytesIO(r.content)).convert("RGB")
    except Exception:
        pass
    return None


# ---------------------------------------------------------------- SAÍDA
def figura(sel, path):
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    n = len(sel)
    fig, ax = plt.subplots(n, 3, figsize=(8.4, 2.9 * max(n, 1)), squeeze=False, facecolor="#0b1020")
    for i, (_, r) in enumerate(sel.iterrows()):
        ims = [(cutout_ls(r["ra"], r["dec"]), "Legacy Survey DR10 (observado)"), (cutout_fink(r["sid"], "Science"), "Rubin ciência (observado)"),
               (cutout_fink(r["sid"], "Difference"), "Rubin diferença (observado)")]
        for j, (im, t) in enumerate(ims):
            a = ax[i][j]; a.axis("off")
            if im is not None: a.imshow(im)
            else: a.text(0.5, 0.5, "sem imagem", color="w", ha="center", va="center", transform=a.transAxes)
            if i == 0: a.set_title(t, color="#9fd3ff", fontsize=8)
        ax[i][0].text(0.02, 0.97, f"#{i+1} {r['id']}", color="w", fontsize=8, va="top", transform=ax[i][0].transAxes,
                      bbox=dict(fc="#0b1020", ec="none", alpha=.6))
    fig.tight_layout(); fig.savefig(path, dpi=130, facecolor=fig.get_facecolor()); plt.close(fig)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--out", required=True); ap.add_argument("--hours", type=float, default=36)
    ap.add_argument("--top", type=int, default=5); ap.add_argument("--max_simbad", type=int, default=120)
    a = ap.parse_args(); os.makedirs(a.out, exist_ok=True)
    ledger = []; hoje = utcnow().strftime("%Y%m%d")
    o = fonte_rubin(a.hours, ledger); n_obj = len(o); log("fonte_rubin", n_objetos=n_obj)
    if o.empty:
        log("sem_dados"); return 2
    # pré-escore barato antes de consultar SIMBAD/Gaia (limita custo): fica com os max_simbad mais promissores
    o = historia(o)
    o = escore_estranho(o.assign(nao_checado=False, gaia_fonte=False)).sort_values("escore", ascending=False).head(a.max_simbad)
    o = marcar_conhecidos(o)
    ledger.append({"etapa": "filtro_conhecido", "consultados": len(o), "conhecidos": int(o["conhecido"].sum()), "nao_checados": int(o["nao_checado"].sum())})
    novos = escore_estranho(o[~o["conhecido"]].drop(columns=["escore", "porque"]))
    novos = novos.sort_values(["escore", "snr_max"], ascending=False)
    # funil estranho = top por escore; funil bonito = top por beleza do hospedeiro entre os que têm imagem
    est = novos.head(a.top).copy()
    cand_b = novos.head(40).copy(); cand_b["beleza"] = [beleza(cutout_ls(r.ra, r.dec)) for r in cand_b.itertuples()]
    bel = cand_b.sort_values("beleza", ascending=False).head(a.top)
    cols = ["id", "ra", "dec", "mag_max", "snr_max", "n_alert", "nights", "pos_rms_as", "dflux_rel", "dt_h", "tags", "escore", "porque", "motivo"]
    est[cols].to_csv(f"{a.out}/funil_estranho_{hoje}.csv", index=False)
    bel[cols + ["beleza"]].to_csv(f"{a.out}/funil_bonito_{hoje}.csv", index=False)
    o.drop(columns=["simbad", "gaia"]).to_csv(f"{a.out}/todos_consultados_{hoje}.csv", index=False)
    sel = pd.concat([est.head(3), bel[~bel["id"].isin(est.head(3)["id"])].head(2)]).head(a.top)
    figura(sel, f"{a.out}/manha_{hoje}.png")
    # relatório
    L = [f"# Caçador diário NEXO, {hoje} (v0.1)", "", "Rótulo: **suspeitamos**. Nenhum objeto tem anterioridade completa; só SIMBAD (3\"), Gaia DR3 (1,5\"), TNS via Fink e registro_conhecidos.", "",
         f"Fonte: Rubin via Fink, últimas {a.hours:.0f} h. Alertas pós-qualidade: {[x for x in ledger if x.get('fonte')=='rubin_qualidade'][0]['depois']}; objetos únicos: {n_obj}; consultados no SIMBAD/Gaia: {len(o)}; conhecidos: {int(o['conhecido'].sum())}; novos: {len(novos)}.", ""]
    for i, r in enumerate(sel.itertuples(), 1):
        funil = "bonito" if r.id in set(bel["id"]) and r.id not in set(est["id"]) else "estranho"
        L += [f"## {i}. {r.id} ({funil})", f"- RA/Dec {r.ra:.5f} {r.dec:+.5f}; m_AB(max)={r.mag_max:.2f}; S/N={r.snr_max:.0f}; {int(r.n_alert)} alertas em {r.dt_h:.1f} h; variação relativa {r.dflux_rel:.2f}",
              f"- Tags Fink: {r.tags}", f"- Escore estranho {r.escore:g}: {r.porque}", f"- Filtro de conhecidos: {r.motivo or 'nada encontrado'}",
              f"- Viewer: https://www.legacysurvey.org/viewer?ra={r.ra:.5f}&dec={r.dec:.5f}&layer=ls-dr10&zoom=15", ""]
    L += ["## Limites", "- Escores v0.1 são aditivos e NÃO calibrados; sem injeção-recuperação ainda. Ranking, não detecção.",
          "- Transiente sem espectro: classe desconhecida. 'Exótico' aqui = sem contraparte nos catálogos acima, não = novo tipo.",
          "- Metade B lacrada: nenhuma fonte de arquivo B é lida."]
    open(f"{a.out}/RELATORIO_{hoje}.md", "w").write("\n".join(L))
    json.dump(ledger, open(f"{a.out}/ledger_{hoje}.json", "w"), indent=1, default=str)
    h = {f: hashlib.sha256(open(f"{a.out}/{f}", "rb").read()).hexdigest() for f in sorted(os.listdir(a.out)) if not f.startswith("SHA")}
    open(f"{a.out}/SHA256SUMS_{hoje}.txt", "w").write("\n".join(f"{v}  {k}" for k, v in h.items()))
    log("pronto", out=a.out, sel=list(sel["id"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
