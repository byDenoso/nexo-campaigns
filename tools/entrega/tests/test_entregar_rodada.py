import json, os, shutil, sys, tempfile, unittest
from pathlib import Path
from unittest import mock
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import entregar_rodada as E

NOW = "2026-12-21T15:00:00Z"


class Fluxo(unittest.TestCase):
    def setUp(self):
        self.d = Path(tempfile.mkdtemp())
        os.environ["NEXO_ENTREGA_DIR"] = str(self.d / "entregas")
        self.rel = self.d / "RESULTADO.md"
        self.rel.write_text("# resultado\nnumero 1,23 ± 0,04\n")
        self.cmd = ["abrir", "--frente", "CAMP-X", "--rodada", "r01", "--relatorio", str(self.rel),
                    "--resultado", "R", "--onde-parou", "O", "--proximo-teste", "T", "--destrava", "D", "--now", NOW]
        self.assertEqual(E.main(self.cmd), 0)
        self.rec = str(next((self.d / "entregas").glob("recibo_*.json")))

    def tearDown(self):
        shutil.rmtree(self.d)

    def R(self):
        return json.loads(Path(self.rec).read_text())

    def drive(self, nome, src, fid="IDX"):
        return E.main(["drive-ok", "--recibo", self.rec, "--nome", nome, "--file-id", fid, "--releitura", str(src), "--now", NOW])

    def ate_drive(self):
        self.assertEqual(self.drive("CAMP-X_r01_RESULTADO.md", self.rel, "ID_REL"), 0)
        self.assertEqual(E.main(["ficha", "--recibo", self.rec, "--now", NOW]), 0)
        ficha = self.d / "entregas" / "FICHA_CAMP-X_r01.md"
        self.assertEqual(self.drive("FICHA_CAMP-X_r01.md", ficha, "ID_FIC"), 0)

    def linha_relida(self, **mut):
        row = E.linha_fila(self.R())
        for k, v in mut.items():
            row[E.FILA_COLS.index(k)] = v
        f = self.d / "rd.json"
        f.write_text(json.dumps({"values": [row]}))
        return f

    def test_caminho_feliz(self):
        self.ate_drive()
        self.assertEqual(self.R()["estado"], "NO_DRIVE")
        self.assertEqual(E.main(["fila", "--recibo", self.rec]), 0)
        self.assertEqual(E.main(["fila-ok", "--recibo", self.rec, "--releitura", str(self.linha_relida()), "--linha", "3365"]), 0)
        self.assertEqual(self.R()["estado"], "NA_FILA")
        with mock.patch("subprocess.run", return_value=mock.Mock(returncode=0, stdout="https://x/c1\n", stderr="")) as m:
            self.assertEqual(E.main(["pr", "--recibo", self.rec]), 0)
            body = m.call_args[0][0][-3]
            self.assertIn("ID_REL", body)
        self.assertEqual(self.R()["estado"], "NOTIFICADO")
        self.assertEqual(E.main(["pr", "--recibo", self.rec]), 1)  # nao repete sem --forcar
        ficha = (self.d / "entregas" / "FICHA_CAMP-X_r01.md").read_text()
        self.assertIn("Proximo teste", ficha)

    def test_pr_antes_do_arquivo_e_recusado(self):
        with mock.patch("subprocess.run") as m:
            self.assertEqual(E.main(["pr", "--recibo", self.rec]), 1)
            m.assert_not_called()
        self.assertIn("PR recusado", self.R()["ultima_falha"]["motivo"])

    def test_pr_com_drive_mas_sem_fila_e_recusado(self):
        self.ate_drive()
        with mock.patch("subprocess.run") as m:
            self.assertEqual(E.main(["pr", "--recibo", self.rec]), 1)
            m.assert_not_called()

    def test_fila_antes_do_drive_e_recusada(self):
        self.assertEqual(E.main(["fila", "--recibo", self.rec]), 1)

    def test_releitura_truncada_para(self):
        trunc = self.d / "t.md"
        trunc.write_text("# resultado\n")
        self.assertEqual(self.drive("CAMP-X_r01_RESULTADO.md", trunc), 1)
        self.assertIn("difere do local", self.R()["ultima_falha"]["motivo"])
        self.assertEqual(self.R()["estado"], "PREPARADO")

    def test_fila_com_hash_errado_para(self):
        self.ate_drive()
        bad = self.linha_relida(nota="rodada=r01; sha256=0000")
        self.assertEqual(E.main(["fila-ok", "--recibo", self.rec, "--releitura", str(bad), "--linha", "9"]), 1)
        self.assertNotEqual(self.R()["estado"], "NA_FILA")

    def test_linha_sem_numero_lido(self):
        self.ate_drive()
        self.assertEqual(E.main(["fila-ok", "--recibo", self.rec, "--releitura", str(self.linha_relida())]), 1)

    def test_formatos_que_nao_abrem(self):
        for nome, dados in (("a.pdf", b"%PDF-1.4 truncado"), ("a.json", b"{x"), ("a.zip", b"PK nada"), ("a.md", b"\xff\xfe\x00bad"), ("a.csv", b"")):
            p = self.d / nome
            p.write_bytes(dados)
            with self.assertRaises(E.Falha, msg=nome):
                E.abre(p)

    def test_abrir_nao_cria_recibo_se_arquivo_nao_abre(self):
        bad = self.d / "x.pdf"
        bad.write_bytes(b"lixo")
        antes = len(list((self.d / "entregas").glob("recibo_*")))
        self.assertEqual(E.main(["abrir", "--frente", "F", "--rodada", "r9", "--relatorio", str(bad), "--resultado", "r",
                                 "--onde-parou", "o", "--proximo-teste", "t", "--destrava", "d", "--now", NOW]), 1)
        self.assertEqual(len(list((self.d / "entregas").glob("recibo_*"))), antes)

    def test_ficha_mostra_falha(self):
        trunc = self.d / "t.md"
        trunc.write_text("x")
        self.drive("CAMP-X_r01_RESULTADO.md", trunc)
        self.assertEqual(self.drive("CAMP-X_r01_RESULTADO.md", self.rel, "ID"), 0)
        self.assertNotIn("ultima_falha", self.R())


if __name__ == "__main__":
    unittest.main()
