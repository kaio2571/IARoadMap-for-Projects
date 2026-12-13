---
name: debugging-root-cause
description: "Investiga falhas de software a partir de sintomas, logs e evidências reproduzíveis. Ative para bugs, crashes, regressões e erros de integração."
---

# Diagnóstico e causa raiz

## When to use
Investiga falhas de software a partir de sintomas, logs e evidências reproduzíveis. Ative para bugs, crashes, regressões e erros de integração.

## Inputs to establish
- Sintoma, impacto, frequência e reprodução.
- Logs, traces, métricas, versões e mudanças recentes.
- Estado esperado e estado observado.

## Workflow
1. Reproduza ou delimite a falha sem alterar prematuramente o estado observado.
2. Formule hipóteses concorrentes e ordene-as por evidência e custo de teste.
3. Colete evidência discriminante em traces, diffs, métricas e estados.
4. Teste uma hipótese por vez em ambiente seguro e registre resultados negativos.
5. Corrija a causa e adicione regressão que falhe antes da correção.

## Deliverables
Relatório de causa raiz, reprodução mínima, correção focalizada e teste de regressão.

## Quality checks
- Causa raiz sustentada por evidência, não mera correlação.
- Correção não mascara erros nem remove observabilidade.
- Regressão reproduz a classe da falha.

## Boundaries
Preserve logs e dados que possam ser evidência; incidente de segurança ou integridade exige escalonamento.

A skill provides procedural guidance only. It does not modify model weights, create an autonomous agent, grant tool permissions, approve actions, or override platform/project/user/runtime policy.
