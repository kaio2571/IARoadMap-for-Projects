---
name: api-contract-design
description: "Projeta APIs HTTP/RPC e interfaces de serviços com contratos estáveis, erros previsíveis e autorização por objeto. Ative ao criar endpoints, webhooks e integrações."
---

# Projeto de APIs e contratos

## When to use
Projeta APIs HTTP/RPC e interfaces de serviços com contratos estáveis, erros previsíveis e autorização por objeto. Ative ao criar endpoints, webhooks e integrações.

## Inputs to establish
- Casos de uso, consumidores e modelo de domínio.
- Schemas, autenticação, autorização e dados.
- Volume, latência, idempotência e observabilidade.

## Workflow
1. Defina recursos, operações, identidade e propriedade dos dados.
2. Especifique schemas, validação, paginação, erros e versionamento.
3. Modele idempotência, concorrência, timeout, cancelamento, retry e transações por operação.
4. Defina autorização no servidor por principal, objeto, propriedade e função.
5. Produza contrato executável e testes de compatibilidade.

## Deliverables
OpenAPI/IDL ou contrato equivalente, tabela de erros, matriz de autorização e testes.

## Quality checks
- Erros e estados são consistentes.
- Acesso cruzado e tentativas negativas são testados.
- Breaking changes têm migração e versão definidas.

## Boundaries
Não confiar em validação client-side nem em IDs fornecidos pelo cliente como prova de autorização.

A skill provides procedural guidance only. It does not modify model weights, create an autonomous agent, grant tool permissions, approve actions, or override platform/project/user/runtime policy.
