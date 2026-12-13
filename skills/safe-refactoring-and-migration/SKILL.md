---
name: safe-refactoring-and-migration
description: "Reorganiza código, APIs ou estruturas de dados preservando comportamento e compatibilidade. Ative para refatorações, renomeações, migrations e substituições graduais."
---

# Refatoração e migração segura

## When to use
Reorganiza código, APIs ou estruturas de dados preservando comportamento e compatibilidade. Ative para refatorações, renomeações, migrations e substituições graduais.

## Inputs to establish
- Baseline funcional e contratos atuais.
- Consumidores, dados, versões e limites de indisponibilidade.
- Critérios de compatibilidade, backup e rollback.

## Workflow
1. Registre snapshot, contratos, dados e comportamento aceito antes da mudança.
2. Classifique compatibilidade e identifique todos os consumidores.
3. Prefira expand–migrate–contract quando houver dados ou clientes concorrentes.
4. Prepare etapas idempotentes, checkpoints, validação e rollback testável.
5. Compare dados e comportamento antes/depois; remova compatibilidade antiga após gate explícito.

## Deliverables
Plano por etapas, migrations, verificações de integridade e rollback.

## Quality checks
- Nenhuma migração destrutiva sem autorização e backup verificado.
- Clientes antigos e novos têm comportamento definido na transição.
- Rollback cobre estados intermediários.

## Boundaries
Não executar DDL destrutivo, migration em produção ou exclusão de dados sem autorização e controles adequados.

A skill provides procedural guidance only. It does not modify model weights, create an autonomous agent, grant tool permissions, approve actions, or override platform/project/user/runtime policy.
