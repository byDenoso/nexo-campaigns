#!/usr/bin/env python3
"""Caçador diário de objetos exóticos (NEXO) v0.8.

Fluxo: FONTES novas -> FILTRO "já conhecido" -> ESCORE -> dois funis (bonito / estranho).
Sem astropy; só numpy/pandas/requests/matplotlib/PIL. Tudo rotulado "suspeitamos"
até haver anterioridade. Metade B lacrada: nenhuma fonte de arquivo B é lida.

Uso: python3 cacador.py --out DIR [--hours 36] [--top 5]
"""
import argparse, datetime as dt, hashlib, html, io, json, math, os, re, sys, time
import numpy as np, pandas as pd, requests

FINK = "https://api.lsst.fink-portal.org/api/v1/"
SIMBAD = "https://simbad.harvard.edu/simbad/sim-tap/sync"
GAIA_TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
TNS_ESPELHO = "https://www.rochesterastronomy.org/snimages/sndate.html"   # lista pública com nomes, tipos e posições do TNS (o TNS exige credencial)
LS_CUT = "https://www.legacysurvey.org/viewer/jpeg-cutout"
TAGS = ["extragalactic_new_candidate", "hostless_candidate", "faint_trails"]
# tipos SIMBAD que tornam o objeto "conhecido" para o funil de transientes
VERSAO = "0.8"
REGRA_CONHECIDOS = "item-a-item+tns+tap-validado+estado-por-servico-20261225"   # até a v0.4 a cadeia "NED:" em qualquer lugar do motivo descartava também a galáxia hospedeira
AQUI = os.path.dirname(os.path.abspath(__file__))
MAX_NAO_CHECADO = 0.10                       # fração por fonte acima da qual o lote prospectivo não é congelado
# tipos SIMBAD (lista histórica, não usada no filtro)
SIMBAD_STAR_LIKE = {"*", "**", "V*", "Mi*", "Pe*", "WD*", "LM*", "BD*", "Em*", "C*", "RR*", "Ce*", "Fl*", "Er*", "Or*", "RG*", "AB*", "SB*", "EB*", "Psr", "HB*", "dS*", "bC*", "BY*", "RS*", "Ro*", "TT*", "pr*", "s*b", "S*", "NL*", "No*", "CV*", "DQ*", "AM*", "XB*", "LXB", "HXB"}


def utcnow():
    return dt.datetime.now(dt.timezone.utc)


def log(ev, **k):
    print(json.dumps({"t": utcnow().isoformat(timespec="seconds"), "ev": ev, **k}, default=str), flush=True)


# ---------------------------------------------------------------- FONTES
TETO_FINK = 1000; TETO_ALERCE = 200           # limite por consulta; bater nele = resposta truncada (SKY-14)


def marca_teto(ledger, consulta, n, teto):
    """Registra TRUNCADO quando a consulta volta no teto: os objetos além dele não foram vistos."""
    if n >= teto:
        ledger.append({"truncado": consulta, "n": n, "teto": teto}); log("TRUNCADO", consulta=consulta, n=n, teto=teto)


def consultas_truncadas(ledger):
    return [x["truncado"] for x in ledger if x.get("truncado")]


def fonte_rubin(hours, ledger):
    """Alertas Rubin via Fink (LSST). Retorna 1 linha por diaObjectId."""
    stop = utcnow(); start = stop - dt.timedelta(hours=hours)
    rows = []
    for tag in TAGS:
        try:
            r = requests.post(FINK + "tags", json={"tag": tag, "n": TETO_FINK, "startdate": start.strftime("%Y-%m-%d %H:%M:%S"),
                              "stopdate": stop.strftime("%Y-%m-%d %H:%M:%S"), "output-format": "json"}, timeout=180)
            d = pd.DataFrame(r.json()) if r.status_code == 200 and r.text.strip() not in ("", "[]") else pd.DataFrame()
        except Exception as e:
            log("fink_erro", tag=tag, err=str(e)); d = pd.DataFrame()
        d["tag"] = tag; rows.append(d); ledger.append({"fonte": "fink_" + tag, "n": len(d)}); marca_teto(ledger, "fink_" + tag, len(d), TETO_FINK)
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



ALERCE = "https://api.alerce.online/ztf/v1/objects"
ROOT = os.environ.get("NEXO_FILES", "/mnt/project-files")


def mjd_now():
    return 40587 + utcnow().timestamp() / 86400


ZTF_ESTELAR = {"CEP", "DSCT", "E", "LPV", "Periodic-Other", "RRL", "YSO", "CV/Nova"}
ZTF_RARA = {"SLSN", "TDE"}


def modelo_v04():
    """Modelo v0.4 (prereg 5ef4a541…, AUC 0,776 em teste disjunto BTS). None se faltar sklearn/arquivo => cai no escore v0.3."""
    try:
        import pickle
        sys.path.insert(0, f"{ROOT}/cacador_diario/modelo_v04")
        from feat import feats_from_detections, NOMES
        pk = pickle.load(open(f"{ROOT}/cacador_diario/modelo_v04/modelo_v04.pkl", "rb"))
        return pk, feats_from_detections, NOMES
    except Exception as e:
        log("modelo_v04_indisponivel", err=str(e)); return None


def aplica_v04(o):
    mv = modelo_v04()
    o = o.copy(); o["p_v04"] = np.nan
    o["drb_med"] = np.nan
    if mv is None or o.empty: return o
    pk, ff, NOMES = mv
    from concurrent.futures import ThreadPoolExecutor
    def get(oid):
        for _ in range(3):
            try: return pd.DataFrame(requests.get(f"https://api.alerce.online/ztf/v1/objects/{oid}/detections", timeout=60).json())
            except Exception: time.sleep(2)
        return None
    with ThreadPoolExecutor(6) as ex: dets = list(ex.map(get, o["oid"]))
    ps = []
    for d in dets:
        f = ff(d) if d is not None and len(d) else None
        if f is None: ps.append(np.nan); continue
        f["f6_distnr"] = pk["med"] if pd.isna(f["f6_distnr"]) else f["f6_distnr"]
        x = ((pd.Series(f)[NOMES] - pk["mu"]) / pk["sd"]).values.reshape(1, -1)
        ps.append(float(pk["m"].predict_proba(x)[0, 1]))
    o["p_v04"] = ps
    o["drb_med"] = [pd.to_numeric(d["drb"], errors="coerce").median() if d is not None and "drb" in d else np.nan for d in dets]
    return o


