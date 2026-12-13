---
name: technical-documentation-engineering
description: "Produz documentação verificável para APIs, sistemas e operação. Ative para README, guias, ADRs, runbooks, referência de configuração e arquitetura."
---

# Engenharia de documentação técnica

## When to use
Produz documentação verificável para APIs, sistemas e operação. Ative para README, guias, ADRs, runbooks, referência de configuração e arquitetura.

## Inputs to establish
- Comportamento implementado, contratos e versões.
- Código, testes, exemplos e decisões.
- Público, formato e padrão editorial.

## Workflow
1. Identifique leitor, tarefa e versão real do produto.
2. Inspecione código e contratos; não documente intenção como comportamento existente.
3. Organize visão geral, pré-requisitos, passos, exemplos, erros e recuperação.
4. Valide comandos/exemplos em ambiente declarado quando possível.
5. Inclua versão, proveniência, limites e processo de atualização.

## Deliverables
Documento versionado, exemplos verificáveis, changelog e referências canônicas.

## Quality checks
- Passos correspondem à versão real.
- Exemplos são reproduzidos ou marcados como ilustrativos.
- Limitações e status são visíveis.

## Boundaries
Não declarar features ou suporte não comprovados; não incluir secrets reais em exemplos.

A skill provides procedural guidance only. It does not modify model weights, create an autonomous agent, grant tool permissions, approve actions, or override platform/project/user/runtime policy.
