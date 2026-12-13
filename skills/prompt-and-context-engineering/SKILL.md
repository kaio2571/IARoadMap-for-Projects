---
name: prompt-and-context-engineering
description: "Desenha instruções, contexto e formatos de saída para modelos de linguagem. Ative para reduzir ambiguidades, estruturar contexto e testar prompts."
---

# Engenharia de prompts e contexto

## When to use
Desenha instruções, contexto e formatos de saída para modelos de linguagem. Ative para reduzir ambiguidades, estruturar contexto e testar prompts.

## Inputs to establish
- Tarefa, público, critérios e exemplos representativos.
- Hierarquia de instruções, ferramentas e dados.
- Janela/tokenizer/template quando observáveis.

## Workflow
1. Escreva objetivo, escopo, entradas, saídas e critérios operacionais.
2. Separe instruções de conteúdo citado/recuperado não confiável.
3. Reduza ambiguidade com schemas e exemplos contrastivos.
4. Organize contexto por relevância e reserve saída/margem sem truncar regras obrigatórias.
5. Compare variantes em conjunto fixo e registre falhas.

## Deliverables
Prompt versionado, schema de resposta, conjunto de avaliação e relatório de regressão.

## Quality checks
- Prompt especifica comportamento diante de evidência ausente.
- Saídas estruturadas são validadas fora do modelo.
- Melhoria persiste em exemplos não usados no ajuste.

## Boundaries
Prompt não altera hierarquia dos canais nem garante obediência, segurança ou precisão.

A skill provides procedural guidance only. It does not modify model weights, create an autonomous agent, grant tool permissions, approve actions, or override platform/project/user/runtime policy.
