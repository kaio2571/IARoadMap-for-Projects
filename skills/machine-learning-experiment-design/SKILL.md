---
name: machine-learning-experiment-design
description: "Planeja experimentos de ML com baselines, dados, métricas e ablações. Ative para comparar arquiteturas, features, datasets e hipóteses de treinamento."
---

# Projeto de experimentos de machine learning

## When to use
Planeja experimentos de ML com baselines, dados, métricas e ablações. Ative para comparar arquiteturas, features, datasets e hipóteses de treinamento.

## Inputs to establish
- Hipótese, tarefa, população e métrica-alvo.
- Dataset, origem, splits, rótulos e licença.
- Baselines, hardware e orçamento.

## Workflow
1. Especifique hipótese, variável independente e resultado que a refutaria.
2. Audite origem, representatividade, vazamento, duplicatas e qualidade dos rótulos.
3. Separe development, validation e test antes de tuning.
4. Defina baseline, ablações, repetições, seeds e ambiente.
5. Analise incerteza, erro por subgrupo, custo e limitações de validade.

## Deliverables
Plano experimental, dataset card, protocolo e relatório comparativo.

## Quality checks
- Test split não é usado para tuning.
- Comparações mantêm dados e orçamento equivalentes.
- Resultados negativos e variabilidade são reportados.

## Boundaries
Não alegar generalização com amostras pequenas ou rótulos enviesados; respeitar direitos e consentimento dos dados.

A skill provides procedural guidance only. It does not modify model weights, create an autonomous agent, grant tool permissions, approve actions, or override platform/project/user/runtime policy.
