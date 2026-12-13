---
name: model-training-and-finetuning
description: "Planeja e avalia treino do zero, fine-tuning e adaptação de modelos. Ative para LoRA/QLoRA, SFT, continued pretraining, datasets e checkpoints."
---

# Treinamento e fine-tuning de modelos

## When to use
Planeja e avalia treino do zero, fine-tuning e adaptação de modelos. Ative para LoRA/QLoRA, SFT, continued pretraining, datasets e checkpoints.

## Inputs to establish
- Objetivo de aprendizagem e baseline.
- Dataset, licença, qualidade de rótulos e splits.
- Arquitetura, parâmetros, hardware, memória e orçamento.

## Workflow
1. Avalie se prompt ou RAG resolve antes de treinar/alterar pesos.
2. Prepare dataset versionado com deduplicação, filtros e splits.
3. Estime memória, throughput, tempo, checkpoints e compatibilidade do backend.
4. Defina baseline, loss, avaliação independente, early stopping e checkpoints recuperáveis.
5. Avalie dados não vistos, regressões, overfitting, segurança e custo total.

## Deliverables
Dataset card, configuração reproduzível, checkpoints, logs e relatório comparativo.

## Quality checks
- Avaliação fica isolada do treino.
- Checkpoint é rastreável à configuração e aos dados.
- Ganho supera baseline sem regressão inaceitável.

## Boundaries
Não baixar, treinar ou substituir pesos sem orçamento/autorização; loss menor não prova utilidade.

A skill provides procedural guidance only. It does not modify model weights, create an autonomous agent, grant tool permissions, approve actions, or override platform/project/user/runtime policy.