def fonte_ztf(ledger, nova_dias=30, ndet_min=6, page=TETO_ALERCE):
    """ZTF via ALeRCE: objetos NOVOS (1ª detecção <= nova_dias) com histórico (ndet>=ndet_min). Aqui 'novo' tem curva de luz."""
    m = mjd_now()
    out = []
    for clf in ("stamp_classifier", "lc_classifier"):
        try:
            r = requests.get(ALERCE, params={"firstmjd": [m - nova_dias, m], "lastmjd": [m - 3, m], "ndet": [ndet_min, 100000], "classifier": clf,
                             "page_size": page, "order_by": "ndet", "order_mode": "DESC", "count": "false"}, timeout=180)
            d = pd.DataFrame(r.json()["items"]); d["clf"] = clf; out.append(d); marca_teto(ledger, "alerce_" + clf, len(d), page)
        except Exception as e:
            log("alerce_erro", clf=clf, err=str(e))
    if not out: return pd.DataFrame()
    d = pd.concat(out, ignore_index=True)
    ledger.append({"fonte": "alerce_ztf", "linhas": len(d)})
    if d.empty: return d   # sem objeto na janela de 3 d (ZTF parado): fonte vazia, nao erro
    g = d.groupby("oid")
    o = g.agg(ra=("meanra", "first"), dec=("meandec", "first"), ndet=("ndet", "first"), first=("firstmjd", "first"), last=("lastmjd", "first"),
              stellar=("stellar", "first")).reset_index()
    top = d.sort_values("probability", ascending=False).groupby(["oid", "clf"]).first().reset_index()
    for clf, nm in (("stamp_classifier", "stamp"), ("lc_classifier", "lc")):
        t = top[top["clf"] == clf].set_index("oid")
        o[nm + "_class"] = o["oid"].map(t["class"]); o[nm + "_p"] = o["oid"].map(t["probability"])
    n0 = len(o)
    o = o[~o["lc_class"].isin(ZTF_ESTELAR) & ~o["stamp_class"].isin({"VS", "asteroid"})].copy()   # calibração 18/12: classes estelares/periódicas dominavam o topo (AUC 0,2)
    ledger.append({"fonte": "alerce_ztf_filtro_estelar", "antes": n0, "depois": len(o)})
    o = aplica_v04(o); ledger.append({"fonte": "ztf_v04", "com_p": int(o["p_v04"].notna().sum()), "total": len(o)})
    n0 = len(o); o = o[~(o["drb_med"] < 0.5)].copy() if "drb_med" in o else o   # resíduo de subtração (estrela saturada): a rede do ZTF dá drb ~0; sem drb passa
    ledger.append({"fonte": "alerce_ztf_filtro_drb", "antes": n0, "depois": len(o)})
    o["id"] = o["oid"]; o["fonte"] = "ztf"; o["tags"] = "stamp=" + o["stamp_class"].astype(str) + ";lc=" + o["lc_class"].astype(str)
    o["pos_rms_as"] = 0.0; o["nights"] = (o["last"] - o["first"]).clip(lower=1); o["n_alert"] = o["ndet"]
    o["snr_max"] = np.nan; o["mag_max"] = np.nan; o["dflux_rel"] = np.nan; o["dt_h"] = (o["last"] - o["first"]) * 24; o["sid"] = np.nan; o["ssid"] = np.nan; o["tns"] = None
    return o


def fonte_arquivo(ledger, topn=60):
    """Gancho dos rankings de arquivo (metade A). ANOM-PIX: menor p = mais anômalo. ESCORE-FRACO: entra quando existir ranking*.csv."""
    p = f"{ROOT}/anomalia_pixels_20261218/ranking_completo.csv"
    if not os.path.exists(p):
        ledger.append({"fonte": "arquivo_anompix", "estado": "ausente"}); return pd.DataFrame()
    d = pd.read_csv(p).sort_values("pmin").head(topn)
    o = pd.DataFrame({"id": "DESI" + d["tid"].astype(str), "ra": d["ra"], "dec": d["dec"], "pmin": d["pmin"], "spectype": d["spectype"], "z": d["z"],
                      "fonte": "arquivo_anompix", "tags": d["spectype"] + " z=" + d["z"].round(3).astype(str), "pos_rms_as": 0.0, "nights": 1, "n_alert": 1,
                      "snr_max": d["snr"], "mag_max": np.nan, "dflux_rel": np.nan, "dt_h": 0.0, "sid": np.nan, "ssid": np.nan, "tns": None})
    ef = [f for f in os.listdir(f"{ROOT}/escore_fraco_20261218") if f.startswith("ranking") and f.endswith(".csv")] if os.path.isdir(f"{ROOT}/escore_fraco_20261218") else []
    ledger.append({"fonte": "arquivo_anompix", "linhas": len(o), "escore_fraco_rankings": ef})
    for f in ef[:1]:   # ESCORE-FRACO: estrelas Gaia (pix A) com evidência fraca combinada; ordena pelo menor pFA
        e = pd.read_csv(f"{ROOT}/escore_fraco_20261218/{f}")
        pc = [c for c in e.columns if c.startswith("pFA_")]
        e["pmin"] = e[pc].min(axis=1); e = e.sort_values("pmin").head(topn)
        o2 = pd.DataFrame({"id": "GAIA" + e["source_id"].astype(str), "ra": e["ra"], "dec": e["dec"], "pmin": e["pmin"].clip(lower=1e-6), "spectype": "STAR",
                           "fonte": "arquivo_escorefraco", "tags": "G=" + e["phot_g_mean_mag"].round(1).astype(str) + " plx/e=" + e["parallax_over_error"].round(1).astype(str),
                           "pos_rms_as": 0.0, "nights": 1, "n_alert": 1, "snr_max": np.nan, "mag_max": e["phot_g_mean_mag"], "dflux_rel": np.nan, "dt_h": 0.0,
                           "sid": np.nan, "ssid": np.nan, "tns": None})
        o = pd.concat([o, o2], ignore_index=True)
    return o


def carregar_registro():
    ids = set()
    d = f"{ROOT}/swarm_descoberta/registro_conhecidos"
    if os.path.isdir(d):
        for f in os.listdir(d):
            if f.startswith("REGISTRO") and f.endswith(".csv"):
                try: ids |= set(pd.read_csv(f"{d}/{f}")["source_id"].astype(str))
                except Exception: pass
    return ids


