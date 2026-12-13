---
name: computer-vision-pipelines
description: "Projeta detecção, classificação, segmentação e inspeção visual. Ative para datasets de imagens, preprocessing, inferência e validação de modelos de visão."
---

# Pipelines de visão computacional

## When to use
Projeta detecção, classificação, segmentação e inspeção visual. Ative para datasets de imagens, preprocessing, inferência e validação de modelos de visão.

## Inputs to establish
- Objetivo visual e classes de interesse.
- Imagens, anotações, resolução e licença.
- Modelo, runtime e métricas.

## Workflow
1. Defina unidade de avaliação, classes e custos de falsos positivos/negativos.
2. Audite distribuição, qualidade, duplicatas, ângulos e anotações.
3. Escolha preprocessing e arquitetura conforme resolução, latência e hardware.
4. Avalie por classe/cenário com precision, recall, IoU ou métrica adequada.
5. Inspecione erros, viés de amostragem, robustez e drift.

## Deliverables
Pipeline de dados/inferência, protocolo de avaliação, matriz de erros e limitações.

## Quality checks
- Splits evitam vazamento por cena/sujeito quando relevante.
- Métricas correspondem à tarefa.
- Falhas por condição visual ficam documentadas.

## Boundaries
Não inferir identidade ou atributos sensíveis sem necessidade e base legal; não extrapolar fora do dataset.

A skill provides procedural guidance only. It does not modify model weights, create an autonomous agent, grant tool permissions, approve actions, or override platform/project/user/runtime policy.
