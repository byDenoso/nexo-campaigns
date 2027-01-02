"""Regressão do filtro 'já conhecido' (v0.5). Uso: python3 test_conhecidos.py [pasta cacador_diario com rodada_*/]
Falha na v0.4: a cadeia "NED:" dentro de "hospedeira:NED:..." descartava objetos com galáxia a menos de 3"."""
import glob, os, sys
import pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import cacador as c

def test_regra():
    contexto = ["hospedeira:NED:WISEA J101519.26+191733.9(G)", "ned_ctx:NED:WISEA J060820.37+092143.3(?);Gaia_fonte_sem_plx:123", "hospedeira:LEDA 1(G);hospedeira:NED:SDSS J1(G)", "", "nao_checado_gaia"]
    conhecidos = ["NED:3C 273(QSO)", "hospedeira:NED:X(G);SIMBAD:V* AB(V*)", "TNS:SN Ia", "BTS:SLSN-I", "Gaia_estrela:55", "Gaia_fonte_sem_plx:5;registro_conhecidos", "sistema_solar"]
    assert not any(map(c.eh_conhecido, contexto)); assert all(map(c.eh_conhecido, conhecidos))

def test_veto_fora_do_ar():
    l = [dict(etapa="filtro_conhecido", fonte="ztf", consultados=120, conhecidos=1, nao_checados=70), dict(etapa="filtro_conhecido", fonte="rubin", consultados=120, conhecidos=1, nao_checados=12), {"fonte": "x"}]
    assert c.fontes_mal_checadas(l) == ["ztf"]

def test_gaia_repete():
    """Bloco que falha é repetido em blocos menores; posição que nunca responde vira None (nao_checado), nunca 'sem fonte'."""
    velho = c.gaia_bloco; pos = [{"ra": float(i), "dec": 1.0} for i in range(20)]
    def falso(p): return None if len(p) > 5 or any(x[0] == 7.0 for x in p) else [[{"source_id": int(x[0])}] for x in p]
    c.gaia_bloco = falso
    try: g = c.gaia_lote(pos, espera=0)
    finally: c.gaia_bloco = velho
    assert g[7] is None and all(g[i] == [{"source_id": i}] for i in range(20) if i != 7)

def test_gaia_503():
    """503 repete o mesmo bloco; se persistir, o bloco vira None (nao_checado)."""
    velho = c.requests.post, c.time.sleep; n = []; oks = [3]
    class R:
        def __init__(self, s): self.status_code = s
        def json(self): return {"metadata": [{"name": k} for k in ("source_id", "ra", "dec", "parallax_over_error")], "data": [[9, 10.0, 1.0, None]]}
    c.requests.post, c.time.sleep = (lambda *a, **k: (n.append(1), R(200 if len(n) >= oks[0] else 503))[1]), lambda s: None
    try:
        assert c.gaia_bloco([(10.0, 1.0), (50.0, 1.0)]) == [[{"source_id": 9, "ra": 10.0, "dec": 1.0, "parallax_over_error": None}], []] and len(n) == 3
        n.clear(); oks[0] = 99; assert c.gaia_bloco([(10.0, 1.0)]) is None and len(n) == 4
    finally: c.requests.post, c.time.sleep = velho

def test_disjuntor_da_rodada():
    """SIMBAD fora: a 1ª fonte gasta 2 lotes x 2 tentativas; as seguintes, uma sondagem só; se responder, volta ao normal."""
    velho = c.requests.post, c.time.sleep; pos = [(10.0 + i, 1.0) for i in range(60)]; n = []; vivo = [False]
    class R:
        status_code = 200
        def json(self): return {"metadata": [{"name": k} for k in ("main_id", "otype", "nbref", "ra", "dec")], "data": [["X", "QSO", 1, 10.0, 1.0]]}
    def post(*a, **k):
        n.append(1)
        if not vivo[0]: raise OSError("fora do ar")
        return R()
    c.requests.post, c.time.sleep = post, lambda s: None; c.SIMBAD_FORA["caiu"] = False
    try:
        assert c.simbad_lote(pos) == [None] * 60 and len(n) == 4 and c.SIMBAD_FORA["caiu"]
        n.clear(); assert c.simbad_lote(pos) == [None] * 60 and len(n) == 1
        n.clear(); vivo[0] = True; r = c.simbad_lote(pos)
        assert len(n) == 4 and r[0][0]["main_id"] == "X" and r[1] == [] and not c.SIMBAD_FORA["caiu"]
    finally: c.requests.post, c.time.sleep = velho; c.SIMBAD_FORA["caiu"] = False

def test_beleza_uma_banda():
    """Campo com cobertura em uma banda só (imagem toda vermelha) não pode ganhar nota de beleza."""
    r = c.np.random.default_rng(1); base = r.integers(20, 40, (64, 64, 3)).astype("uint8"); cor = base.copy(); so_r = base.copy()
    cor[20:40, 20:40] = (200, 170, 120); so_r[20:40, 20:40, 0] = 200
    assert c.beleza(so_r) == 0.0 < c.beleza(cor)

def reaplica(pasta):
    """Reaplica a regra às rodadas gravadas (só leitura) e mostra o efeito."""
    for f in sorted(glob.glob(f"{pasta}/rodada_*/todos_consultados_*.csv")):
        t = pd.read_csv(f, low_memory=False); k = t.motivo.fillna("").map(c.eh_conhecido)
        assert not (k & ~t.conhecido).any(), "a regra nova não pode excluir mais do que a antiga"
        print(os.path.basename(f), "conhecidos gravados", int(t.conhecido.sum()), "-> regra v0.5", int(k.sum()), "| concorrem", int((~t.conhecido).sum()), "->", int((~k).sum()))

if __name__ == "__main__":
    test_regra(); test_veto_fora_do_ar(); test_gaia_repete(); test_gaia_503(); test_disjuntor_da_rodada(); test_beleza_uma_banda(); print("6 testes ok")
    reaplica(sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__)))
