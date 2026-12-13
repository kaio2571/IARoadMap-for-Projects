---
name: test-strategy-engineering
description: "Define testes proporcionais ao risco e ao contrato do sistema. Ative ao criar funcionalidade, investigar regressão ou avaliar uma entrega."
---

# Estratégia de testes e qualidade

## When to use
Define testes proporcionais ao risco e ao contrato do sistema. Ative ao criar funcionalidade, investigar regressão ou avaliar uma entrega.

## Inputs to establish
- Requisitos e critérios de aceitação.
- Arquitetura, interfaces, riscos e ambientes.
- Testes existentes, fixtures e limitações de CI.

## Workflow
1. Classifique riscos e propriedades que precisam de prova.
2. Escolha níveis adequados: unitário, contrato, integração, E2E, segurança, carga ou manual.
3. Cubra sucesso, entradas inválidas, limites, concorrência, cancelamento e recuperação.
4. Garanta determinismo, isolamento, limpeza e falhas diagnósticas.
5. Associe resultados ao commit, ambiente, comando, escopo e limitações.

## Deliverables
Plano de testes priorizado, casos concretos e relatório PASS/FAIL/NOT_RUN.

## Quality checks
- Testes exercitam comportamento relevante.
- Teste só é declarado executado com log/recibo real.
- Cobertura e limitações ficam explícitas.

## Boundaries
Não reduzir critérios, remover asserts ou converter falha em skip para obter aprovação artificial.

A skill provides procedural guidance only. It does not modify model weights, create an autonomous agent, grant tool permissions, approve actions, or override platform/project/user/runtime policy.
