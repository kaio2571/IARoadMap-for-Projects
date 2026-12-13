---
name: application-security-review
description: "Avalia ameaças, autenticação, autorização e superfícies de ataque. Ative para threat modeling, revisão segura, XSS, SSRF, injection e hardening."
---

# Revisão de segurança de aplicações

## When to use
Avalia ameaças, autenticação, autorização e superfícies de ataque. Ative para threat modeling, revisão segura, XSS, SSRF, injection e hardening.

## Inputs to establish
- Arquitetura, fluxos de dados, ativos e fronteiras de confiança.
- Identidade, papéis, permissões e exposição de rede.
- Código, configuração e dependências.

## Workflow
1. Defina ativos, adversários, limites de confiança e impactos.
2. Rastreie entradas não confiáveis até sinks e operações privilegiadas.
3. Revise autenticação, autorização por objeto, sessão, secrets, uploads, SSRF, injection e dependências.
4. Priorize achados por explorabilidade, impacto e evidência reproduzível.
5. Recomende correções e testes negativos somente no escopo autorizado.

## Deliverables
Threat model, achados com severidade/evidência, recomendações e testes de regressão.

## Quality checks
- Cada achado tem caminho de ataque ou evidência clara.
- Mitigações cobrem servidor e fronteiras de confiança reais.
- Testes negativos demonstram rejeição de acesso indevido.

## Boundaries
Não explorar sistemas de terceiros, exfiltrar dados ou estabelecer persistência; não substitui auditoria independente.

A skill provides procedural guidance only. It does not modify model weights, create an autonomous agent, grant tool permissions, approve actions, or override platform/project/user/runtime policy.
