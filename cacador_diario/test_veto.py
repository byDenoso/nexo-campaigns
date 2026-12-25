"""Regressão do veto (v0.7): falso 'vazio' na virada RA 0/360 e em HTTP 200 com erro; validade do cache do dia. Uso: python3 test_veto.py"""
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


if __name__ == "__main__":
    test_posicao(); test_status(); test_cache(); print("3 testes ok")
