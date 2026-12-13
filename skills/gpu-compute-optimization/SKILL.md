---
name: gpu-compute-optimization
description: "Otimiza kernels e cargas paralelas em GPU. Ative para Vulkan, ROCm, CUDA quando disponível, memória, ocupação e profiling."
---

# Otimização de computação em GPU

## When to use
Otimiza kernels e cargas paralelas em GPU. Ative para Vulkan, ROCm, CUDA quando disponível, memória, ocupação e profiling.

## Inputs to establish
- GPU, arquitetura, driver, runtime, API e compilador.
- Kernel/workload, dados, precisão e batch.
- Profiling, memória e objetivos de performance.

## Workflow
1. Confirme arquitetura, backend, driver e toolchain reais.
2. Meça baseline incluindo transferências host-device, sincronização e execução.
3. Use profiler para localizar ocupação, divergência, acesso à memória e compute.
4. Otimize layout, coalescência, batching e fusão de kernels com testes de equivalência.
5. Repita em volumes relevantes e monitore temperatura, memória e estabilidade.

## Deliverables
Perfil de gargalo, otimizações de kernel/configuração, benchmark e análise de precisão.

## Quality checks
- Benchmark inclui transferência e sincronização.
- Resultados respeitam tolerância numérica.
- Backend é comprovado na máquina-alvo.

## Boundaries
Não sugerir APIs indisponíveis nem exceder VRAM para ganhar throughput.

A skill provides procedural guidance only. It does not modify model weights, create an autonomous agent, grant tool permissions, approve actions, or override platform/project/user/runtime policy.