# ---------------------------------------------------------------- FILTRO "JÁ CONHECIDO"
def sep_as(ra1, dec1, ra2, dec2):
    """Separação esférica em segundos de arco (haversine): vale na virada RA 360/0 e perto dos polos."""
    a1, d1, a2, d2 = map(math.radians, (ra1, dec1, ra2, dec2))
    h = math.sin((d2 - d1) / 2) ** 2 + math.cos(d1) * math.cos(d2) * math.sin((a2 - a1) / 2) ** 2
    return 3600 * math.degrees(2 * math.asin(min(1.0, math.sqrt(h))))


def linhas_tap(j, campos):
    """Linhas de uma resposta TAP em JSON. Levanta ValueError se a resposta declara erro ou corte, ou não traz as colunas pedidas: HTTP 200 sem isso não prova 'vazio'."""
    if not isinstance(j, dict): raise ValueError("resposta TAP não é objeto")
    resto = {k: v for k, v in j.items() if k not in ("metadata", "data")}
    if any(k.lower() in ("error", "errors") and v for k, v in resto.items()) or re.search(r'"(ERROR|OVERFLOW)"', json.dumps(resto), re.I):
        raise ValueError("TAP declarou erro: " + json.dumps(resto)[:200])
    if not isinstance(j.get("metadata"), list) or not isinstance(j.get("data"), list): raise ValueError("resposta TAP sem metadata/data")
    nomes = [c["name"] for c in j["metadata"]]
    if not set(campos) <= set(nomes): raise ValueError(f"colunas ausentes: {set(campos) - set(nomes)}")
    res = [dict(zip(nomes, lin)) for lin in j["data"] if len(lin) == len(nomes)]
    if len(res) != len(j["data"]) or any(x["ra"] is None or x["dec"] is None for x in res): raise ValueError("linha TAP incompleta")
    return res


CACHE_VETO = {"arq": None, "d": {}}   # respostas válidas do dia; desligado enquanto `arq` for None


def abre_cache_veto(arq, dia):
    """Reaproveita as respostas do mesmo dia UTC e da mesma versão; qualquer outra coisa é descartada."""
    CACHE_VETO.update(arq=arq, cab={"dia": dia, "versao": VERSAO}, d={})
    try:
        with open(arq) as f: j = json.load(f)
        if j["cab"] == CACHE_VETO["cab"]: CACHE_VETO["d"] = j["d"]
    except (OSError, ValueError, KeyError, TypeError): pass
    log("cache_veto", respostas=len(CACHE_VETO["d"]))


def com_cache(servico, raio, pos, consulta):
    """Mesmo contrato de `consulta` (lista alinhada; None = não checado). Falha nunca é guardada, então volta a ser consultada na próxima rodada do dia."""
    if CACHE_VETO["arq"] is None: return consulta(pos)
    d = CACHE_VETO["d"]; ks = [f"{servico}|{raio}|{ra:.6f}|{dec:.6f}" for ra, dec in pos]
    falta = [i for i, k in enumerate(ks) if k not in d]
    if falta:
        for i, x in zip(falta, consulta([pos[i] for i in falta])):
            if x is not None: d[ks[i]] = x
        tmp = CACHE_VETO["arq"] + ".tmp"
        with open(tmp, "w") as f: json.dump({"cab": CACHE_VETO["cab"], "d": d}, f)
        os.replace(tmp, CACHE_VETO["arq"])
    log("cache_veto_uso", servico=servico, do_cache=len(pos) - len(falta), consultados=len(falta), sem_resposta=sum(k not in d for k in ks))
    return [d.get(k) for k in ks]


def simbad_cone(ra, dec, rad_as=3.0):
    q = ("SELECT TOP 5 main_id, otype, nbref, ra, dec FROM basic WHERE CONTAINS(POINT('ICRS',ra,dec),"
         f"CIRCLE('ICRS',{ra:.6f},{dec:.6f},{rad_as/3600:.6f}))=1")
    for _ in range(3):
        try:
            r = requests.post(SIMBAD, data={"request": "doQuery", "lang": "adql", "format": "json", "query": q}, timeout=60)
            if r.status_code == 200:
                return linhas_tap(r.json(), ("main_id", "otype", "ra", "dec"))
        except Exception:
            time.sleep(2)
    return None  # falha != vazio



SIMBAD_FORA = {"caiu": False}   # disjuntor vale para a rodada: depois de cair, cada fonte nova faz uma só sondagem


def simbad_lote(pos, rad_as=3.0, lote=15):
    """Consulta SIMBAD em lotes (1 query por `lote` cones, OR de CONTAINS), backoff em 503. Retorna lista alinhada a `pos`; None = não checado."""
    out = [None] * len(pos); falhas = 0
    for k in range(0, len(pos), lote):
        sonda = SIMBAD_FORA["caiu"]
        if falhas >= (1 if sonda else 2):  # disjuntor: SIMBAD fora do ar, não gastar a rodada; objetos ficam 'nao_checado' e NED assume
            log("simbad_disjuntor", sondagem=sonda); break
        sub = pos[k:k + lote]
        cones = " OR ".join(f"CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{ra:.6f},{dec:.6f},{rad_as/3600:.6f}))=1" for ra, dec in sub)
        q = f"SELECT main_id, otype, nbref, ra, dec FROM basic WHERE {cones}"
        res = None
        for t in range(1 if sonda else 2):
            try:
                r = requests.post(SIMBAD, data={"request": "doQuery", "lang": "adql", "format": "json", "query": q}, timeout=40)
                if r.status_code == 200:
                    res = linhas_tap(r.json(), ("main_id", "otype", "ra", "dec")); break
            except Exception:
                pass
            time.sleep(8 * (t + 1))
        if res is None:
            falhas += 1; SIMBAD_FORA["caiu"] |= falhas >= 2
            continue
        SIMBAD_FORA["caiu"] = False
        for i, (ra, dec) in enumerate(sub):
            out[k + i] = [x for x in res if sep_as(x["ra"], x["dec"], ra, dec) <= rad_as]
        time.sleep(1)
    return out


NED = "https://ned.ipac.caltech.edu/tap/sync"
HOST_TIPOS = {"G", "GiG", "GiC", "GiP", "BiC", "rG", "H2G", "LSB", "bCG", "SBG", "IG", "PaG", "EmG", "BClG", "AG?", "G?", "Sy1", "Sy2", "Sy?"}


