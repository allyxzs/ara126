#!/usr/bin/env python3
"""Gera assets/print.png e assets/demo.gif (1000x620) com PIL.

Cena: o editor de vidro preto com neon azul-céu da UI real — texto
do comunicado original à esquerda (frase longa sublinhada em âmbar)
e os números grandes de legibilidade/clareza à direita. No GIF, a
revisão acontece: os números sobem do original para o revisado.
Números lidos da demo de verdade (bin/ara126 demo --json).
"""
import json
import os
import subprocess

from PIL import Image, ImageDraw, ImageFont

RAIZ = os.path.join(os.path.dirname(__file__), "..")
L, A = 1000, 620
FUNDO = (3, 7, 18)
VIDRO = (10, 18, 32)
NEON = (56, 189, 248)
CLARO = (224, 242, 254)
SUAVE = (125, 211, 252)
AMBAR = (251, 191, 36)


def fonte(tamanho, negrito=False, serifada=False):
    if serifada:
        nomes = ["DejaVuSerif-Bold.ttf" if negrito else "DejaVuSerif.ttf"]
    else:
        nomes = ["DejaVuSans-Bold.ttf" if negrito else "DejaVuSans.ttf"]
    for nome in nomes:
        for pasta in ("/usr/share/fonts/truetype/dejavu/", "/usr/share/fonts/"):
            caminho = pasta + nome
            if os.path.exists(caminho):
                return ImageFont.truetype(caminho, tamanho)
    return ImageFont.load_default()


def dados_demo():
    saida = subprocess.run(
        [os.path.join(RAIZ, "bin", "ara126"), "demo", "--json"],
        capture_output=True, text=True, check=True)
    return json.loads(saida.stdout)


def quebrar(dr, texto, fnt, largura):
    linhas, atual = [], ""
    for palavra in texto.split():
        teste = (atual + " " + palavra).strip()
        if dr.textlength(teste, font=fnt) <= largura:
            atual = teste
        else:
            linhas.append(atual)
            atual = palavra
    if atual:
        linhas.append(atual)
    return linhas


def cena(demo, progresso):
    """progresso 0 = original travado; 1 = revisado claro."""
    o, r = demo["original"], demo["revisado"]
    leg = o["legibilidade"] + (r["legibilidade"] - o["legibilidade"]) * progresso
    cla = o["indice_clareza"] + (r["indice_clareza"] - o["indice_clareza"]) * progresso
    img = Image.new("RGB", (L, A), FUNDO)
    dr = ImageDraw.Draw(img, "RGBA")
    for i in range(60):
        dr.ellipse([760 - i * 6, -260 + i * 3, 1240 - i * 6, 220 - i * 3],
                   fill=(12, 74, 110, 7))
    dr.text((36, 28), "126 · Escrita Clara", font=fonte(34, True), fill=CLARO)
    dr.text((36, 72), "Frase curta, verbo forte, ideia por vez.",
            font=fonte(17), fill=SUAVE)
    rotulos = ["Original", "Revisado", "Texto meu"]
    ativo = 0 if progresso < 0.5 else 1
    for i, rotulo in enumerate(rotulos):
        x = 620 + i * 118
        if i == ativo:
            dr.rounded_rectangle([x, 34, x + 108, 68], 17, fill=NEON)
            dr.text((x + 54, 51), rotulo, font=fonte(15, True),
                    fill=(2, 19, 31), anchor="mm")
        else:
            dr.rounded_rectangle([x, 34, x + 108, 68], 17,
                                 fill=(255, 255, 255, 16),
                                 outline=(56, 189, 248, 110), width=1)
            dr.text((x + 54, 51), rotulo, font=fonte(15), fill=CLARO, anchor="mm")
    # editor-herói
    dr.rounded_rectangle([36, 116, 620, 560], 22, fill=VIDRO + (238,),
                         outline=(56, 189, 248, 90), width=2)
    dr.text((62, 138), "EDITOR · EDITE E VEJA AO VIVO",
            font=fonte(14, True), fill=SUAVE)
    texto = demo["original_texto"] if progresso < 0.5 else demo["revisado_texto"]
    fnt = fonte(18, serifada=True)
    y = 176
    for linha in quebrar(dr, texto, fnt, 520)[:10]:
        dr.text((62, y), linha, font=fnt, fill=(240, 249, 255))
        if progresso < 0.5:  # frase longa sublinhada em âmbar
            largura = dr.textlength(linha, font=fnt)
            dr.line([(62, y + 26), (62 + largura, y + 26)], fill=AMBAR, width=2)
        y += 33
    palavras = o["palavras"] if progresso < 0.5 else r["palavras"]
    frases = o["frases"] if progresso < 0.5 else r["frases"]
    dr.text((62, 522), f"{palavras} palavras · {frases} frases · análise local ao vivo",
            font=fonte(14), fill=SUAVE)
    # números grandes
    dr.rounded_rectangle([644, 116, 964, 360], 22, fill=VIDRO + (238,),
                         outline=(56, 189, 248, 90), width=2)
    dr.text((670, 136), "LEGIBILIDADE AO VIVO", font=fonte(14, True), fill=SUAVE)
    dr.text((670, 162), f"{leg:.0f}", font=fonte(92, True), fill=NEON)
    dr.text((812, 222), "/100", font=fonte(26, True), fill=SUAVE)
    dr.text((670, 272), f"{cla:.0f}", font=fonte(52, True), fill=(125, 211, 252))
    dr.text((762, 300), "índice de clareza", font=fonte(15), fill=SUAVE)
    longas = len(o["frases_longas"]) if progresso < 0.5 else 0
    dr.rounded_rectangle([644, 384, 964, 500], 22, fill=(0, 0, 0, 130),
                         outline=(251, 191, 36, 160) if longas else (56, 189, 248, 160),
                         width=2)
    if longas:
        dr.text((670, 404), f"{longas} frases longas p/ quebrar",
                font=fonte(18, True), fill=AMBAR)
        dr.text((670, 438), f"{o['total_muletas']} muletas · {len(o['passivas'])} passivas",
                font=fonte(16), fill=CLARO)
    else:
        dr.text((670, 404), "Texto enxuto: publique.", font=fonte(19, True), fill=NEON)
        dr.text((670, 438), "0 frases longas · 0 muletas · 0 passivas",
                font=fonte(16), fill=CLARO)
    dr.text((36, 582), "local e privado · 127.0.0.1:1260 · heurística de estilo, não corretor gramatical",
            font=fonte(14), fill=SUAVE)
    return img


def main():
    demo = dados_demo()
    os.makedirs(os.path.join(RAIZ, "assets"), exist_ok=True)
    cena(demo, 0.0).save(os.path.join(RAIZ, "assets", "print.png"))
    quadros = [cena(demo, i / 11) for i in range(12)]
    quadros[0].save(os.path.join(RAIZ, "assets", "demo.gif"), save_all=True,
                    append_images=quadros[1:], duration=300, loop=0)
    print("print.png e demo.gif gerados (1000x620, 12 quadros)")


if __name__ == "__main__":
    main()
