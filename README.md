# ARA 126 · Escrita Clara

![Demonstração do ARA 126: a revisão acontecendo e a legibilidade subindo de 6 para 53](assets/demo.gif)

<img src="assets/logo.svg" width="96" alt="Logo do ARA 126: lápis azul-céu riscando linhas curtas e claras">

> **Frase curta, verbo forte, ideia por vez.**

Escrever textos diretos, organizados e revisados — sem sair da
máquina. O 126 mede a **legibilidade** do seu texto (Flesch adaptado
ao português), encontra **frases longas**, **voz passiva**,
**advérbios em -mente** e **muletas burocráticas** (com a
substituição direta sugerida: “a fim de” → “para”), e resume tudo
num **índice de clareza** transparente, com sugestões concretas de
revisão.

É uma heurística local e determinística em Python (só biblioteca
padrão, zero dependências). **Não é corretor gramatical** nem juiz de
estilo: é um espelho rápido para você revisar antes de enviar. O
texto digitado nunca sai do seu computador.

## O que ele faz

- **Legibilidade 0–100** (Flesch adaptado: 248,835 − 1,015 ×
  palavras/frase − 84,6 × sílabas/palavra), com faixa de leitura —
  de “muito fácil” a “muito difícil (reescreva)”.
- **Frases longas** (>25 palavras) listadas uma a uma, prontas para
  quebrar em duas: uma ideia por frase.
- **Voz passiva** detectada (“foi decidido”, “será estendido”):
  diga quem faz a ação.
- **Muletas com troca sugerida**: “é importante ressaltar que”
  (corte), “no que diz respeito a” → “sobre”, “tendo em vista” →
  “como”, “basicamente” (corte) e mais uma dúzia.
- **Advérbios em -mente**, palavras complexas (4+ sílabas),
  parágrafos longos (>120 palavras) e palavras repetidas.
- **Índice de clareza 0–100 com fórmula aberta**: legibilidade pesa
  50, frases curtas 20, voz ativa 15, ausência de muletas 15.
- **Editor ao vivo na página web**: cole o texto e veja
  legibilidade, frases longas e sugestões mudarem enquanto edita;
  alterne entre o comunicado original e o revisado da demonstração.

## A demonstração (offline, valores reais)

A demo pega um comunicado fictício travado
([`exemplo/texto.json`](exemplo/texto.json)), analisa, e compara
com a versão revisada do mesmo comunicado:

```console
$ ./bin/ara126 demo
ARA 126 · Escrita Clara — demonstração (offline, texto fictício)
Frase curta, verbo forte, ideia por vez.
Data de referência fixa: 2026-12-16

ANTES
“Comunicado da biblioteca (texto fictício de demonstração) (original)”
106 palavras · 3 frases · 1 parágrafo(s) · leitura de 0,5 min
Legibilidade 5,5/100 — muito difícil (reescreva)
Índice de clareza 9/100 · 35,3 palavras/frase · 30,2% de palavras complexas (4+ sílabas)
Frases longas (>25 palavras): 2 · passivas: 6 · advérbios -mente: 4 · muletas: 7

Sugestões de revisão:
  ✎ 2 frase(s) com mais de 25 palavras: quebre em duas, uma ideia por frase.
  ✎ 6 construção(ões) passiva(s) (ex.: “foi decidido”): diga quem faz a ação.
  ✎ Troque “a fim de” por “para” (7 muleta(s) no total).
  ✎ 4 advérbios em -mente: corte os que não mudam o sentido e prefira verbos fortes.

Muletas encontradas:
  “a fim de” ×1 → para
  “basicamente” ×1 → (corte)
  “em relação a” ×1 → sobre
  “no que diz respeito a” ×1 → sobre
  “tendo em vista” ×1 → como
  “vale ressaltar que” ×1 → (corte: vá direto ao ponto)
  “é importante ressaltar que” ×1 → (corte: vá direto ao ponto)

Frases para quebrar:
  [01] 57 palavras — É importante ressaltar que, no que diz respeito ao novo horário de funcionamento da biblioteca municipal, foi decidido pela administração, após a realização de uma análise detalhada das demandas apresentadas pela comunidade, que o atendimento será estendido até às 22h, a fim de que os estudantes possam utilizar o espaço de forma mais adequada às suas necessidades.
  [02] 27 palavras — Vale ressaltar que os empréstimos foram ampliados de forma significativa e que, basicamente, todos os serviços que eram oferecidos anteriormente continuarão sendo disponibilizados normalmente para a população.

Heurística local de estilo — não é corretor gramatical.

DEPOIS
“Comunicado da biblioteca (texto fictício de demonstração) (revisado)”
50 palavras · 5 frases · 1 parágrafo(s) · leitura de 0,2 min
Legibilidade 52,6/100 — médio (exige atenção)
Índice de clareza 76/100 · 10,0 palavras/frase · 16,0% de palavras complexas (4+ sílabas)
Frases longas (>25 palavras): 0 · passivas: 0 · advérbios -mente: 0 · muletas: 0

Sugestões de revisão:
  ✎ Texto enxuto: leia em voz alta uma vez e publique.

Heurística local de estilo — não é corretor gramatical.

Ganho da revisão: legibilidade +47,1 pontos, clareza +67 pontos.
```

O mesmo recado, metade das palavras: legibilidade de **5,5 para
52,6** e clareza de **9 para 76** — só cortando muletas, quebrando
frases e dizendo quem faz o quê.

![O editor de vidro preto do ARA 126 com neon azul-céu, frase longa sublinhada e legibilidade 6](assets/print.png)

![Gráfico antes/depois da revisão, gerado pelo próprio código](assets/grafico.svg)

O gráfico é gerado pelo próprio agente (`./bin/ara126 grafico`),
de forma determinística, byte a byte.

## Como rodar

Requer Python 3.10+ (só biblioteca padrão; nada para instalar).

```console
./bin/ara126 demo                       # antes/depois offline
./bin/ara126 demo --json                # a mesma demo em JSON
./bin/ara126 analisar exemplo/texto.json
                                        # analisa {"titulo": "...", "texto": "..."}
./bin/ara126 analisar meu.json --json
./bin/ara126 grafico                    # imprime o SVG do gráfico
./bin/ara126 serve                      # editor em http://127.0.0.1:1260/
./bin/ara126 --version                  # ara126 1.0.0
./bin/ara126 help                       # ajuda completa
```

Na página (preta, vidro fosco, neon azul-céu), o herói é o editor:
edite e os números grandes de legibilidade e clareza respondem ao
vivo, com as frases longas sublinhadas logo abaixo.

## API JSON (só 127.0.0.1:1260)

| Rota | O que devolve |
|---|---|
| `GET /api/health` | `{"ok":true,"agente":"ara126","porta":1260,...}` |
| `GET /api/demo` | original, revisado e ganhos da demonstração |
| `POST /api/analisar` | `{"titulo":"...","texto":"..."}` → análise completa |

## Testes

```console
make check   # 18 testes + gráfico byte a byte + demo + exemplo
```

Os testes cobrem sílabas/frases, legibilidade de texto claro e
travado, passivas, muletas, índice de clareza, demo/gráfico
determinísticos, CLI e o servidor (health/demo/POST/página, erros
400/404/405).

## Privacidade

Local e privado por construção: servidor só em `127.0.0.1:1260`, sem
rede externa, sem CDN, sem telemetria, sem conta. O texto analisado
fica na memória do processo e some quando ele fecha.

## Licença

MIT — Copyright (c) 2026 allyxzs. Veja [LICENSE](LICENSE).
