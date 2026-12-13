---
name: embedded-firmware-development
description: "Desenvolve firmware e integração de microcontroladores, sensores e periféricos. Ative para drivers, protocolos, boot e sistemas em tempo real."
---

# Desenvolvimento embarcado e firmware

## When to use
Desenvolve firmware e integração de microcontroladores, sensores e periféricos. Ative para drivers, protocolos, boot e sistemas em tempo real.

## Inputs to establish
- MCU/SoC, board, datasheet, revisão e toolchain.
- Interfaces elétricas, protocolos e pinout.
- Orçamento de flash/RAM/energia e modos de falha.

## Workflow
1. Valide datasheet, revisão da placa, pinagem e níveis elétricos.
2. Defina inicialização, estados, interrupções e ownership de periféricos.
3. Implemente drivers com timeout, recuperação e validação de dados.
4. Meça stack, heap, flash, latência, jitter e consumo no hardware.
5. Teste reset, brownout, desconexão, watchdog e atualização segura.

## Deliverables
Firmware, mapa de interfaces, configuração de build e relatório de ensaio físico.

## Quality checks
- Nenhum pino é presumido sem esquema/datasheet.
- Recursos são medidos na placa quando alegados.
- Falhas conduzem a estado seguro.

## Boundaries
Não gravar firmware em hardware conectado sem autorização; sistemas críticos exigem validação especializada.

A skill provides procedural guidance only. It does not modify model weights, create an autonomous agent, grant tool permissions, approve actions, or override platform/project/user/runtime policy.
