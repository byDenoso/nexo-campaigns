import gzip, hashlib, json, os, sys, tempfile, datetime as dt
import pandas as pd
sys.path.insert(0, os.path.dirname(__file__)); import prospectivo as P

def monta():
    root = tempfile.mkdtemp(); d = f"{root}/cacador_diario/prospectivo"; os.makedirs(f"{d}/bts_snapshots")
    pool = pd.DataFrame({"id": ["ZTFa", "ZTFb", "ZTFc"], "fonte": "ztf", "no_top_k": [True, True, False]}); pool.to_csv(f"{d}/pool_20261201.csv", index=False)
    e = {"data": "20261201", "pool_sha256": P.sha(f"{d}/pool_20261201.csv"), "fallback_v03": 0, "anterior_sha256": ""}
    open(f"{d}/LEDGER.jsonl", "w").write(json.dumps(e) + "\n")
    def snap(data, rows):
        f = f"{d}/bts_snapshots/bts_{data}.csv.gz"
        with gzip.open(f, "wt") as g: pd.DataFrame(rows, columns=["ZTFID", "type"]).to_csv(g, index=False)
        open(f"{d}/bts_snapshots/SNAPSHOTS.jsonl", "a").write(json.dumps({"data": data, "sha256_gz": P.sha(f)}) + "\n")
    snap("20261201", [["ZTFc", "SN Ia"]])                                   # rótulo pré-existente de c
    snap("20261205", [["ZTFc", "SN Ia"]])
    snap("20261215", [["ZTFc", "SN Ia"], ["ZTFa", "SLSN-I"]])               # a: rótulo liberado em d14
    snap("20261221", [["ZTFc", "SN Ia"], ["ZTFa", "SLSN-I"], ["ZTFb", "TDE"]])  # b: rótulo liberado em d20
    return root, d

def test_rotulo_tardio_nao_entra_em_janela_curta():
    root, d = monta(); r, err = P.avalia(d, [7, 14, 30], dt.date(2026, 12, 31)); assert not err
    g = lambda w: r[r.janela_d == w].iloc[0]
    assert g(7).rotulados == 0 and g(7).snapshot == "20261205"              # a (d14) e b (d20) fora de d7
    assert g(14).rotulados == 1 and g(14).topk_exoticos == 1                # a entra em d14, b não
    assert g(30).rotulados == 2 and g(30).topk_exoticos == 2                # b só entra em d30
    assert g(30).pool_ztf_sem_pre_rotulo == 2                               # c (pré-rotulado) excluído

def test_janela_imatura_e_sem_snapshot():
    root, d = monta(); r, _ = P.avalia(d, [7, 30], dt.date(2026, 12, 5))
    assert (r.estado == "imaturo").all()                                   # D+7 = 08/12 > hoje
    open(f"{d}/bts_snapshots/SNAPSHOTS.jsonl", "w").write("")
    r2, err = P.avalia(d, [7], dt.date(2026, 12, 31)); assert not err and (r2.estado == "nao_avaliavel_sem_snapshot").all()   # nunca usa rótulo atual

def test_cadeia_quebrada_invalida():
    root, d = monta(); l = json.loads(open(f"{d}/LEDGER.jsonl").read()); l["anterior_sha256"] = "x"
    open(f"{d}/LEDGER.jsonl", "w").write(json.dumps(l) + "\n"); r, err = P.avalia(d, [7], dt.date(2026, 12, 31)); assert r is None and err

def test_snapshot_adulterado_invalida():
    root, d = monta()
    with gzip.open(f"{d}/bts_snapshots/bts_20261215.csv.gz", "wt") as g: g.write("ZTFID,type\nZTFb,TDE\n")
    r, err = P.avalia(d, [7], dt.date(2026, 12, 31)); assert r is None and any("snapshot" in x for x in err)

def test_versao_e_veto_incompleto_separados():
    root, d = monta()
    os.makedirs(f"{root}/cacador_diario/rodada_20261201")
    json.dump([{"etapa": "filtro_conhecido", "consultados": 120, "nao_checados": 70}], open(f"{root}/cacador_diario/rodada_20261201/ledger_20261201.json", "w"))
    r, err = P.avalia(d, [30], dt.date(2026, 12, 31)); assert not err
    assert r.iloc[0].versao == "0.4" and r.iloc[0].veto_max_sem_checagem == 0.583
    g = P.resumo_por_versao(r); assert len(g) == 1 and not g.iloc[0].veto_ok and g.iloc[0].precisao_at_k == 1.0

if __name__ == "__main__":
    for n, f in list(globals().items()):
        if n.startswith("test_"): f(); print("ok", n)
