"""Núcleo do ARA 126 Escrita Clara.

Escrever textos diretos, organizados e revisados, sem sair da
máquina: legibilidade (Flesch adaptado ao português), frases
longas, voz passiva, advérbios em -mente, muletas burocráticas com
substituição sugerida, palavras repetidas e um índice de clareza
transparente. Heurística local determinística — revisor de estilo,
não corretor gramatical.
"""
import json
import re
from collections import Counter
from pathlib import Path

VERSAO = "1.0.0"
PORTA_PADRAO = 1260
DATA_REFERENCIA = "2026-12-16"
RAIZ = Path(__file__).resolve().parents[2]

VOGAIS = "aeiouáéíóúâêôãõàü"
STOPWORDS = {
    "a", "o", "as", "os", "um", "uma", "uns", "umas", "de", "do", "da",
    "dos", "das", "em", "no", "na", "nos", "nas", "por", "pelo", "pela",
    "para", "com", "sem", "que", "e", "ou", "mas", "se", "ao", "à",
    "aos", "às", "foi", "foram", "é", "são", "será", "como", "mais",
    "muito", "já", "também", "esse", "essa", "este", "esta", "isso",
}

# Muleta -> substituição direta sugerida.
MULETAS = {
    "é importante ressaltar que": "(corte: vá direto ao ponto)",
    "vale ressaltar que": "(corte: vá direto ao ponto)",
    "no que diz respeito a": "sobre",
    "em relação a": "sobre",
    "com o objetivo de": "para",
    "a fim de": "para",
    "de forma a": "para",
    "tendo em vista": "como",
    "no âmbito de": "em",
    "de certa forma": "(corte ou seja preciso)",
    "na verdade": "(corte, se não houver contraste)",
    "basicamente": "(corte)",
    "literalmente": "(corte, salvo uso literal)",
    "simplesmente": "(corte)",
    "através de": "por",
    "devido ao fato de que": "porque",
    "em virtude de": "por causa de",
}

RE_PALAVRA = re.compile(r"[A-Za-zÀ-ÖØ-öø-ÿ]+(?:[-'][A-Za-zÀ-ÖØ-öø-ÿ]+)?")
RE_FRASE = re.compile(r"[^.!?…]+[.!?…]+[\"”»)]?|[^.!?…]+$")
RE_PASSIVA = re.compile(
    r"\b(foi|foram|é|são|era|eram|será|serão|seja|sejam)\s+"
    r"([a-záéíóúâêôãõç]+(?:ado|ada|ados|adas|ido|ida|idos|idas))\b",
    re.IGNORECASE,
)


class ErroEscrita(Exception):
    pass


def contar_silabas(palavra):
    """Estimativa por grupos vocálicos (ditongo conta como um grupo)."""
    grupos = 0
    dentro = False
    for letra in palavra.lower():
        if letra in VOGAIS:
            if not dentro:
                grupos += 1
            dentro = True
        else:
            dentro = False
    return max(1, grupos)


def dividir_frases(texto):
    limpo = re.sub(r"\s+", " ", texto).replace("\u0001", " ").strip()
    limpo = re.sub(r"(\d)\.(\d{3}\b)",
                   lambda m: m.group(1) + "\u0001" + m.group(2), limpo)
    partes = RE_FRASE.findall(limpo)
    return [p.replace("\u0001", ".").strip() for p in partes if len(p.strip()) > 1]


def _faixa_legibilidade(valor):
    if valor >= 75:
        return "muito fácil (leitura fluida para qualquer público)"
    if valor >= 60:
        return "fácil (público geral)"
    if valor >= 45:
        return "médio (exige atenção)"
    if valor >= 30:
        return "difícil (público especializado)"
    return "muito difícil (reescreva)"


