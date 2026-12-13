---
name: model-evaluation-and-benchmarking
description: "Compara modelos por qualidade, latência, custo e recursos. Ative para selecionar LLMs, modelos multimodais ou runtimes em condições equivalentes."
---

# Avaliação e benchmarking de modelos

## When to use
Compara modelos por qualidade, latência, custo e recursos. Ative para selecionar LLMs, modelos multimodais ou runtimes em condições equivalentes.

## Inputs to establish
- Tarefas e conjunto de avaliação representativo.
- Versões, quantização, parâmetros e hardware.
- Métricas de qualidade, latência, throughput, memória e custo observável.

## Workflow
1. Defina critérios eliminatórios e métricas antes da execução.
2. Fixe prompts, dados, parâmetros, versões, warmup e concorrência.
3. Execute repetições e registre ambiente, falhas e recursos observáveis.
4. Compare qualidade e performance em condições equivalentes, incluindo cauda e variância.
5. Analise trade-offs, incertezas e validade externa antes de recomendar.

## Deliverables
Protocolo, harness/fixtures, relatórios brutos e decisão com limitações.

## Quality checks
- Resultados não são inferidos de nomes ou marketing.
- Workloads e condições são comparáveis.
- Recursos não medidos permanecem UNKNOWN/NOT_MEASURED.

## Boundaries
Não declarar vencedor com benchmark incompatível, amostra insuficiente ou hardware não comparável.

A skill provides procedural guidance only. It does not modify model weights, create an autonomous agent, grant tool permissions, approve actions, or override platform/project/user/runtime policy.
