---
name: distributed-systems-reliability
description: "Projeta tolerância a falhas, consistência e operação de serviços distribuídos. Ative para filas, workers, microserviços, replicação e recuperação."
---

# Confiabilidade de sistemas distribuídos

## When to use
Projeta tolerância a falhas, consistência e operação de serviços distribuídos. Ative para filas, workers, microserviços, replicação e recuperação.

## Inputs to establish
- Topologia, dependências e fluxos de mensagens/dados.
- SLOs, latência, volume e consistência.
- Retries, filas, idempotência, tracing e recuperação.

## Workflow
1. Desenhe caminhos síncronos/assíncronos e pontos únicos de falha.
2. Defina timeout, retry limitado, backoff, circuit breaker e cancelamento.
3. Projete idempotência, ordenação, deduplicação e consistência por operação.
4. Estabeleça SLI/SLO, tracing correlacionado e alertas acionáveis.
5. Teste atraso, duplicação, partição e recuperação em ambiente controlado.

## Deliverables
Mapa de falhas, contratos de confiabilidade, SLOs e testes de resiliência.

## Quality checks
- Retries não amplificam carga nem repetem efeitos não idempotentes.
- SLO mede experiência relevante.
- Recuperação e reconciliação são testadas.

## Boundaries
Não assumir exactly-once sem evidência; não injetar falhas em produção sem autorização.

A skill provides procedural guidance only. It does not modify model weights, create an autonomous agent, grant tool permissions, approve actions, or override platform/project/user/runtime policy.
