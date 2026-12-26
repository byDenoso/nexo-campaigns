"""Veto pelo TNS (v0.6): até a v0.5 o caminho do ZTF nunca consultava o TNS e objetos já reportados saíam como novos. Uso: python3 test_tns.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import cacador as c

LIN = "<tr><td>{}<td>{}<td>2026/11/25.1<td>2461369.6<td>2026/11/25<td>2461369<td>NGC 283<td>{}<td>19.3<td>19.3<td><a href=x>{}</a><td>ZTF26x"
PAG = "<table><tr><th>R.A." + LIN.format("00:53:14.099", "-13:09:43.47", "Ic-BL", "2026akux") + LIN.format("07:38:34.729", "+28:36:35.07", "unk", "AT2026anad") + LIN.format("23:59:59.99", "-00:00:01.0", "unk", "AT2026zero")


def test_leitura():
    t = c.le_espelho_tns(PAG); assert list(t["nome"]) == ["2026akux", "AT2026anad", "AT2026zero"]
    assert abs(t.ra[0] - 13.308746) < 1e-5 and abs(t.dec[0] + 13.162075) < 1e-5 and t.dec[2] < 0


def test_regra():
    t = c.le_espelho_tns(PAG)
    com, sem = c.item_tns(13.308695, -13.162003, t), c.item_tns(114.64468, 28.60980, t)
    assert com == "TNS:2026akux(Ic-BL)" and c.eh_conhecido(com)
    assert sem == "tns_sem_tipo:AT2026anad" and not c.eh_conhecido(sem) and "JÁ REPORTADO" in c.novidade(sem)
    assert c.item_tns(114.64468, 28.6120, t) is None and c.item_tns(0.0001, -0.0003, t) == "tns_sem_tipo:AT2026zero"


def test_fora_do_ar():
    """Lista indisponível: nao_checado em toda linha de ZTF/Rubin (a rodada vira PARCIAL), nunca 'novo'."""
    velho = c.simbad_lote, c.ned_lote, c.gaia_lote; c.simbad_lote = c.ned_lote = lambda p, *a: [[] for _ in p]; c.gaia_lote = lambda p, *a: [[] for _ in p]
    try:
        o = c.pd.DataFrame([dict(id="ZTFx", fonte="ztf", ra=1.0, dec=1.0), dict(id="G", fonte="arquivo_escorefraco", ra=1.0, dec=1.0)])
        r = c.marcar_conhecidos(o, tns=None); assert list(r["nao_checado"]) == [True, False] and not r["conhecido"].any()
        assert c.novidade(r["motivo"][0]) == "não checada no TNS"
    finally: c.simbad_lote, c.ned_lote, c.gaia_lote = velho


if __name__ == "__main__":
    fs = [f for n, f in sorted(globals().items()) if n.startswith("test_")]
    for f in fs: f(); print("ok", f.__name__)