NED_CONHECIDO = {"SN", "Nova", "QSO", "AGN", "Blazar", "BLLac", "Star", "SNR", "PN", "WD", "BrownD", "VarStar", "Sy1", "Sy2"}


def ned_lote(pos, rad_as=3.0, lote=15):
    """Fallback/complemento do SIMBAD. Mesmo contrato: lista alinhada; None = não checado. Campos normalizados como no SIMBAD."""
    out = [None] * len(pos)
    for k in range(0, len(pos), lote):
        sub = pos[k:k + lote]
        cones = " OR ".join(f"CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{ra:.6f},{dec:.6f},{rad_as/3600:.6f}))=1" for ra, dec in sub)
        q = f"SELECT prefname, prefphytype, ra, dec FROM NEDTAP.objdir WHERE {cones}"
        res = None
        for t in range(2):
            try:
                r = requests.post(NED, data={"request": "doQuery", "lang": "ADQL", "format": "json", "query": q}, timeout=60)
                if r.status_code == 200:
                    res = linhas_tap(r.json(), ("prefname", "prefphytype", "ra", "dec")); break
            except Exception:
                pass
            time.sleep(5)
        if res is None: continue
        for i, (ra, dec) in enumerate(sub):
            out[k + i] = [{"main_id": "NED:" + str(x["prefname"]), "otype": x.get("prefphytype") or "?"} for x in res
                          if sep_as(x["ra"], x["dec"], ra, dec) <= rad_as]
    return out


def gaia_bloco(pos, rad_as=1.5):
    """Gaia DR3 num raio de 1,5" para até ~15 posições de uma vez (OR de CONTAINS). Lista alinhada a `pos`; None = bloco falhou."""
    cones = " OR ".join(f"1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{ra:.6f},{dec:.6f},{rad_as/3600:.6f}))" for ra, dec in pos)
    q = f"SELECT source_id, ra, dec, parallax, parallax_over_error, pmra, pmdec, phot_g_mean_mag FROM gaiadr3.gaia_source WHERE {cones}"
    try:
        for pausa in (5, 10, 20, None):   # 503 imediato = servidor cheio, não falha da posição: esperar e repetir o mesmo bloco
            r = requests.post(GAIA_TAP, data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "json", "QUERY": q}, timeout=90)
            if r.status_code != 503 or pausa is None: break
            time.sleep(pausa)
        if r.status_code != 200: return None
        res = linhas_tap(r.json(), ("source_id", "ra", "dec", "parallax_over_error"))
    except Exception:
        return None
    return [[x for x in res if sep_as(x["ra"], x["dec"], ra, dec) <= rad_as] for ra, dec in pos]


def gaia_lote(rows, lote=15, espera=15):
    """Gaia em blocos de `lote` posições; blocos que falham são repetidos em blocos menores, com espera, antes de virar 'nao_checado'."""
    pos = [(r["ra"], r["dec"]) for r in rows]; out = [None] * len(pos)
    for tam, pausa in ((lote, 0), (5, espera), (1, 2 * espera)):   # em série: a ESA recusa parte das consultas simultâneas
        falta = [i for i, g in enumerate(out) if g is None]
        if not falta: break
        if tam < lote: log("gaia_repete", n=len(falta), bloco=tam); time.sleep(pausa)
        for bl in (falta[k:k + tam] for k in range(0, len(falta), tam)):
            res = gaia_bloco([pos[i] for i in bl])
            if res is not None:
                for i, g in zip(bl, res): out[i] = g
    return out


def eh_conhecido(motivo):
    """Regra documentada no LEIAME, aplicada item a item: hospedeira (galáxia), ned_ctx e tns_sem_tipo são contexto e NÃO excluem."""
    for p in str(motivo).split(";"):
        p = p.strip()
        if p in ("sistema_solar", "registro_conhecidos") or p.startswith(("TNS:", "BTS:", "Gaia_estrela:", "SIMBAD:", "NED:")): return True
    return False


def _graus(txt):
    a = [float(x) for x in txt.strip().lstrip("+-").split(":")]
    return (-1 if txt.strip().startswith("-") else 1) * (a[0] + a[1] / 60 + a[2] / 3600)


def le_espelho_tns(texto):
    """Tabela HTML -> colunas ra, dec, nome, tipo. Colunas da página: RA, Dec, data, JD, descoberta, JD, hospedeira, tipo, mag, mag, nome, outros nomes."""
    linhas = []
    for tr in re.split(r"(?i)<tr", texto):
        c = [" ".join(html.unescape(re.sub("<[^>]+>", " ", x)).split()) for x in re.split(r"(?i)<td[^>]*>", tr)[1:]]
        if len(c) < 11 or not re.match(r"\d\d:\d\d:", c[0]): continue
        try: linhas.append((15 * _graus(c[0]), _graus(c[1]), c[10], c[7]))
        except (ValueError, IndexError): continue
    return pd.DataFrame(linhas, columns=["ra", "dec", "nome", "tipo"])


def catalogo_tns(minimo=10000):
    """Lista do dia, ou None se a página falhar ou vier curta (nesse caso o objeto fica 'nao_checado', nunca 'novo')."""
    for k in range(3):
        try:
            r = requests.get(TNS_ESPELHO, timeout=180); t = le_espelho_tns(r.text) if r.status_code == 200 else pd.DataFrame()
            if len(t) >= minimo: log("tns_espelho", linhas=len(t)); return t
            log("tns_espelho_curto", http=r.status_code, linhas=len(t))
        except Exception as e: log("tns_espelho_erro", err=str(e))
        time.sleep(10 * (k + 1))
    return None


def item_tns(ra, dec, tns, raio_as=3.0):
    """'TNS:nome(tipo)' se já tem tipo (exclui); 'tns_sem_tipo:nome' se só foi reportado (contexto: não é novo, mas segue no ranking); None se ausente."""
    p = tns[(tns["dec"] - dec).abs() < raio_as / 3600]
    d = np.hypot(((p["ra"] - ra + 180) % 360 - 180) * math.cos(math.radians(dec)), p["dec"] - dec) * 3600
    if not (d < raio_as).any(): return None
    p = p[d < raio_as]; tipados = p[~p["tipo"].isin(["unk", "", "n/a"])]
    return f"TNS:{tipados.iloc[0]['nome']}({tipados.iloc[0]['tipo']})" if len(tipados) else f"tns_sem_tipo:{p.iloc[0]['nome']}"


