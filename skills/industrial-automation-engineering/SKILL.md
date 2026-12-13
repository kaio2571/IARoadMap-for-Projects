---
name: industrial-automation-engineering
description: "Projeta lógica de controle, sensores, PLCs e integração industrial. Ative para sequências de processo, supervisórios, intertravamentos e diagnóstico."
---

# Engenharia de automação industrial

## When to use
Projeta lógica de controle, sensores, PLCs e integração industrial. Ative para sequências de processo, supervisórios, intertravamentos e diagnóstico.

## Inputs to establish
- Processo, esquemas, I/O list e sequência operacional.
- PLC, fieldbus, sensores, atuadores e versões.
- Análise de risco e estados seguros.

## Workflow
1. Descreva estados de processo, permissivos, intertravamentos e parada de emergência.
2. Verifique I/O, ranges, tempos e falhas de comunicação.
3. Projete lógica determinística e separe controle normal de função de segurança.
4. Teste estados transitórios, falha de sensor, atuador travado e restart.
5. Valide em simulação/bancada antes da planta e documente a versão.

## Deliverables
Matriz causa–efeito, lógica/sequência, mapa de I/O, testes e comissionamento.

## Quality checks
- Funções de segurança não dependem só de lógica comum.
- Falha de sensor/atuador conduz a estado definido.
- Teste físico e simulação têm escopos identificados.

## Boundaries
Não alterar PLC em operação sem aprovação e plano de parada; segurança industrial exige profissionais qualificados.

A skill provides procedural guidance only. It does not modify model weights, create an autonomous agent, grant tool permissions, approve actions, or override platform/project/user/runtime policy.
