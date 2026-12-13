---
name: linux-systems-operations
description: "Diagnostica e administra Linux, serviços, armazenamento, memória e processos. Ative para Arch Linux, systemd, recursos do host e operação local."
---

# Administração e diagnóstico Linux

## When to use
Diagnostica e administra Linux, serviços, armazenamento, memória e processos. Ative para Arch Linux, systemd, recursos do host e operação local.

## Inputs to establish
- Distribuição, kernel, hardware e versões.
- Sintomas, logs, unidades systemd, mounts e métricas.
- Objetivo e limites de downtime/privilégio.

## Workflow
1. Colete estado sem alterar serviços, processos, cgroups, mounts e recursos.
2. Isole aplicação, runtime, kernel, driver, armazenamento ou rede.
3. Use ferramentas nativas para confirmar hipóteses e guardar saídas relevantes.
4. Proponha a menor mudança reversível, com backup de configuração e plano de retorno.
5. Valide após a alteração e monitore estabilidade.

## Deliverables
Diagnóstico por camada, comandos reproduzíveis, patch de configuração e evidências antes/depois.

## Quality checks
- Distingue CPU, RAM, VRAM, I/O e rede.
- Privilégios são minimizados e justificados.
- Recuperação é possível e documentada.

## Boundaries
Não executar sudo, formatar, particionar, desabilitar proteções ou reiniciar serviços críticos sem autorização explícita.

A skill provides procedural guidance only. It does not modify model weights, create an autonomous agent, grant tool permissions, approve actions, or override platform/project/user/runtime policy.
