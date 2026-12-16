import json
import sys
import threading
import unittest
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from escrita_clara import core
from escrita_clara.cli import main as cli_main
from escrita_clara.server import fazer_handler

TEXTO_CLARO = ("A biblioteca abre às oito. Os estudantes chegam cedo. "
               "A equipe ajuda quem precisa. O bairro inteiro usa o espaço.")
TEXTO_TRAVADO = (
    "É importante ressaltar que, no que diz respeito ao horário, foi "
    "decidido pela administração, após análise detalhada das demandas "
    "apresentadas pela comunidade, que o atendimento será estendido "
    "a fim de atender melhor os estudantes do bairro inteiro.")


class TestSilabasEFrases(unittest.TestCase):
    def test_silabas(self):
        self.assertEqual(core.contar_silabas("casa"), 2)
        self.assertEqual(core.contar_silabas("comunidade"), 5)
        self.assertEqual(core.contar_silabas("pão"), 1)

    def test_dividir_frases_milhar(self):
        partes = core.dividir_frases("Ganhou 1.200 títulos. Fechou cedo.")
        self.assertEqual(len(partes), 2)


class TestAnalise(unittest.TestCase):
    def test_texto_claro_legivel(self):
        a = core.analisar_texto("Claro", TEXTO_CLARO)
        self.assertGreater(a["legibilidade"], 60)
        self.assertEqual(a["frases_longas"], [])
        self.assertEqual(a["total_muletas"], 0)

    def test_texto_travado_detecta_problemas(self):
        a = core.analisar_texto("Travado", TEXTO_TRAVADO)
        self.assertLess(a["legibilidade"], 30)
        self.assertEqual(len(a["frases_longas"]), 1)
        self.assertGreaterEqual(len(a["passivas"]), 2)
        muletas = {m["muleta"] for m in a["muletas"]}
        self.assertIn("a fim de", muletas)
        self.assertIn("é importante ressaltar que", muletas)

    def test_indice_clareza_premia_texto_claro(self):
        claro = core.analisar_texto("Claro", TEXTO_CLARO)
        travado = core.analisar_texto("Travado", TEXTO_TRAVADO)
        self.assertGreater(claro["indice_clareza"], travado["indice_clareza"])
        self.assertTrue(0 <= travado["indice_clareza"] <= 100)

    def test_adverbios_e_repetidas(self):
        a = core.analisar_texto(
            "Teste",
            "Ele correu rapidamente e falou lentamente com a equipe. "
            "A equipe ouviu a equipe e a equipe decidiu tudo no fim.")
        self.assertEqual(len(a["adverbios_mente"]), 2)
        self.assertTrue(any(r["palavra"] == "equipe" for r in a["repetidas"]))

    def test_texto_curto_recusado(self):
        with self.assertRaises(core.ErroEscrita):
            core.analisar_texto("x", "oi.")


class TestDemoEGrafico(unittest.TestCase):
    def test_demo_valores_conferidos(self):
        d = core.demo()
        self.assertEqual(d, core.demo())
        self.assertEqual(d["data_referencia"], "2026-12-16")
        self.assertEqual(d["original"]["palavras"], 106)
        self.assertEqual(d["original"]["legibilidade"], 5.5)
        self.assertEqual(d["revisado"]["legibilidade"], 52.6)
        self.assertEqual(d["ganho_legibilidade"], 47.1)
        self.assertEqual(d["ganho_clareza"], 67)
        self.assertEqual(len(d["original"]["frases_longas"]), 2)
        self.assertEqual(d["revisado"]["total_muletas"], 0)

    def test_relatorio_demo(self):
        r = core.relatorio_demo(core.demo())
        self.assertIn("ANTES", r)
        self.assertIn("DEPOIS", r)
        self.assertIn("não é corretor gramatical", r)

    def test_grafico_deterministico(self):
        self.assertEqual(core.grafico_svg(), core.grafico_svg())
        self.assertIn("#38bdf8", core.grafico_svg())
        self.assertIn("52,6", core.grafico_svg())


class TestCli(unittest.TestCase):
    def test_versao_e_demo(self):
        self.assertEqual(cli_main(["--version"]), 0)
        self.assertEqual(cli_main(["demo"]), 0)

    def test_analisar_exemplo(self):
        raiz = Path(__file__).resolve().parents[1]
        self.assertEqual(
            cli_main(["analisar", str(raiz / "exemplo" / "texto.json")]), 0)

    def test_comando_desconhecido(self):
        self.assertEqual(cli_main(["voar"]), 2)


class TestServidor(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.servidor = ThreadingHTTPServer(("127.0.0.1", 0), fazer_handler())
        cls.base = f"http://127.0.0.1:{cls.servidor.server_address[1]}"
        cls.fio = threading.Thread(target=cls.servidor.serve_forever, daemon=True)
        cls.fio.start()

    @classmethod
    def tearDownClass(cls):
        cls.servidor.shutdown()

    def _chamar(self, caminho, metodo="GET", corpo=None):
        dados = json.dumps(corpo).encode() if corpo is not None else None
        req = urllib.request.Request(
            self.base + caminho, data=dados, method=metodo,
            headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req) as r:
                return r.status, r.read().decode()
        except urllib.error.HTTPError as e:
            return e.code, e.read().decode()

    def test_porta_padrao(self):
        self.assertEqual(core.PORTA_PADRAO, 1260)

    def test_pagina_editor_sem_cdn(self):
        status, html = self._chamar("/")
        self.assertEqual(status, 200)
        self.assertIn("Escrita Clara", html)
        self.assertIn('id="editor"', html)
        self.assertIn("#38bdf8", html)
        self.assertNotIn("https://", html)
        self.assertNotIn("http://", html.replace("http://127.0.0.1", ""))

    def test_health_e_demo(self):
        status, corpo = self._chamar("/api/health")
        dados = json.loads(corpo)
        self.assertEqual(status, 200)
        self.assertEqual(
            {k: dados[k] for k in ("ok", "agente", "porta")},
            {"ok": True, "agente": "ara126", "porta": 1260})
        status, corpo = self._chamar("/api/demo")
        self.assertEqual(json.loads(corpo)["ganho_clareza"], 67)

    def test_post_analisar(self):
        status, corpo = self._chamar(
            "/api/analisar", "POST", {"titulo": "T", "texto": TEXTO_CLARO})
        dados = json.loads(corpo)
        self.assertEqual(status, 200)
        self.assertGreater(dados["analise"]["legibilidade"], 60)

    def test_erros(self):
        self.assertEqual(self._chamar("/api/analisar", "POST",
                                       {"texto": "oi"})[0], 400)
        self.assertEqual(self._chamar("/api/analisar", "POST", {})[0], 400)
        self.assertEqual(self._chamar("/api/nada")[0], 404)
        self.assertEqual(self._chamar("/api/analisar")[0], 405)
        self.assertEqual(self._chamar("/api/health", "POST", {})[0], 405)


if __name__ == "__main__":
    unittest.main()