def marcar_conhecidos(o, registro_ids=(), bts=None, tns=None):
    """Acrescenta colunas: conhecido (bool), motivo, simbad, gaia. Falha de consulta => 'nao_checado' (nunca vira 'novo')."""
    rows = [r for _, r in o.iterrows()]
    pos = [(r["ra"], r["dec"]) for r in rows]
    sims = com_cache("SIMBAD", 3.0, pos, simbad_lote); neds = com_cache("NED", 3.0, pos, ned_lote)
    gs = com_cache("GAIA", 1.5, pos, lambda p: gaia_lote([{"ra": a, "dec": b} for a, b in p]))
    res = list(zip(sims, neds, gs))
    mot, sim, gai = [], [], []
    for r, (a, b, g) in zip(rows, res):
        m = []
        if pd.notna(r.get("ssid")) and r.get("ssid") not in (0, "0"):
            m.append("sistema_solar")
        if isinstance(r.get("tns"), str) and r["tns"] not in ("nan", "None", ""):
            m.append("TNS:" + r["tns"])
        if r.get("fonte") in ("ztf", "rubin"):
            t = "nao_checado_tns" if tns is None else item_tns(r["ra"], r["dec"], tns)
            if t: m.append(t)
        if bts and str(r.get("id")) in bts:
            m.append("BTS:" + str(bts[str(r["id"])]).replace(";", ","))   # já classificado por espectro
        s = None if a is None and b is None else (a or []) + (b or [])   # cada serviço mantém o seu estado: vazio de um não cobre a falta do outro
        if s is None: m.append("nao_checado_simbad_ned")
        else:
            if a is None: m.append("nao_checado_simbad")
            if b is None: m.append("nao_checado_ned")
            for x in s:
                ned = str(x["main_id"]).startswith("NED:")
                pre = "hospedeira" if x["otype"] in HOST_TIPOS else (("NED" if x["otype"] in NED_CONHECIDO else "ned_ctx") if ned else "SIMBAD")
                m.append(f"{pre}:{x['main_id']}({x['otype']})")
        if g is None: m.append("nao_checado_gaia")
        else:
            for x in g:
                if x.get("parallax_over_error") is not None and x["parallax_over_error"] > 5:
                    m.append(f"Gaia_estrela:{x['source_id']}")
                else:
                    m.append(f"Gaia_fonte_sem_plx:{x['source_id']}")
                if str(x["source_id"]) in registro_ids:
                    m.append("registro_conhecidos")
        mot.append(";".join(m)); sim.append(s); gai.append(g)
    o = o.copy(); o["motivo"] = mot; o["simbad"] = sim; o["gaia"] = gai
    o["conhecido"] = o["motivo"].apply(eh_conhecido)
    o["gaia_fonte"] = o["motivo"].str.contains("Gaia_fonte_sem_plx")
    o["nao_checado"] = o["motivo"].str.contains("nao_checado") & ~o["conhecido"]   # um veto positivo basta, mesmo com outro serviço fora do ar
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
def escore_ztf_linha(r):
    s, w = 0.0, []
    fam = lambda c: {"SN": "SN", "SNIa": "SN", "SNII": "SN", "SNIbc": "SN", "SLSN": "SN", "AGN": "AGN", "QSO": "AGN", "Blazar": "AGN"}.get(c, c)
    if pd.notna(r["stamp_class"]) and pd.notna(r["lc_class"]) and fam(r["stamp_class"]) != fam(r["lc_class"]):
        if r["stamp_class"] == "bogus" and (r["stamp_p"] or 0) > 0.5: s -= 2; w.append("stamp_bogus(-2)")
        else: s += 2; w.append(f"classificadores_discordam({r['stamp_class']}/{r['lc_class']},+2)")
    pm = np.nanmin([r["stamp_p"], r["lc_p"]]) if (pd.notna(r["stamp_p"]) or pd.notna(r["lc_p"])) else np.nan
    if r["lc_class"] in ZTF_RARA: s += 2; w.append(f"classe_rara_lc({r['lc_class']},+2)")
    if pd.notna(pm) and pm < 0.5: s += 1; w.append(f"prob_baixa({pm:.2f},+1)")
    if r["stellar"] is False or r["stellar"] == 0: s += 1; w.append("nao_estelar(+1)")
    if r["ndet"] >= 15: s += 1; w.append(f"{int(r['ndet'])}_deteccoes(+1)")
    if r["last"] - r["first"] >= 10: s += 1; w.append(f"{r['last']-r['first']:.0f}_d_de_historia(+1)")
    if r.get("gaia_fonte"): s -= 1; w.append("fonte_Gaia(-1)")
    if r.get("nao_checado"): s -= 3; w.append("anterioridade_nao_checada(-3)")
    return s, w