def analisar_texto(titulo, texto):
    if not isinstance(texto, str) or len(texto.strip()) < 20:
        raise ErroEscrita("texto curto demais: cole ao menos duas frases")
    if len(texto) > 60000:
        raise ErroEscrita("texto grande demais (limite de 60 mil caracteres)")
    frases = dividir_frases(texto)
    palavras = RE_PALAVRA.findall(texto)
    if not frases or not palavras:
        raise ErroEscrita("nenhuma frase reconhecida no texto")
    paragrafos = [p for p in re.split(r"\n\s*\n", texto.strip()) if p.strip()]

    silabas = sum(contar_silabas(p) for p in palavras)
    palavras_por_frase = len(palavras) / len(frases)
    silabas_por_palavra = silabas / len(palavras)
    # Flesch adaptado ao português (constantes usuais da literatura).
    legibilidade = 248.835 - 1.015 * palavras_por_frase - 84.6 * silabas_por_palavra
    legibilidade = round(max(0.0, min(100.0, legibilidade)), 1)

    frases_detalhe = []
    for i, frase in enumerate(frases, 1):
        n = len(RE_PALAVRA.findall(frase))
        frases_detalhe.append({"indice": i, "palavras": n, "texto": frase,
                               "longa": n > 25})
    frases_longas = [f for f in frases_detalhe if f["longa"]]
    frase_mais_longa = max(frases_detalhe, key=lambda f: f["palavras"])

    passivas = [{"trecho": m.group(0)} for m in RE_PASSIVA.finditer(texto)]
    adverbios = [p.lower() for p in palavras if p.lower().endswith("mente")
                 and len(p) > 7]
    texto_baixo = texto.lower()
    muletas = []
    for muleta, troca in MULETAS.items():
        ocorrencias = texto_baixo.count(muleta)
        if ocorrencias:
            muletas.append({"muleta": muleta, "ocorrencias": ocorrencias,
                            "sugestao": troca})
    muletas.sort(key=lambda m: (-m["ocorrencias"], m["muleta"]))
    total_muletas = sum(m["ocorrencias"] for m in muletas)

    complexas = [p for p in palavras if contar_silabas(p) >= 4]
    freq = Counter(p.lower() for p in palavras
                   if p.lower() not in STOPWORDS and len(p) > 3)
    repetidas = [{"palavra": p, "vezes": n} for p, n in freq.most_common(8)
                 if n >= 3]
    paragrafos_longos = sum(
        1 for p in paragrafos if len(RE_PALAVRA.findall(p)) > 120)

    # Índice de clareza transparente (0–100): legibilidade pesa 50,
    # frases curtas 20, voz ativa 15, sem muletas 15; penalidades
    # proporcionais e limitadas.
    indice = 0.5 * legibilidade
    indice += 20 * max(0.0, 1 - len(frases_longas) / max(1, len(frases)))
    indice += 15 * max(0.0, 1 - len(passivas) / max(1, len(frases)))
    indice += 15 * max(0.0, 1 - total_muletas / max(1, len(frases)))
    indice_clareza = int(round(max(0.0, min(100.0, indice))))

    sugestoes = []
    if frases_longas:
        sugestoes.append(
            f"{len(frases_longas)} frase(s) com mais de 25 palavras: "
            "quebre em duas, uma ideia por frase.")
    if passivas:
        sugestoes.append(
            f"{len(passivas)} construção(ões) passiva(s) (ex.: "
            f"“{passivas[0]['trecho']}”): diga quem faz a ação.")
    if muletas:
        m = muletas[0]
        sugestoes.append(
            f"Troque “{m['muleta']}” por “{m['sugestao']}” "
            f"({total_muletas} muleta(s) no total).")
    if len(adverbios) >= 3:
        sugestoes.append(
            f"{len(adverbios)} advérbios em -mente: corte os que não "
            "mudam o sentido e prefira verbos fortes.")
    if paragrafos_longos:
        sugestoes.append(
            f"{paragrafos_longos} parágrafo(s) com mais de 120 palavras: "
            "divida por ideia e abra com a frase principal.")
    if repetidas:
        sugestoes.append(
            f"“{repetidas[0]['palavra']}” aparece {repetidas[0]['vezes']} "
            "vezes: varie ou corte as repetições sem função.")
    if not sugestoes:
        sugestoes.append("Texto enxuto: leia em voz alta uma vez e publique.")

    return {
        "titulo": (titulo or "").strip() or "Texto sem título",
        "palavras": len(palavras),
        "frases": len(frases),
        "paragrafos": len(paragrafos),
        "caracteres": len(texto),
        "tempo_leitura_min": round(len(palavras) / 200, 1),
        "palavras_por_frase": round(palavras_por_frase, 1),
        "silabas_por_palavra": round(silabas_por_palavra, 2),
        "legibilidade": legibilidade,
        "faixa_legibilidade": _faixa_legibilidade(legibilidade),
        "frase_mais_longa": frase_mais_longa,
        "frases_longas": frases_longas,
        "frases_detalhe": frases_detalhe,
        "passivas": passivas,
        "adverbios_mente": adverbios,
        "muletas": muletas,
        "total_muletas": total_muletas,
        "palavras_complexas_pct": round(100 * len(complexas) / len(palavras), 1),
        "repetidas": repetidas,
        "paragrafos_longos": paragrafos_longos,
        "indice_clareza": indice_clareza,
        "sugestoes": sugestoes,
    }


def _ler_exemplo():
    caminho = RAIZ / "exemplo" / "texto.json"
    return json.loads(caminho.read_text(encoding="utf-8"))


def demo():
    bruto = _ler_exemplo()
    original = analisar_texto(bruto["titulo"] + " (original)", bruto["original"])
    revisado = analisar_texto(bruto["titulo"] + " (revisado)", bruto["revisado"])
    return {
        "data_referencia": DATA_REFERENCIA,
        "titulo": bruto["titulo"],
        "original_texto": bruto["original"],
        "revisado_texto": bruto["revisado"],
        "original": original,
        "revisado": revisado,
        "ganho_legibilidade": round(
            revisado["legibilidade"] - original["legibilidade"], 1),
        "ganho_clareza": revisado["indice_clareza"] - original["indice_clareza"],
    }


def _fmt(valor):
    return str(valor).replace(".", ",")


