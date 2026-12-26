import os, sys
sys.path.insert(0, os.path.dirname(__file__)); import cacador as C

class R:
    status_code = 200; text = "x"
    def __init__(self, j): self.j = j
    def json(self): return self.j

def test_alerce_no_teto_marca_truncado():
    item = lambda i: {"oid": f"z{i}", "meanra": 1.0, "meandec": 1.0, "ndet": 9, "firstmjd": 1, "lastmjd": 2, "stellar": False, "class": "CEP", "probability": 0.9}
    C.requests.get = lambda *a, **k: R({"items": [item(i) for i in range(C.TETO_ALERCE)]}); C.aplica_v04 = lambda o: o.assign(p_v04=float("nan"))
    led = []; C.fonte_ztf(led)
    assert C.consultas_truncadas(led) == ["alerce_stamp_classifier", "alerce_lc_classifier"]

def test_abaixo_do_teto_nao_marca():
    led = []; C.marca_teto(led, "fink_x", C.TETO_FINK - 1, C.TETO_FINK); assert C.consultas_truncadas(led) == []
    C.marca_teto(led, "fink_x", C.TETO_FINK, C.TETO_FINK); assert C.consultas_truncadas(led) == ["fink_x"]

if __name__ == "__main__":
    for n, f in list(globals().items()):
        if n.startswith("test_"): f(); print("ok", n)
