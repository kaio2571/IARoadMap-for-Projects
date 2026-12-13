---
name: llm-agent-architecture
description: "Projeta agentes com modelos de linguagem, ferramentas, memória e ciclos de controle. Ative para orquestração, estados, delegação e verificação."
---

# Arquitetura de agentes com LLM

## When to use
Projeta agentes com modelos de linguagem, ferramentas, memória e ciclos de controle. Ative para orquestração, estados, delegação e verificação.

## Inputs to establish
- Objetivo, tarefas e ambiente de execução.
- Ferramentas, APIs, políticas, memória e identidade do executor.
- Limites de latência, orçamento e autonomia.

## Workflow
1. Defina papel, entradas/saídas, estados e condições de abstenção.
2. Separe proposta do modelo, Policy Gate, executor e verificador independente.
3. Projete schemas de ferramenta tipados, timeouts, idempotência e recibos.
4. Use memória com escopo, proveniência, validade e status epistemológico.
5. Avalie trajetórias reais, injection, loops, erros de ferramenta e conclusão prematura.

## Deliverables
Diagrama de componentes, contratos, máquina de estados, limites e plano de avaliação.

## Quality checks
- Saída do modelo não concede permissões.
- Ações mutáveis dependem de validação externa.
- Estado e evidências são rastreáveis.

## Boundaries
Não tratar modelo como executor confiável nem habilitar shell genérico por texto; autonomia depende de gates externos.

A skill provides procedural guidance only. It does not modify model weights, create an autonomous agent, grant tool permissions, approve actions, or override platform/project/user/runtime policy.
