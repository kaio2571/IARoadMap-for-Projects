# Arcade — evidências de consolidação visual

**Status:** integração parcial da PR #7, preservando a implementação de jogos já existente em `main`.
**Commit de origem visual:** `78f690dbf50d6c7ceb8da98d0b94299cb6ce89c8`.

## Conteúdo incorporado

- Especificação de materialidade visual, superfícies de vidro, textura, luz, movimento, acessibilidade e redução de movimento.
- Fontes Geist e Geist Mono empacotadas localmente, acompanhadas da licença SIL Open Font License 1.1.
- Comparação visual automatizada em Chromium/Playwright para desktop e mobile, com screenshots e relatório JSON.
- CI específica para a comparação, separada da suíte de protótipos.

## Decisão de integração para evitar regressão

A versão alternativa de `games/index.html` na PR #7 substituía a página existente e reduzia o catálogo funcional. A `main` já continha quatro jogos: Snake, 2048, Memória e Jogo da Velha. A substituição foi deliberadamente rejeitada para preservar essas funcionalidades.

Em vez disso, os recursos visuais foram integrados à página existente. O script Playwright foi adaptado aos seletores reais da página (`#themeToggle` e `.to-top`) e o controle de retorno ao topo fica oculto em viewport mobile para não cobrir os controles.

## Limitações

- A referência HTML original pode renderizar fallback de erro no Chromium. Nessa condição, a comparação geométrica completa é inconclusiva.
- O teste verifica carregamento das fontes, respostas HTTP, estados visuais básicos e screenshots; não é auditoria WCAG, teste de leitor de tela ou benchmark GPU.
- A aprovação da CI não significa pixel-perfect nem valida comportamento de todos os jogos.
