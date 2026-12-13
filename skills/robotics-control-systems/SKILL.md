---
name: robotics-control-systems
description: "Projeta controle, percepção e integração de robôs e atuadores. Ative para cinemática, planejamento, sensores e controle em malha fechada."
---

# Robótica e sistemas de controle

## When to use
Projeta controle, percepção e integração de robôs e atuadores. Ative para cinemática, planejamento, sensores e controle em malha fechada.

## Inputs to establish
- Modelo do robô, graus de liberdade, atuadores e sensores.
- Ambiente, tarefas e restrições físicas.
- Frequência, precisão, latência e dados de calibração.

## Workflow
1. Modele cinemática, dinâmica, limites e frames.
2. Caracterize sensores/atuadores, ruído, atraso e saturação.
3. Projete controlador e planejador com limites e estado de segurança.
4. Simule cenários e transições antes de acionar hardware.
5. Valide calibração, estabilidade, colisões, parada segura e resposta a falhas.

## Deliverables
Modelo, controlador, simulação, parâmetros e protocolo de validação física.

## Quality checks
- Unidades e frames são consistentes.
- Limites e paradas são codificados e testados.
- Simulação não é confundida com validação física.

## Boundaries
Não comandar robôs em ambiente ocupado sem análise de risco, proteções e autorização.

A skill provides procedural guidance only. It does not modify model weights, create an autonomous agent, grant tool permissions, approve actions, or override platform/project/user/runtime policy.
