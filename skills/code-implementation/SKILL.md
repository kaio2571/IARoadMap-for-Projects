---
name: code-implementation
description: "Implementa mudanças de software pequenas, coerentes e verificáveis. Ative para criar funcionalidades, corrigir comportamento ou integrar componentes em repositório existente."
---

# Implementação de código

## When to use
Implementa mudanças de software pequenas, coerentes e verificáveis. Ative para criar funcionalidades, corrigir comportamento ou integrar componentes em repositório existente.

## Inputs to establish
- Requisito e critérios de aceitação.
- Branch, snapshot, estado do workspace e instruções locais.
- Interfaces, dependências e testes relevantes.

## Workflow
1. Inspecione HEAD, alterações locais, instruções e arquivos relacionados antes de editar.
2. Mapeie chamadores, interfaces, dependências e testes afetados.
3. Prepare patch semântico mínimo condicionado ao conteúdo-base.
4. Execute sintaxe, tipos, lint e testes focados adequados à mudança.
5. Reinspecione diff e arquivos salvos; registre comandos, evidências e snapshot final.

## Deliverables
Patch rastreável, testes pertinentes, resumo do diff e riscos remanescentes.

## Quality checks
- Alterações permanecem no escopo e preservam invariantes.
- Fluxos de sucesso, erro e regressão relevantes são cobertos.
- Relato corresponde ao nível real de validação.

## Boundaries
A skill não autoriza escrita, shell, publicação ou merge; nunca aplique patch sobre snapshot divergente ou descarte mudanças humanas.

A skill provides procedural guidance only. It does not modify model weights, create an autonomous agent, grant tool permissions, approve actions, or override platform/project/user/runtime policy.
