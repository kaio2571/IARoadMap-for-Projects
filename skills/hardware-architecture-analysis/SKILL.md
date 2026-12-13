---
name: hardware-architecture-analysis
description: "Avalia CPU, memória, interconexões e capacidade do sistema. Ative para dimensionar computadores, comparar arquiteturas e diagnosticar gargalos físicos."
---

# Análise de arquitetura de hardware

## When to use
Avalia CPU, memória, interconexões e capacidade do sistema. Ative para dimensionar computadores, comparar arquiteturas e diagnosticar gargalos físicos.

## Inputs to establish
- Inventário de CPU, RAM, cache, barramentos, storage e dispositivos.
- Workload, concorrência, latência e limites térmicos/energéticos.
- Telemetria, documentação do fabricante e benchmarks.

## Workflow
1. Identifique arquitetura, geração, recursos habilitados e limitações do sistema.
2. Mapeie o caminho de dados entre CPU, memória, GPU, storage e periféricos.
3. Calcule capacidade teórica e compare com medidas do workload real.
4. Isole gargalos por largura de banda, latência, paralelismo, cache ou energia.
5. Recomende configuração/upgrade por custo-benefício e compatibilidade.

## Deliverables
Mapa de hardware, compatibilidade, cálculos de capacidade e recomendação condicionada.

## Quality checks
- Teoria e medição ficam separadas.
- Compatibilidade cobre firmware, slots, energia e refrigeração.
- Recomendação considera workload concreto.

## Boundaries
Não assumir compatibilidade por nomenclatura comercial; alterações físicas exigem desligamento e procedimentos de segurança.

A skill provides procedural guidance only. It does not modify model weights, create an autonomous agent, grant tool permissions, approve actions, or override platform/project/user/runtime policy.
