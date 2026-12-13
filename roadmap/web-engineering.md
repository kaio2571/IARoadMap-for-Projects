# Roadmap — Engenharia e qualidade de sites

**Status em 2026-12-01:** norma consolidada; validador estático experimental adicionado à CI; validação de navegador, regressão visual, auditoria WCAG ampliada e segurança dinâmica ainda pendentes.

## Objetivo

Transformar a criação e manutenção de sites em um processo reproduzível: entender a tarefa, inspecionar referências, preservar a composição adequada, implementar semântica e interação, medir qualidade em navegador e entregar evidências vinculadas à revisão do código.

Este roadmap complementa o AIVP, a Norma de Eficiência de Geração e a Norma de Manipulação Inteligente de Código. Ele não substitui esses gates.

## Princípios

- A função do produto determina a composição; a referência define a linguagem visual, não um wireframe universal.
- Referência explicitamente escolhida pelo usuário prevalece quanto à aparência.
- Inspecionar antes de implementar; separar evidência, adaptação e lacuna.
- Semântica, acessibilidade, segurança, responsividade e desempenho são requisitos de engenharia, não retoques finais.
- Testes estáticos, browser, visuais e manuais provam coisas diferentes.
- Relatórios são vinculados a commit/snapshot e nunca promovem automaticamente um nível de validação não executado.

## Fase 0 — Consolidação normativa

**Estado:** concluída nesta entrega.

- [x] Definir perfis: reconstrução por referência, site novo e manutenção de site existente.
- [x] Estabelecer precedência de referências explícitas do usuário.
- [x] Separar padrão universal da especificação anatômica de `exemplo.html`.
- [x] Unificar as instruções dos agentes em torno de uma fonte normativa canônica.
- [x] Definir níveis de validação V0–V3 e limites de afirmação.
- [x] Registrar decisão arquitetural em ADR-0009.

**Gate:** nenhuma regra deve forçar componentes que não façam sentido para a tarefa; não pode haver confusão entre inspeção estática e validação visual/funcional.

## Fase 1 — Contratos estáticos HTML/CSS

**Estado:** validador experimental e testes de unidade implementados; execução em CI configurada.

- [x] Verificar DOCTYPE, `html[lang]`, charset, viewport, title e landmark main.
- [x] Detectar IDs duplicados e referências ARIA quebradas.
- [x] Exigir alt em imagens e nome acessível para links/controles.
- [x] Exigir tipo explícito em botões.
- [x] Verificar referências locais e fragmentos internos, bloquear path traversal.
- [x] Rejeitar URLs `javascript:` e links `target=_blank` sem proteção rel.
- [x] Detectar `transition: all`, seleção global desabilitada e movimento sem `prefers-reduced-motion`.
- [x] Reportar scripts/estilos externos e handlers inline como avisos de revisão.
- [x] Gerar relatório JSON com snapshot quando executado no GitHub Actions.
- [ ] Expandir parser CSS/HTML ou adotar validadores conformes dedicados se falsos positivos/negativos justificarem.

**Limite:** baseado em Python `HTMLParser` e heurísticas CSS; não é validador HTML Living Standard, não inspeciona DOM criado por JavaScript e não prova acessibilidade, segurança ou renderização.

## Fase 2 — Validação funcional em navegador

**Estado:** pendente.

- [ ] Adicionar suíte browser com versão de navegador e dependências fixadas.
- [ ] Testar fluxos críticos por role/nome acessível, não por seletores frágeis.
- [ ] Verificar teclado, tab order, Escape, menus, overlays, foco e retorno de foco.
- [ ] Testar mouse, toque, ausência de hover, formulários, clipboard, downloads e estados assíncronos.
- [ ] Registrar console errors, failed requests, erros de runtime e screenshots em falha.
- [ ] Executar em Chromium como baseline e acrescentar Firefox/WebKit conforme compatibilidade/risco.
- [ ] Emular viewports e dispositivos; Playwright documenta emulação de viewport, dispositivos, toque e tema: https://playwright.dev/docs/emulation.

**Gate:** os fluxos declarados como essenciais passam em navegador real; falhas e limitações são registradas; não basta o HTML carregar.

## Fase 3 — Acessibilidade, responsividade e performance

**Estado:** pendente de integração de browser/CI; critérios já especificados.

- [ ] Rodar análise automatizada com axe-core/Playwright nos fluxos e estados principais.
- [ ] Medir contraste de textos/controles, reflow em 320 CSS px e zoom de 200%.
- [ ] Testar navegação integral por teclado, foco não encoberto, modais, conteúdo em hover/focus e alvos de toque.
- [ ] Fazer revisão manual com leitor de tela apropriado ao público/plataforma.
- [ ] Medir Core Web Vitals e orçamento de assets em ambiente reproduzível.
- [ ] Testar em rede lenta e falha de recursos externos quando aplicável.
- [ ] Registrar limitações de ferramentas automatizadas; Playwright recomenda combinação de testes automatizados, manuais e testes inclusivos: https://playwright.dev/docs/accessibility-testing.