def escore_estranho(o):
    """Pontos aditivos, transparentes. Nenhum peso foi ajustado em dado real (v0.1)."""
    s = np.zeros(len(o)); why = [[] for _ in range(len(o))]
    for i, (_, r) in enumerate(o.iterrows()):
        if r["fonte"] == "ztf":
            if pd.notna(r.get("p_v04")):
                s[i] = round(10 * r["p_v04"], 2); why[i] = [f"v04_p={r['p_v04']:.2f}(AUC_teste_BTS 0,78; janela {min(30, r['last']-r['first']):.0f} d)" + ("; janela_incompleta" if r["last"] - r["first"] < 25 else "")]
                if r.get("gaia_fonte"): s[i] -= 1; why[i].append("fonte_Gaia(-1)")
                if r.get("nao_checado"): s[i] -= 3; why[i].append("anterioridade_nao_checada(-3)")
            else:
                s[i], why[i] = escore_ztf_linha(r); why[i].append("v03_sem_curva")
            continue
        if r["fonte"].startswith("arquivo_"):
            s[i] = -math.log10(max(r["pmin"], 1e-6)); why[i] = [f"pmin={r['pmin']:.3g}"]
            if r.get("spectype") == "STAR": s[i] -= 1; why[i].append("tipo_STAR(-1)")
            if r.get("gaia_fonte"): s[i] -= 1; why[i].append("fonte_Gaia(-1)")
            if r.get("nao_checado"): s[i] -= 3; why[i].append("anterioridade_nao_checada(-3)")
            continue
        if "hostless_candidate" in str(r["tags"]): s[i] += 2; why[i].append("sem_hospedeira(+2)")
        if r["dflux_rel"] > 1.0 and r["dt_h"] > 3: s[i] += 2; why[i].append(f"variacao_rapida({r['dflux_rel']:.1f}x em {r['dt_h']:.0f}h,+2)")
        if r["mag_max"] < 19.5: s[i] += 1; why[i].append(f"brilhante(m={r['mag_max']:.1f},+1)")
        if "faint_trails" in str(r["tags"]): s[i] += 1; why[i].append("rastro_fraco(+1)")
        if r["n_alert"] >= 3: s[i] += 1; why[i].append(f"{int(r['n_alert'])}_alertas(+1)")
        if r["snr_max"] > 30: s[i] += 1; why[i].append("snr>30(+1)")
        if r["pos_rms_as"] > 0.5: s[i] -= 3; why[i].append(f"possivel_movel(rms={r['pos_rms_as']:.1f}\",-3)")
        if r.get("gaia_fonte"): s[i] -= 1; why[i].append("fonte_Gaia_no_local(-1)")
        if r.get("nights", 1) >= 2: s[i] += 2; why[i].append(f"2_ou_mais_noites(intervalo {int(r['nights'])} d,+2)")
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
    p = np.sort(np.percentile(a, 99, axis=(0, 1)))
    if p[1] < 0.4 * p[2]: return 0.0   # campo com uma banda só: a imagem sai de uma cor e a saturação imitaria beleza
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
        if r["fonte"] == "rubin":
            ims = [(cutout_ls(r["ra"], r["dec"]), "Legacy Survey DR10, 0,5\"/px (observado)"), (cutout_fink(r["sid"], "Science"), "Rubin Science via Fink (observado)"),
                   (cutout_fink(r["sid"], "Difference"), "Rubin Difference via Fink (observado)")]
        else:
            ims = [(cutout_ls(r["ra"], r["dec"]), "Legacy Survey DR10, 0,5\"/px (observado)"), (cutout_ls(r["ra"], r["dec"], pix=0.15, size=256), "zoom 0,15\"/px (observado)"),
                   (cutout_ls(r["ra"], r["dec"], pix=2.0, size=256), "campo 2\"/px (observado)")]
        for j, (im, t) in enumerate(ims):
            a = ax[i][j]; a.axis("off")
            if im is not None: a.imshow(im)
            else: a.text(0.5, 0.5, "sem imagem", color="w", ha="center", va="center", transform=a.transAxes)
            a.text(0.5, 0.015, t, color="#9fd3ff", fontsize=6, ha="center", va="bottom", transform=a.transAxes, bbox=dict(fc="#0b1020", ec="none", alpha=.7))
        ax[i][0].text(0.02, 0.97, f"#{i+1} {r['id']}", color="w", fontsize=8, va="top", transform=ax[i][0].transAxes,
                      bbox=dict(fc="#0b1020", ec="none", alpha=.6))
    fig.tight_layout(); fig.savefig(path, dpi=130, facecolor=fig.get_facecolor()); plt.close(fig)


def processa(o, nome, max_consulta, reg, ledger, bts=None, tns=None):
    """escore barato -> consulta SIMBAD/Gaia nos mais promissores -> reescore dos não conhecidos."""
    if o.empty: return o, o
    o = o.copy(); o["gaia_fonte"] = False; o["nao_checado"] = False
    if nome == "rubin": o = historia(o)
    o = escore_estranho(o).sort_values("escore", ascending=False).head(max_consulta)
    o = marcar_conhecidos(o, reg, bts, tns)
    ledger.append({"etapa": "filtro_conhecido", "fonte": nome, "consultados": len(o), "conhecidos": int(o["conhecido"].sum()), "nao_checados": int(o["nao_checado"].sum()),
                   "sem_resposta": {k: int(o["motivo"].str.contains(f"nao_checado_(?:{p})(?:;|$)", regex=True).sum()) for k, p in (("simbad", "simbad|simbad_ned"), ("ned", "ned|simbad_ned"), ("gaia", "gaia"), ("tns", "tns"))}})
    novos = escore_estranho(o[~o["conhecido"]].drop(columns=["escore", "porque"]))
    novos["pct"] = novos["escore"].rank(pct=True) if len(novos) else []
    return o, novos.sort_values(["escore", "n_alert"], ascending=False)


def congela_prospectivo(out, hoje, novos, est, bel, ledger):
    """Congela o top-k do dia ANTES de existir rótulo: pool completo de não conhecidos com escore, idade, fallback/abstenção; entrada com hash encadeado."""
    d = f"{ROOT}/cacador_diario/prospectivo"; os.makedirs(d, exist_ok=True)
    if os.path.exists(f"{d}/LEDGER.jsonl") and any(json.loads(l)["data"] == hoje for l in open(f"{d}/LEDGER.jsonl") if l.strip()):
        log("prospectivo_ja_congelado_hoje"); return   # segunda rodada do dia não regrava o pool nem quebra o hash da primeira
    m = mjd_now(); p = novos.copy()
    p["idade_d"] = np.where(p["fonte"] == "ztf", m - p.get("first", np.nan), np.where(p["fonte"] == "rubin", m - p.get("t0", np.nan), np.nan))
    tem = p["p_v04"].notna() if "p_v04" in p else pd.Series(False, index=p.index)
    p["metodo"] = np.where(p["fonte"] == "ztf", np.where(tem, "v04", "fallback_v03"), "nao_calibrado")
    p["no_top_k"] = p["id"].isin(set(est["id"])); p["no_funil_bonito"] = p["id"].isin(set(bel["id"]))
    cols = ["id", "fonte", "ra", "dec", "escore", "idade_d", "metodo", "no_top_k", "no_funil_bonito", "n_alert", "tags"]
    pool = f"{d}/pool_{hoje}.csv"; p[[c for c in cols if c in p]].to_csv(pool, index=False)
    h = lambda f: hashlib.sha256(open(f, "rb").read()).hexdigest()
    led = f"{d}/LEDGER.jsonl"; prev = ""
    if os.path.exists(led):
        ls = open(led).read().strip().splitlines(); prev = hashlib.sha256(ls[-1].encode()).hexdigest() if ls else ""
    ent = {"data": hoje, "versao": VERSAO, "regra_conhecidos": REGRA_CONHECIDOS, "congelado_utc": utcnow().isoformat(timespec="seconds"), "k": len(est), "top_k": [{"id": r.id, "fonte": r.fonte, "escore": float(r.escore)} for r in est.itertuples()],
           "truncado": consultas_truncadas(ledger), "pool_n": len(p), "pool_sha256": h(pool), "codigo_sha256": h(os.path.abspath(__file__)), "fallback_v03": int((p["metodo"] == "fallback_v03").sum()),
           "idade_mediana_ztf_d": float(np.nanmedian(p.loc[p["fonte"] == "ztf", "idade_d"])) if (p["fonte"] == "ztf").any() else None, "anterior_sha256": prev}
    open(led, "a").write(json.dumps(ent, ensure_ascii=False) + "\n"); log("prospectivo_congelado", pool=len(p), top_k=[x["id"] for x in ent["top_k"]])


