"""Regressão do veto (v0.7): falso 'vazio' na virada RA 0/360, em HTTP 200 com erro e com um serviço fora do ar (v0.8); validade do cache do dia. Uso: python3 test_veto.py"""
import json, os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import cacador as c

COL = {"simbad_lote": ("main_id", "otype", "nbref", "ra", "dec"), "ned_lote": ("prefname", "prefphytype", "ra", "dec"), "gaia_bloco": ("source_id", "ra", "dec", "parallax_over_error")}


def com_resposta(corpo, f, pos, http=200):
    """Roda a função de produção `f` com a resposta HTTP simulada `corpo`."""
    class R:
        status_code = http
        def json(self):
            if isinstance(corpo, Exception): raise corpo
            return corpo
    velho = c.requests.post, c.time.sleep; c.requests.post, c.time.sleep = lambda *a, **k: R(), lambda s: None; c.SIMBAD_FORA["caiu"] = False
    try: return getattr(c, f)(pos)
    finally: c.requests.post, c.time.sleep = velho; c.SIMBAD_FORA["caiu"] = False


def corpo(f, *radec, **extra):
    base = {"ra": 0.0, "dec": 0.0, "main_id": "X", "prefname": "X", "otype": "QSO", "prefphytype": "QSO", "source_id": 9}
    return {"metadata": [{"name": n} for n in COL[f]], "data": [[{**base, "ra": r, "dec": d}.get(n) for n in COL[f]] for r, d in radec], **extra}


def test_posicao():
    for f in COL:
        ache = lambda alvo, fonte: len(com_resposta(corpo(f, fonte), f, [alvo])[0])
        assert ache((10.0, 1.0), (10.0, 1.0)) == 1, f
        assert ache((359.9998, 0.0), (0.0002, 0.0)) == 1 and ache((0.0002, 0.0), (359.9998, 0.0)) == 1, f   # 1,44" na virada
        assert ache((10.0, 89.9999), (190.0, 89.9999)) == 1, f                                               # 0,72" por cima do polo
        assert ache((10.0, 1.0), (10.0, 1.002)) == 0, f                                                      # 7,2": fora do raio


def test_status():
    for f in COL:
        def r(b, http=200): return com_resposta(b, f, [(10.0, 1.0)], http)
        ruim = lambda x: x is None or x == [None]
        assert r(corpo(f)) == [[]], f                                     # vazio legítimo
        assert ruim(r(corpo(f, status="ERROR"))), f
        assert ruim(r(corpo(f, info=[{"name": "QUERY_STATUS", "value": "ERROR"}]))), f
        assert ruim(r(corpo(f, info=[{"name": "QUERY_STATUS", "value": "OVERFLOW"}]))), f
        assert ruim(r(corpo(f, error="pool timeout"))), f
        assert ruim(r({"metadata": [], "data": []})) and ruim(r({"data": []})) and ruim(r([])), f
        assert ruim(r(corpo(f, (None, 1.0)))), f
        assert ruim(r(ValueError("não é JSON"))) and ruim(r(corpo(f), 503)), f


def test_cache():
    n = []; fora = {2.0}
    def consulta(p): n.append(list(p)); return [None if x[0] in fora else [{"ra": x[0]}] for x in p]
    pos = [(1.0, 0.0), (2.0, 0.0), (3.0, 0.0)]
    with tempfile.TemporaryDirectory() as d:
        a = f"{d}/v.json"
        try:
            c.abre_cache_veto(a, "20261225"); assert c.com_cache("NED", 3.0, pos, consulta)[1] is None
            fora.clear(); c.abre_cache_veto(a, "20261225")                                 # nova rodada no mesmo dia: só repete o que falhou
            assert c.com_cache("NED", 3.0, pos, consulta) == [[{"ra": x}] for x in (1.0, 2.0, 3.0)] and n[-1] == [(2.0, 0.0)]
            k = len(n); c.com_cache("NED", 3.0, pos, consulta); assert len(n) == k
            c.com_cache("NED", 1.5, pos, consulta); c.com_cache("GAIA", 3.0, pos, consulta); assert len(n) == k + 2   # raio e serviço entram na chave
            c.abre_cache_veto(a, "20261226"); assert not c.CACHE_VETO["d"]                 # outro dia
            c.abre_cache_veto(a, "20261225"); assert c.CACHE_VETO["d"]
            j = json.load(open(a)); j["cab"]["versao"] = "x"; json.dump(j, open(a, "w")); c.abre_cache_veto(a, "20261225"); assert not c.CACHE_VETO["d"]
            open(a, "w").write("{cortado"); c.abre_cache_veto(a, "20261225"); assert not c.CACHE_VETO["d"]
        finally: c.CACHE_VETO.update(arq=None, d={})


def test_integracao():
    """Do veto ao gate de 10%: cada combinação de SIMBAD, NED e Gaia passa por processa() e fontes_mal_checadas()."""
    nomes = ("simbad_lote", "ned_lote", "gaia_lote", "historia"); velho = [getattr(c, n) for n in nomes]
    qso = {"main_id": "Q", "otype": "QSO", "ra": 10.0, "dec": 1.0}; nq = {**qso, "main_id": "NED:Q"}; gal = {**nq, "otype": "G"}
    tns = c.pd.DataFrame(columns=["ra", "dec", "nome", "tipo"])
    o = c.pd.DataFrame([dict(id=f"L{i}", fonte="rubin", ra=10.0 + i, dec=1.0, tags="", dflux_rel=0.0, dt_h=0.0, mag_max=21.0, snr_max=10.0, n_alert=1, pos_rms_as=0.0, nights=1) for i in range(10)])
    def roda(s, n, g=()):
        g = None if g is None else list(g); led = []
        for nome, v in zip(nomes, (s, n, g)): setattr(c, nome, lambda p, v=v: [v] * len(p))
        c.historia = lambda x: x
        t, novos = c.processa(o, "rubin", 120, (), led, None, tns)
        return bool(t.conhecido.all()), bool(t.nao_checado.all()), c.fontes_mal_checadas(led) == ["rubin"], led[0]["sem_resposta"], (novos.escore.max() if len(novos) else None)
    try:
        livre = roda([], []); assert livre[:3] == (False, False, False) and set(livre[3].values()) == {0}
        for s, n, g, falta in ((None, [], (), "simbad"), ([], None, (), "ned"), (None, [gal], (), "simbad"), ([], [], None, "gaia")):
            r = roda(s, n, g); assert r[:3] == (False, True, True) and r[3][falta] == 10 and sum(r[3].values()) == 10 and r[4] == livre[4] - 3, (s, n, g, r)
        r = roda(None, None); assert r[:3] == (False, True, True) and r[3]["simbad"] == r[3]["ned"] == 10
        for s, n, g in ((None, [nq], ()), ([qso], None, ()), ([qso], [], None)):                    # veto positivo vale mesmo com outro serviço fora
            assert roda(s, n, g)[:3] == (True, False, False), (s, n, g)
        for k, parcial in ((1, False), (2, True)):                                                  # 10% passa, 20% bloqueia
            led = []; c.simbad_lote = lambda p, k=k: [None] * k + [[]] * (len(p) - k); c.ned_lote = c.gaia_lote = lambda p: [[]] * len(p)
            c.processa(o, "rubin", 120, (), led, None, tns); assert (c.fontes_mal_checadas(led) == ["rubin"]) is parcial
    finally:
        for n, f in zip(nomes, velho): setattr(c, n, f)


if __name__ == "__main__":
    test_posicao(); test_status(); test_cache(); test_integracao(); print("4 testes ok")