def relatorio_analise(a):
    linhas = [
        f"“{a['titulo']}”",
        f"{a['palavras']} palavras · {a['frases']} frases · "
        f"{a['paragrafos']} parágrafo(s) · leitura de "
        f"{_fmt(a['tempo_leitura_min'])} min",
        f"Legibilidade {_fmt(a['legibilidade'])}/100 — {a['faixa_legibilidade']}",
        f"Índice de clareza {a['indice_clareza']}/100 · "
        f"{_fmt(a['palavras_por_frase'])} palavras/frase · "
        f"{_fmt(a['palavras_complexas_pct'])}% de palavras complexas (4+ sílabas)",
        f"Frases longas (>25 palavras): {len(a['frases_longas'])} · "
        f"passivas: {len(a['passivas'])} · "
        f"advérbios -mente: {len(a['adverbios_mente'])} · "
        f"muletas: {a['total_muletas']}",
        "",
        "Sugestões de revisão:",
    ]
    linhas += [f"  ✎ {s}" for s in a["sugestoes"]]
    if a["muletas"]:
        linhas.append("")
        linhas.append("Muletas encontradas:")
        for m in a["muletas"]:
            linhas.append(f"  “{m['muleta']}” ×{m['ocorrencias']} → {m['sugestao']}")
    if a["frases_longas"]:
        linhas.append("")
        linhas.append("Frases para quebrar:")
        for f in a["frases_longas"]:
            linhas.append(f"  [{f['indice']:02d}] {f['palavras']} palavras — {f['texto']}")
    linhas.append("")
    linhas.append("Heurística local de estilo — não é corretor gramatical.")
    return "\n".join(linhas) + "\n"


def relatorio_demo(d):
    return (
        "ARA 126 · Escrita Clara — demonstração (offline, texto fictício)\n"
        "Frase curta, verbo forte, ideia por vez.\n"
        f"Data de referência fixa: {d['data_referencia']}\n\n"
        "ANTES\n" + relatorio_analise(d["original"]) + "\n"
        "DEPOIS\n" + relatorio_analise(d["revisado"]) + "\n"
        f"Ganho da revisão: legibilidade +{_fmt(d['ganho_legibilidade'])} pontos, "
        f"clareza +{d['ganho_clareza']} pontos.\n"
    )


def grafico_svg():
    d = demo()
    o, r = d["original"], d["revisado"]
    barras = [
        ("legibilidade antes", o["legibilidade"], "#0369a1"),
        ("legibilidade depois", r["legibilidade"], "#38bdf8"),
        ("clareza antes", o["indice_clareza"], "#075985"),
        ("clareza depois", r["indice_clareza"], "#7dd3fc"),
    ]
    largura, topo, altura_barra = 760, 104, 42
    altura = topo + len(barras) * altura_barra + 84
    x0, largura_max = 210, 400
    partes = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{largura}" '
        f'height="{altura}" viewBox="0 0 {largura} {altura}" role="img">',
        f'<rect width="{largura}" height="{altura}" fill="#030712"/>',
        '<text x="32" y="42" font-family="Georgia, serif" font-size="25" '
        'fill="#e0f2fe">ARA 126 · antes e depois da revisão</text>',
        f'<text x="32" y="68" font-family="monospace" font-size="13" '
        f'fill="#7dd3fc">{d["titulo"]}</text>',
        f'<text x="32" y="88" font-family="monospace" font-size="13" '
        f'fill="#7dd3fc">legibilidade +{d["ganho_legibilidade"]} · '
        f'clareza +{d["ganho_clareza"]} · frases longas '
        f'{len(o["frases_longas"])} → {len(r["frases_longas"])} · '
        f'muletas {o["total_muletas"]} → {r["total_muletas"]}</text>',
    ]
    for i, (rotulo, valor, cor) in enumerate(barras):
        y = topo + i * altura_barra
        w = max(3, round(valor / 100 * largura_max))
        partes += [
            f'<text x="{x0 - 12}" y="{y + 19}" text-anchor="end" '
            f'font-family="monospace" font-size="14" fill="#e0f2fe">{rotulo}</text>',
            f'<rect x="{x0}" y="{y}" width="{w}" height="24" rx="6" fill="{cor}"/>',
            f'<text x="{x0 + w + 12}" y="{y + 19}" font-family="monospace" '
            f'font-size="14" fill="#e0f2fe">{_fmt(valor)}</text>',
        ]
    y_rodape = topo + len(barras) * altura_barra + 36
    partes += [
        f'<text x="32" y="{y_rodape}" font-family="monospace" font-size="13" '
        f'fill="#7dd3fc">original: {o["palavras"]} palavras, '
        f'{_fmt(o["palavras_por_frase"])} palavras/frase · revisado: '
        f'{r["palavras"]} palavras, {_fmt(r["palavras_por_frase"])} palavras/frase</text>',
        f'<text x="32" y="{y_rodape + 24}" font-family="monospace" '
        f'font-size="13" fill="#7dd3fc">heurística local determinística · '
        f'offline · 127.0.0.1:1260</text>',
        "</svg>",
    ]
    return "\n".join(partes) + "\n"