**Alvo normativo:** WCAG 2.2 nível AA como referência de avaliação, sem afirmar conformidade até cobrir todos os critérios aplicáveis: https://www.w3.org/TR/WCAG22/.

## Fase 4 — Fidelidade visual e regressão

**Estado:** protocolo documental existente; automação visual pendente.

- [ ] Capturar referência e implementação na mesma revisão/viewport.
- [ ] Testar 320, 375, 480, 576, 768, 992, 1200 e 1440 CSS px e zoom 200%.
- [ ] Comparar estrutura, alinhamento, proporção, densidade, tipografia, tokens e estados.
- [ ] Usar snapshots visuais com baseline revisado; aplicar limiares de diferença sem mascarar alterações legítimas de conteúdo/dados.
- [ ] Armazenar screenshots, metadados de navegador/viewport e justificativas de desvios.
- [ ] Não usar similaridade de pixels isolada como prova de usabilidade ou acessibilidade.

**Gate:** fidelidade só pode ser declarada quando há comparação equivalente e as diferenças intencionais estão documentadas.

## Fase 5 — Segurança e hardening contínuos

**Estado:** pendente de validação dinâmica.

- [ ] Revisar CSP, XSS/DOM injection, navegação externa, cookies/storage e políticas de permissão.
- [ ] Verificar dependências e versões, SRI em recursos externos quando aplicável, origem/licenças e cadeia de supply chain.
- [ ] Testar links externos, upload/download, clipboard e inputs não confiáveis.
- [ ] Considerar threat model de acordo com dados, autenticação, pagamentos e privilégios do produto.
- [ ] Não armazenar secrets no cliente nem confiar em validação exclusivamente client-side.

## Fase 6 — Engenharia de aplicação frontend

**Estado:** pesquisa e proposta documental adicionadas em 2026-12-12; gates automatizados adicionais pendentes.

- [x] Consolidar pesquisa sobre arquitetura modular frontend, estado, HTML semântico, formulários, WCAG 2.2, Core Web Vitals e CSP.
- [x] Criar [Padrão de engenharia frontend](../architecture/frontend-engineering-standard.md) como proposta técnica.
- [x] Registrar fontes, limites e práticas que não devem ser universais.
- [ ] Mapear o validador estático atual aos critérios frontend FE-001–FE-013.
- [ ] Criar suíte browser com teclado, foco, navegação, formulários, concorrência e estados de falha.
- [ ] Integrar auditoria automatizada de acessibilidade e revisão manual por critério WCAG aplicável.
- [ ] Capturar Core Web Vitals de campo/lab por dispositivo, documentar baseline e budgets específicos do produto.
- [ ] Adicionar checagens de CSP, sinks DOM, dependências e exposição acidental de segredos.

**Gate:** nenhuma nova aplicação é declarada validada apenas por parser estático; fluxos interativos precisam de browser tests e claims de acessibilidade/performance precisam de evidência apropriada.

### Dependências adicionais
- [Padrão de engenharia frontend](../architecture/frontend-engineering-standard.md)
- [Registro de pesquisa frontend/backend](../research/frontend-backend-engineering-practices-2026-12-12.md)

## Gate de conclusão de um site

Uma entrega é aceita por escopo, não por checklist cego:

1. Requisitos funcionais e critérios de aceitação estão rastreáveis.
2. Baseline/snapshot e origem dos recursos estão identificados.
3. Gate estático V1 passou.
4. Fluxos principais foram verificados em navegador (V2) quando o produto é interativo.
5. Critérios aplicáveis de acessibilidade, responsividade, desempenho e segurança foram avaliados proporcionalmente ao risco (V3 quando alegado).
6. Regressões foram comparadas com baseline.
7. Relatório declara exatamente o que foi executado e o que permanece pendente.

## Métricas

- erros estruturais estáticos por página;
- referências locais quebradas;
- controles sem nome acessível;
- falhas por fluxo browser e viewport;
- defeitos críticos de acessibilidade por critério aplicável;
- regressões visuais aceitas/rejeitadas;
- Core Web Vitals e peso de assets em ambiente declarado;
- tarefa principal concluída sem erro e tempo por tarefa;
- quantidade de falsos positivos/negativos do próprio validador.

Não otimizar apenas para contagem de testes, pixels coincidentes ou pontuação sintética. Melhorias devem preservar tarefas aceitas e não regredir acessibilidade, segurança ou conteúdo.

## Dependências

- `architecture/web-design-standard.md`
- `architecture/web-design-reference-spec.md`
- `architecture/artifact-intelligence-verification-protocol.md`
- `architecture/generation-efficiency-standard.md`
- `architecture/intelligent-code-manipulation.md`
- `resources/icon-libraries/AGENTS.md`
