---
name: inference-runtime-optimization
description: "Otimiza execução de modelos em CPU, GPU e memória heterogênea. Ative para loaders, quantização, batching, KV cache, offload, Vulkan e ROCm."
---

# Otimização de runtime de inferência

## When to use
Otimiza execução de modelos em CPU, GPU e memória heterogênea. Ative para loaders, quantização, batching, KV cache, offload, Vulkan e ROCm.

## Inputs to establish
- Modelo, formato, arquitetura e backend.
- CPU, RAM, GPU, VRAM, storage e drivers.
- Latência, contexto, concorrência e perfil de uso.

## Workflow
1. Confirme compatibilidade exata entre modelo, backend, driver e dispositivo.
2. Meça carregamento, prefill, decode, throughput, pico de memória e I/O.
3. Isole gargalo entre CPU, GPU, VRAM, RAM, barramento e armazenamento.
4. Altere uma variável por vez: batch, threads, offload, cache ou quantização.
5. Repita sob condições controladas e verifique qualidade e estabilidade.

## Deliverables
Perfil de gargalo, configuração condicional ao hardware, benchmark e rollback.

## Quality checks
- Backend suportado é comprovado na máquina-alvo.
- RAM/VRAM/swap são medidos durante a execução.
- Velocidade não mascara degradação de qualidade.

## Boundaries
Não assumir CUDA/Nvidia nem recomendar alocação acima da memória disponível; evite OOM e mudanças destrutivas.

A skill provides procedural guidance only. It does not modify model weights, create an autonomous agent, grant tool permissions, approve actions, or override platform/project/user/runtime policy.
