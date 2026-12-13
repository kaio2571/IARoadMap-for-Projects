---
name: software-architecture-review
description: "Avalia arquitetura de aplicações, módulos, limites e dependências. Ative ao revisar um sistema existente, escolher padrões ou planejar mudanças estruturais."
---

# Revisão de arquitetura de software

## When to use
Avalia arquitetura de aplicações, módulos, limites e dependências. Ative ao revisar um sistema existente, escolher padrões ou planejar mudanças estruturais.

## Inputs to establish
- Objetivos funcionais/não funcionais e contexto operacional.
- Mapa de módulos, fluxos, contratos e dependências.
- Decisões, métricas e restrições conhecidas.

## Workflow
1. Delimite sistema, atores, fluxos críticos e requisitos não funcionais.
2. Reconstrua limites e dependências a partir do código e dos contratos atuais.
3. Avalie coesão, acoplamento, propriedade de dados, falhas, segurança, desempenho e operabilidade.
4. Compare a solução atual e alternativas viáveis, explicitando trade-offs e condições de validade.
5. Proponha evolução incremental, migração, reversão e critérios de verificação.

## Deliverables
Mapa de contexto, achados priorizados, ADR proposta e plano incremental.

## Quality checks
- Decisões importantes ligadas a requisitos ou evidências.
- Restrições eliminatórias não são compensadas por preferências.
- Compatibilidade e reversão estão explícitas.

## Boundaries
Diagramas não provam comportamento. Não declarar ADR aprovada nem iniciar migração, deploy ou mudança persistente sem autorização.

A skill provides procedural guidance only. It does not modify model weights, create an autonomous agent, grant tool permissions, approve actions, or override platform/project/user/runtime policy.
