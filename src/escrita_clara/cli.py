"""CLI do ARA 126 Escrita Clara."""
import argparse
import json
import sys
from pathlib import Path

from . import core
from .server import servir

AJUDA = """ARA 126 · Escrita Clara 1.0.0
Frase curta, verbo forte, ideia por vez.

Escrever textos diretos, organizados e revisados: legibilidade
(Flesch adaptado ao português), frases longas, voz passiva,
advérbios em -mente, muletas burocráticas com substituição
sugerida e índice de clareza transparente. Heurística local de
estilo — não é corretor gramatical. Nada sai da máquina.

Uso:
  ./bin/ara126 demo                      antes/depois offline (texto fictício)
  ./bin/ara126 demo --json               a mesma demo em JSON
  ./bin/ara126 analisar exemplo/texto.json
                                         analisa {"titulo": "...", "original": "..."}
                                         ou {"titulo": "...", "texto": "..."}
  ./bin/ara126 analisar meu.json --json
  ./bin/ara126 grafico [arquivo]         SVG determinístico (padrão: stdout)
  ./bin/ara126 serve [--porta 1260]      editor em http://127.0.0.1:1260/
  ./bin/ara126 --version                 versão
  ./bin/ara126 help                      esta ajuda
"""


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv or argv[0] in ("help", "-h", "--help"):
        print(AJUDA)
        return 0
    if argv[0] in ("--version", "-v", "version"):
        print(f"ara126 {core.VERSAO}")
        return 0
    comando, resto = argv[0], argv[1:]
    p = argparse.ArgumentParser(prog=f"ara126 {comando}")
    try:
        if comando == "demo":
            d = core.demo()
            if "--json" in resto:
                print(json.dumps({"ok": True, **d}, ensure_ascii=False, indent=2))
            else:
                sys.stdout.write(core.relatorio_demo(d))
        elif comando == "analisar":
            p.add_argument("arquivo")
            p.add_argument("--json", action="store_true")
            a = p.parse_args(resto)
            bruto = json.loads(Path(a.arquivo).read_text(encoding="utf-8"))
            texto = bruto.get("texto") or bruto.get("original")
            if not isinstance(texto, str):
                raise core.ErroEscrita(
                    'arquivo precisa de {"titulo": "...", "texto": "..."}')
            analise = core.analisar_texto(bruto.get("titulo", ""), texto)
            if a.json:
                print(json.dumps({"ok": True, "analise": analise},
                                 ensure_ascii=False, indent=2))
            else:
                sys.stdout.write(core.relatorio_analise(analise))
        elif comando == "grafico":
            p.add_argument("arquivo", nargs="?")
            a = p.parse_args(resto)
            svg = core.grafico_svg()
            if a.arquivo:
                destino = Path(a.arquivo)
                destino.parent.mkdir(parents=True, exist_ok=True)
                destino.write_text(svg, encoding="utf-8")
                print(f"gráfico em {destino}")
            else:
                sys.stdout.write(svg)
        elif comando == "serve":
            p.add_argument("--porta", type=int, default=core.PORTA_PADRAO)
            a = p.parse_args(resto)
            if not 1 <= a.porta <= 65535:
                raise core.ErroEscrita(f"porta inválida: {a.porta}")
            servir(a.porta)
        else:
            print(f"comando desconhecido: {comando}\n\n{AJUDA}", file=sys.stderr)
            return 2
    except (core.ErroEscrita, OSError, ValueError) as e:
        print(f"erro: {e}", file=sys.stderr)
        return 1
    return 0
