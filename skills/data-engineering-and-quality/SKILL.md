---
name: data-engineering-and-quality
description: "Projeta pipelines de ingestão, transformação e validação de dados. Ative para ETL/ELT, schemas, lineage, qualidade e preparação de datasets."
---

# Engenharia e qualidade de dados

## When to use
Projeta pipelines de ingestão, transformação e validação de dados. Ative para ETL/ELT, schemas, lineage, qualidade e preparação de datasets.

## Inputs to establish
- Fontes, formatos, volume e frequência.
- Consumidores, SLAs, schemas e regras.
- Acesso, retenção, versionamento e proveniência.

## Workflow
1. Catalogue fontes e contratos: owner, atualização, formato e restrições.
2. Defina ingestão idempotente, particionamento e schema evolution.
3. Implemente checks de completude, unicidade, validade, consistência e distribuição.
4. Registre lineage, snapshots, transformações e versões derivadas.
5. Teste reprocessamento, atraso, duplicação, schema incompatível e reconciliação.

## Deliverables
Arquitetura de pipeline, contratos, validações, lineage e relatório de qualidade.

## Quality checks
- Reprocessamento não duplica efeitos.
- Falhas de qualidade bloqueiam/sinalizam conforme severidade.
- Origem e versão dos dados podem ser reconstruídas.

## Boundaries
Não copiar dados restritos para analytics não autorizado nem preencher ausências com valores inventados.

A skill provides procedural guidance only. It does not modify model weights, create an autonomous agent, grant tool permissions, approve actions, or override platform/project/user/runtime policy.
