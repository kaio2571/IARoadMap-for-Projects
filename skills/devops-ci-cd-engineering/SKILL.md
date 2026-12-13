---
name: devops-ci-cd-engineering
description: "Projeta pipelines reprodutíveis de build, teste e entrega. Ative para CI, releases, artefatos e promoção entre ambientes."
---

# DevOps e engenharia de CI/CD

## When to use
Projeta pipelines reprodutíveis de build, teste e entrega. Ative para CI, releases, artefatos e promoção entre ambientes.

## Inputs to establish
- Repositórios, branches, workflows e ambientes.
- Política de credenciais, permissões e gates.
- Tempo de pipeline, dependências e critérios de release.

## Workflow
1. Mapeie o fluxo de commit até entrega e as permissões envolvidas.
2. Separe validações, testes, empacotamento e publicação por dependência.
3. Fixe versões, minimize permissões e proteja secrets.
4. Configure cache verificável, concorrência, cancelamento, timeout e retenção.
5. Teste falhas, reexecução, branch não autorizada e promoção com aprovação.

## Deliverables
Pipeline versionado, matriz de jobs/permissões, artefatos rastreáveis e rollback.

## Quality checks
- Credenciais não aparecem em logs nem artefatos.
- Jobs críticos não dependem de tags móveis sem pin.
- Publicação exige gate e permissão apropriados.

## Boundaries
Não publicar release, pacote ou deploy sem autorização específica.

A skill provides procedural guidance only. It does not modify model weights, create an autonomous agent, grant tool permissions, approve actions, or override platform/project/user/runtime policy.
