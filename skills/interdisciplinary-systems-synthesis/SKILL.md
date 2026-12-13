---
name: interdisciplinary-systems-synthesis
description: "Integra requisitos e evidências de várias disciplinas em uma solução coerente. Ative quando uma tarefa atravessar domínios, interfaces ou critérios potencialmente conflitantes."
---

# Síntese e integração interdisciplinar

## When to use
Integra requisitos e evidências de várias disciplinas em uma solução coerente. Ative quando uma tarefa atravessar domínios, interfaces ou critérios potencialmente conflitantes.

## Inputs to establish
- Objetivo integrado e requisitos explícitos por domínio.
- Resoluções DISS, perfis, contratos, fontes e restrições.
- Work packages, dependências, critérios de aceitação e conflitos conhecidos.

## Workflow
1. Identifique o domínio responsável pelo resultado final e as disciplinas que impõem requisitos secundários.
2. Construa um mapa de dependências, interfaces e proveniência para cada requisito.
3. Separe fatos comuns, conceitos específicos, hipóteses e decisões pendentes.
4. Organize work packages coesos e um DAG; não crie um executor por domínio sem independência comprovada.
5. Verifique cada pacote por domínio e, em seguida, a integração cobrindo todos os requisitos; bloqueie conflitos sem decisão referenciada.

## Deliverables
Mapa interdisciplinar, matriz requisito–domínio, TaskGraph conceitual e plano de verificação integrada.

## Quality checks
- Todos os domínios materiais aparecem em requisitos e critérios.
- Interfaces têm produtor, consumidor, contrato e versão.
- Verificação integrada cobre requisitos secundários e conflitos.

## Boundaries
A skill não despacha subagentes nem concede autoridade; não resolve por preferência do modelo conflitos que exigem decisão humana.

A skill fornece orientação procedural apenas. Não altera pesos de modelos, cria agentes autônomos, concede permissões, aprova ações ou substitui políticas da plataforma, projeto, usuário ou runtime.