def snapshot_bts(hoje):
    """Guarda cópia datada do CSV do BTS com sha256 (rótulos ficam verificáveis por data-limite). Falha => registra e segue."""
    d = f"{ROOT}/cacador_diario/prospectivo/bts_snapshots"; os.makedirs(d, exist_ok=True)
    f = f"{d}/bts_{hoje}.csv.gz"
    if os.path.exists(f): return
    import gzip
    r = requests.get("https://sites.astro.caltech.edu/ztf/bts/explorer.php?f=s&subsample=trans&classstring=&format=csv", timeout=300)
    if r.status_code != 200 or "ZTFID" not in r.text[:20]: raise RuntimeError(f"BTS HTTP {r.status_code}")
    with gzip.open(f, "wt") as g: g.write(r.text)
    ent = {"data": hoje, "utc": utcnow().isoformat(timespec="seconds"), "sha256_gz": hashlib.sha256(open(f, "rb").read()).hexdigest(), "linhas": r.text.count("\n")}
    open(f"{d}/SNAPSHOTS.jsonl", "a").write(json.dumps(ent) + "\n"); log("bts_snapshot", **ent)


def tipos_bts(hoje):
    """ZTFID -> tipo espectroscópico no snapshot do dia (baixa se faltar). Falha => {} e o prospectivo segue excluindo pré-rotulados depois."""
    import gzip
    try:
        snapshot_bts(hoje)
        with gzip.open(f"{ROOT}/cacador_diario/prospectivo/bts_snapshots/bts_{hoje}.csv.gz", "rt") as g: b = pd.read_csv(g)
        b = b[b["type"].notna() & ~b["type"].astype(str).isin(["", "-", "nan"])]
        return dict(zip(b["ZTFID"].astype(str), b["type"].astype(str)))
    except Exception as e:
        log("bts_tipos_erro", err=str(e)); return {}


def novidade(motivo):
    """Frase do relatório: nunca chamar de novo o que já está no TNS."""
    for p in str(motivo).split(";"):
        if p.startswith("tns_sem_tipo:"): return f"JÁ REPORTADO no TNS como {p[13:]}, sem tipo; não é achado nosso"
    return "não checada no TNS" if "nao_checado_tns" in str(motivo) else "ausente da lista pública consultada (3\"; espelho parcial, não prova ausência no TNS), sem tipo no BTS"


