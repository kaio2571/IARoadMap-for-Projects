# ADR-0009 — Gates de engenharia e validação de sites

**Status:** aceita como direção arquitetural  
**Data:** 2026-12-01

## Contexto

O repositório já possuía uma norma visual-base e uma especificação detalhada de referência. As duas eram úteis, mas o escopo podia ser interpretado como se todo produto devesse reproduzir a anatomia da página LobeHub, mesmo quando o objetivo fosse criar outra classe de interface. As instruções dos agentes também repetiam partes das regras, enquanto a CI validava apenas casos específicos do Arcade e do catálogo de ícones.

O AIVP exige separar localização, inspeção, execução, teste e validação; portanto, não é correto equiparar a existência de HTML ou a aprovação de verificações estáticas à validação completa do site.

## Decisão

1. `architecture/web-design-standard.md` é a fonte normativa canônica para todos os sites do ecossistema.
2. `architecture/web-design-reference-spec.md` é a especificação de anatomia da referência e aplica-se integralmente a tarefas de reconstrução/adaptação baseada em referência, não a todo site original.
3. Uma referência visual explicitamente fornecida/selecionada pelo usuário prevalece sobre o HTML-base do repositório quanto à composição.
4. `AGENTS.md` aponta para as normas canônicas e não deve duplicar checklists extensos.
5. Um verificador estático Python, deliberadamente limitado, verifica contratos de HTML/CSS sem declarar conformidade completa.
6. A CI executa o verificador em páginas first-party selecionadas e publica relatório JSON. Testes de navegador, acessibilidade ampliada, performance e regressão visual são fases separadas.
7. Entregas declaram níveis V0–V3 e nunca inferem validação visual ou funcional a partir de evidência estática.

## Consequências

**Positivas**
- reduz ambiguidade sobre quando reproduzir a página de referência;
- separa requisitos universais de decisões visuais específicas;
- transforma uma parte dos contratos estáticos em verificações automatizadas;
- deixa explícitas as lacunas que ainda exigem navegador e avaliação humana.

**Custos e limites**
- o validador usa `HTMLParser` e heurísticas CSS; pode ter falsos positivos/negativos;
- não analisa DOM dinâmico, JavaScript, layout, contraste real, leitores de tela ou comportamento completo;
- a CI atual não certifica WCAG 2.2 AA nem fidelidade pixel-a-pixel;
- automação browser/visual exige dependências, ambiente e baselines versionados.

## Alternativas consideradas

- **Usar a página de referência como wireframe obrigatório:** rejeitada, pois força componentes sem correspondência funcional e conflita com a adaptação por domínio/tarefa.
- **Manter somente checklists em Markdown:** rejeitada como solução única porque contratos estruturais repetíveis podem ser verificados automaticamente.
- **Declarar validação completa após parser estático:** rejeitada por contrariar o AIVP e por não cobrir o navegador real.

## Revisão

Revisar esta decisão quando a suíte browser e a regressão visual forem implementadas, ou quando dados de falsos positivos/negativos indicarem necessidade de trocar/expandir o parser.
