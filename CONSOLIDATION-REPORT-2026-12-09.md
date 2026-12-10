# Relatório de consolidação da main — 2026-12-09

## Baseline

- Repositório: `kaio2571/IARoadMap-for-Projects`
- Branch base: `main`
- Commit-base: `963e40b5ec53897425aa2fbb0cea60c9ef0b1afe`
- Método: integração por branch de consolidação, preservando a main e reconciliando alterações em arquivos compartilhados.

## Frentes incorporadas

| Origem | Conteúdo incorporado | Estado após consolidação |
|---|---|---|
| PR #1 — Native Messaging | Host read-only, extensão Firefox, instalador e testes | Spike experimental; handshake físico e revisão de segurança ainda pendentes |
| PR #2 — Strict gates e contexto | Policy Engine, SQLite Context Memory, adaptador Ollama, benchmark, evidência de progresso e threat model/protocolo atualizados | Protótipos; trust store real, segredo isolado, runtime e execução de embeddings reais pendentes |
| PR #3 — Knowledge Repository | Arquitetura, ADR, schemas, catálogo, registry, cinco templates, validador e testes | Validação do catálogo; cinco templates permanecem `draft`; extensão/Prompt Engine não implementados |
| PR #7 — Arcade visual | Material-motion spec, fontes locais, Playwright e workflow | Integrado sem substituir a página atual de quatro jogos |

## Decisões de reconciliação

1. A página Arcade alternativa da PR #7 não substituiu `games/index.html`: ela não preservava Snake e 2048 que já existiam na main.
2. O conteúdo de README/AGENTS/workflows foi reconciliado com a versão mais recente da main, em vez de copiar documentos antigos integralmente.
3. As novas regras e protótipos foram mantidos com status experimental e limitações explícitas.
4. Branches históricas associadas a PRs já merged não foram reintroduzidas; seus conteúdos já fazem parte do histórico de main.
5. Nenhuma licença principal foi presumida ou criada. Logos e ativos de terceiros continuam sujeitos aos seus titulares.

## Gates de validação

- CI completa na branch de consolidação: **a executar após abertura da PR**.
- Knowledge Repository schema/tests: integrados ao workflow.
- Suíte de protótipos: novos testes Native Messaging, Policy Engine, Context Memory e Ollama adapter serão executados pelo unittest.
- Benchmark de recuperação: smoke test integrado ao workflow; não utiliza modelo real por padrão.
- Playwright: workflow dedicado, com relatório/screenshot; aviso de referência em fallback deve permanecer visível.
- Firefox físico, Chromium extension packaging, Ollama com modelo real, verificação criptográfica de assinatura Git e sandbox de produção: **NOT_RUN / pendentes**.

## Critério de conclusão

A consolidação documental e de código só será considerada integrada após CI verde na PR e merge confirmado. Mesmo após merge, os componentes acima continuarão classificados como protótipos até os gates físicos, de segurança e de integração real serem aprovados.
