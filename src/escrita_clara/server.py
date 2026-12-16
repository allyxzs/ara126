"""Servidor HTTP local do ARA 126, só em 127.0.0.1:1260."""
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from . import core
from .web import PAGINA

ROTAS_GET = {"/", "/api/health", "/api/demo"}
ROTAS_POST = {"/api/analisar"}


def fazer_handler():
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def _enviar(self, codigo, corpo, tipo="application/json; charset=utf-8"):
            dados = corpo.encode("utf-8") if isinstance(corpo, str) else corpo
            self.send_response(codigo)
            self.send_header("Content-Type", tipo)
            self.send_header("Content-Length", str(len(dados)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(dados)

        def _json(self, codigo, obj):
            self._enviar(codigo, json.dumps(obj, ensure_ascii=False))

        def do_GET(self):
            caminho = self.path.split("?")[0]
            if caminho == "/":
                self._enviar(200, PAGINA, "text/html; charset=utf-8")
            elif caminho == "/api/health":
                self._json(200, {"ok": True, "agente": "ara126",
                                 "nome": "Escrita Clara",
                                 "versao": core.VERSAO,
                                 "porta": core.PORTA_PADRAO})
            elif caminho == "/api/demo":
                self._json(200, {"ok": True, **core.demo()})
            elif caminho in ROTAS_POST:
                self._json(405, {"ok": False, "erro": "use POST /api/analisar"})
            else:
                self._json(404, {"ok": False, "erro": "rota não encontrada"})

        def do_POST(self):
            caminho = self.path.split("?")[0]
            if caminho in ROTAS_GET:
                self._json(405, {"ok": False, "erro": "método não permitido"})
                return
            if caminho not in ROTAS_POST:
                self._json(404, {"ok": False, "erro": "rota não encontrada"})
                return
            try:
                tamanho = int(self.headers.get("Content-Length", 0))
                if tamanho > 256 * 1024:
                    raise core.ErroEscrita("corpo da requisição grande demais")
                corpo = json.loads(self.rfile.read(tamanho) or b"{}")
                if not isinstance(corpo, dict) or not isinstance(
                        corpo.get("texto"), str):
                    raise core.ErroEscrita("campo texto (string) é obrigatório")
                analise = core.analisar_texto(
                    corpo.get("titulo", ""), corpo["texto"])
                self._json(200, {"ok": True, "analise": analise})
            except (ValueError, core.ErroEscrita) as e:
                self._json(400, {"ok": False, "erro": str(e)})

    return Handler


def servir(porta=core.PORTA_PADRAO):
    servidor = ThreadingHTTPServer(("127.0.0.1", porta), fazer_handler())
    print(f"ARA 126 · Escrita Clara em http://127.0.0.1:{porta}/")
    print("Editor de vidro aberto. Ctrl+C para fechar.")
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        pass
