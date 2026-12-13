---
name: speech-and-audio-intelligence
description: "Projeta transcrição, síntese e análise de áudio/voz. Ative para ASR, TTS, diarização, classificação acústica e processamento de fala."
---

# Inteligência de áudio e voz

## When to use
Projeta transcrição, síntese e análise de áudio/voz. Ative para ASR, TTS, diarização, classificação acústica e processamento de fala.

## Inputs to establish
- Objetivo, idioma, domínio e formato de saída.
- Amostras, taxa de amostragem, canais e ruído.
- Modelo, latência e requisitos de privacidade.

## Workflow
1. Caracterize idioma, ruído, duração e condições de gravação.
2. Defina segmentação, normalização e VAD conforme a tarefa.
3. Escolha métrica: WER/CER, diarização, inteligibilidade ou avaliação humana.
4. Teste sotaques, falas sobrepostas, ruído e nomes próprios.
5. Compare qualidade, latência, privacidade e custo sob dados representativos.

## Deliverables
Pipeline de áudio, configuração e relatório de qualidade.

## Quality checks
- Preprocessing preserva conteúdo e timestamps.
- Erros são medidos por condição.
- Origem e permissão dos dados estão documentadas.

## Boundaries
Não clonar voz nem identificar pessoa sem autorização; voz sintética deve ser identificada quando houver risco de confusão.

A skill provides procedural guidance only. It does not modify model weights, create an autonomous agent, grant tool permissions, approve actions, or override platform/project/user/runtime policy.