def fontes_mal_checadas(ledger, limite=MAX_NAO_CHECADO):
    """Fontes em que o serviço de veto (Gaia, SIMBAD/NED) falhou para mais de `limite` dos objetos."""
    return [x["fonte"] for x in ledger if x.get("etapa") == "filtro_conhecido" and x["consultados"] and x["nao_checados"] / x["consultados"] > limite]


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--out", required=True); ap.add_argument("--hours", type=float, default=36)
    ap.add_argument("--top", type=int, default=5); ap.add_argument("--max_simbad", type=int, default=120)
    ap.add_argument("--fontes", default="rubin,ztf,arquivo")
    a = ap.parse_args(); os.makedirs(a.out, exist_ok=True)
    ledger = []; hoje = utcnow().strftime("%Y%m%d"); reg = carregar_registro(); ledger.append({"registro_ids": len(reg)})
    fontes = {"rubin": lambda: fonte_rubin(a.hours, ledger), "ztf": lambda: fonte_ztf(ledger), "arquivo": lambda: fonte_arquivo(ledger)}
    cons, nov = [], {}; parcial = []; bts = tipos_bts(hoje); ledger.append({"versao": VERSAO, "regra_conhecidos": REGRA_CONHECIDOS, "bts_classificados": len(bts)})
    os.makedirs(f"{AQUI}/cache_veto", exist_ok=True); abre_cache_veto(f"{AQUI}/cache_veto/{hoje}.json", hoje)
    tns = catalogo_tns(); ledger.append({"tns_espelho": None if tns is None else len(tns)})
    for nm in a.fontes.split(","):
        try: o = fontes[nm]()
        except Exception as e:
            log("fonte_erro", fonte=nm, err=str(e)); ledger.append({"fonte": nm, "erro": str(e)}); parcial.append(nm); continue
        log("fonte", nome=nm, n=len(o))
        if nm in ("rubin", "ztf") and len(o) == 0: parcial.append(nm); log("FONTE_VAZIA_RODADA_PARCIAL", fonte=nm)
        grupos = [(g, x) for g, x in o.groupby("fonte")] if len(o) else []
        for g, x in grupos:
            c, n = processa(x, "rubin" if g == "rubin" else g, a.max_simbad if not g.startswith("arquivo") else 60, reg, ledger, bts, tns)
            if len(c): cons.append(c)
            if len(n): nov[g] = n
    if not nov:
        log("sem_dados"); return 2
    mal = fontes_mal_checadas(ledger)
    if mal: log("VETO_FORA_DO_AR_RODADA_PARCIAL", fontes=mal)
    allc = pd.concat(cons, ignore_index=True); allc.drop(columns=["simbad", "gaia"], errors="ignore").to_csv(f"{a.out}/todos_consultados_{hoje}.csv", index=False)
    todos_novos = pd.concat(nov.values(), ignore_index=True)
    cols = ["id", "fonte", "sid", "ra", "dec", "mag_max", "snr_max", "n_alert", "nights", "pos_rms_as", "tags", "escore", "pct", "porque", "motivo"]
    # funil estranho: round-robin entre fontes (melhor percentil de cada uma), só quem tem escore > 0
    est, filas = [], {k: v[v["escore"] > 0].copy() for k, v in nov.items()}
    while len(est) < a.top and any(len(v) for v in filas.values()):
        for k in list(filas):
            if len(filas[k]) and len(est) < a.top: est.append(filas[k].iloc[0]); filas[k] = filas[k].iloc[1:]
    est = pd.DataFrame(est)
    # funil bonito: beleza do cutout LS DR10 entre os 40 melhores por escore
    cand_b = todos_novos[todos_novos["escore"] > 0].sort_values("escore", ascending=False).head(40).copy()
    cand_b["beleza"] = [beleza(cutout_ls(r.ra, r.dec)) for r in cand_b.itertuples()]
    bel = cand_b.sort_values("beleza", ascending=False).head(a.top)
    est[cols].to_csv(f"{a.out}/funil_estranho_{hoje}.csv", index=False); bel[cols + ["beleza"]].to_csv(f"{a.out}/funil_bonito_{hoje}.csv", index=False)
    sel = pd.concat([est.head(3), bel[~bel["id"].isin(est.head(3)["id"])].head(2)]).head(a.top)
    figura(sel, f"{a.out}/manha_{hoje}.png")
    resumo = "; ".join(f"{x['fonte']}: {x['consultados']} consultados, {x['conhecidos']} conhecidos" for x in ledger if x.get("etapa") == "filtro_conhecido")
    L = [f"# Caçador diário NEXO, {hoje} (v{VERSAO})", ""] + ([f"> **RODADA PARCIAL: o serviço de veto falhou para mais de {MAX_NAO_CHECADO:.0%} dos objetos em {', '.join(mal)}.** Lote prospectivo não congelado; refazer.", ""] if mal else []) + ([f"> **RODADA PARCIAL: fontes fora do ar ({', '.join(parcial)}).** Lote prospectivo não congelado.", ""] if parcial else []) + [ "> **RANKING NÃO CALIBRADO.** O escore é um índice de ordenação, não probabilidade de exotismo. A AUC do BTS (0,78) é retrospectiva, em objetos com curva de 30 d; não se aplica ao top-k diário (objetos jovens, pré-filtro e fallback). Validação em curso: teste prospectivo (prospectivo/).", "", "Rótulo: **suspeitamos**. Anterioridade só parcial: SIMBAD/NED (3\"), Gaia DR3 (1,5\"), TNS por lista pública (3\"; tipo exclui, sem tipo é contexto), SSO via Fink, tipos espectroscópicos do ZTF BTS, registro_conhecidos. Galáxia a menos de 3\" é contexto (hospedeira), não exclui.", "", f"Fontes e filtro: {resumo}.", ""]
    trunc = consultas_truncadas(ledger)
    if trunc: L += [f"> **COBERTURA TRUNCADA: {', '.join(trunc)} bateu no teto da consulta (Fink {TETO_FINK}, ALeRCE {TETO_ALERCE}).** Há objetos que não foram vistos; no ALeRCE ficam de fora os de menos detecções.", ""]
    for i, r in enumerate(sel.itertuples(), 1):
        funil = "bonito" if r.id in set(bel["id"]) and r.id not in set(est["id"]) else "estranho"
        L += [f"## {i}. {r.id} ({funil}; fonte {r.fonte})", f"- RA/Dec {r.ra:.5f} {r.dec:+.5f}; tags: {r.tags}", f"- m_AB(max)={r.mag_max:.2f}; S/N={r.snr_max:.0f}; alertas/detecções {int(r.n_alert)}; intervalo {r.nights:.0f} d; rms posição {r.pos_rms_as:.2f}\"" if pd.notna(r.mag_max) else f"- alertas/detecções {int(r.n_alert)}; intervalo {r.nights:.0f} d",
              f"- Escore {r.escore:g} (percentil {r.pct:.2f} na sua fonte): {r.porque}", f"- Novidade: {novidade(r.motivo)}", f"- Filtro de conhecidos: {r.motivo or 'nada encontrado'}",
              f"- Viewer: https://www.legacysurvey.org/viewer?ra={r.ra:.5f}&dec={r.dec:.5f}&layer=ls-dr10&zoom=15", ""]
    tip = allc[allc["motivo"].astype(str).str.contains("TNS:")]
    if len(tip): L += ["## Já classificados no TNS (não são achado nosso; servem para stories com o nome oficial)", ""] + [f"- {r.id}: {next(p for p in r.motivo.split(';') if p.startswith('TNS:'))[4:]}; RA/Dec {r.ra:.5f} {r.dec:+.5f}" for r in tip.itertuples()] + [""]
    L += ["## Limites", "- Escores aditivos, ver calibracao/ (injeção-recuperação de controle positivo). Ranking, não detecção.",
          "- Sem espectro: 'exótico' = sem contraparte nos catálogos acima, não = novo tipo.",
          "- Fonte arquivo (ANOM-PIX) tem recall <50% e topo dominado por falhas conhecidas do Redrock; entra só com o filtro Gaia/SIMBAD.",
          "- Metade B lacrada: o registro de conhecidos só fornece IDs de exclusão."]
    open(f"{a.out}/RELATORIO_{hoje}.md", "w").write("\n".join(L))
    json.dump(ledger, open(f"{a.out}/ledger_{hoje}.json", "w"), indent=1, default=str)
    h = {f: hashlib.sha256(open(f"{a.out}/{f}", "rb").read()).hexdigest() for f in sorted(os.listdir(a.out)) if not f.startswith("SHA") and os.path.isfile(f"{a.out}/{f}")}
    open(f"{a.out}/SHA256SUMS_{hoje}.txt", "w").write("\n".join(f"{v}  {k}" for k, v in h.items()))
    try: snapshot_bts(hoje)
    except Exception as e: log("bts_snapshot_erro", err=str(e))
    if parcial or mal:   # não congela lote prospectivo com fonte fora do ar (o pool seria incomparável entre dias)
        open(f"{a.out}/RODADA_PARCIAL.txt", "w").write("Fontes vazias/fora do ar: " + (",".join(parcial) or "nenhuma") + ". Veto não checado acima do limite: " + (",".join(mal) or "nenhum") + ". Lote prospectivo NÃO congelado.\n"); log("prospectivo_nao_congelado", fontes=parcial, veto=mal)
    else:
        try: congela_prospectivo(a.out, hoje, todos_novos, est, bel, ledger)
        except Exception as e: log("prospectivo_erro", err=str(e))
    log("pronto", out=a.out, sel=list(sel["id"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
