"""Fonte ZTF sem dado na janela ou com erro marca a rodada como parcial (caso real de 02/01/2027)."""
import inspect, cacador as c
class R:
    def json(self): return {"items": []}
c.requests.get = lambda *a, **k: R()
assert len(c.fonte_ztf([])) == 0, "janela vazia deve devolver tabela vazia, nao erro"
src = inspect.getsource(c.main)
bloco = src[src.index("except Exception as e:", src.index("o = fontes[nm]()")):src.index('log("fonte", nome=nm')]
assert "parcial.append(nm)" in bloco, "fonte com erro deve entrar em parcial"
print("ok")
