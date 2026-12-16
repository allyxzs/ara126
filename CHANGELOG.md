# Changelog

## 1.0.0 — 2026-12-16

- Lançamento do ARA 126 Escrita Clara: escrever textos diretos,
  organizados e revisados, de forma local e privada, em Python
  (só stdlib, zero dependências).
- Legibilidade Flesch adaptada ao português, frases longas
  (>25 palavras) listadas, voz passiva, advérbios em -mente,
  muletas burocráticas com substituição sugerida, palavras
  complexas/repetidas, parágrafos longos e índice de clareza
  0–100 com fórmula aberta. Ressalva explícita: heurística de
  estilo, não é corretor gramatical.
- Interface: editor de vidro preto com neon azul-céu como herói;
  legibilidade, frases longas e sugestões ao vivo enquanto edita;
  alternância original/revisado da demonstração. Servidor só em
  `127.0.0.1:1260`, API JSON (`/api/health`, `/api/demo`,
  `POST /api/analisar`).
- CLI com `demo` determinística offline (antes/depois de
  comunicado fictício, data de referência fixa), `analisar`,
  `grafico`, `serve`, `--version` e `--help`. 18 testes.
