# Kokoro-82M — síntese local de voz

**Categoria:** Text-to-Speech (TTS) neural  
**Estado:** catalogado; integração e benchmark local pendentes  
**Modelo:** Kokoro-82M (82 milhões de parâmetros)  
**Idioma prioritário:** português brasileiro (`pt-BR`)  
**Licença declarada da distribuição LiteRT:** Apache-2.0  
**Pesos no Git:** não incluir; obter diretamente da origem oficial e verificar metadados/hash no momento do download.

## Objetivo

Disponibilizar síntese de fala local para aplicações e agentes: leitura de respostas, notificações, feedback de execução e interfaces faladas. O Kokoro é um mecanismo de geração de áudio; não assume planejamento, raciocínio, memória ou autoridade de execução.

## Distribuição recomendada para avaliação

A distribuição [litert-community/Kokoro-82M](https://huggingface.co/litert-community/Kokoro-82M) empacota o modelo para MediaPipe Text-to-Speech / LiteRT-LM em um artefato local.

| Variante | Tamanho publicado | Execução | Uso recomendado |
|---|---:|---|---|
| `kokoro_int8_fp16.litertlm` | ~295 MB | CPU ou GPU | **Baseline inicial**, por não depender de GPU compatível |
| `kokoro_int8_gpu_fp16.litertlm` | ~295 MB | CPU + GPU delegate compatível | Experimento de aceleração; requer validação do delegate no host |

A variante GPU depende de um delegate suportado (OpenCL, WebGPU ou Metal, conforme plataforma). Não presumir que uma GPU AMD específica será acelerada automaticamente. Se o delegate não estiver disponível, o runtime pode executar partes do pipeline em CPU; isso deve ser detectado e registrado.

### Português brasileiro

A distribuição documenta três vozes para `pt-BR`:

- `pf_dora`
- `pm_alex`
- `pm_santa`

A presença de vozes e locale é suporte declarado pelo pacote, não uma avaliação subjetiva de qualidade. A naturalidade, pronúncia de nomes, números, siglas e prosódia precisam ser avaliadas com falantes de português brasileiro.

## Aquisição

Página do modelo e instruções oficiais:

- [Kokoro-82M LiteRT — Hugging Face](https://huggingface.co/litert-community/Kokoro-82M)
- [MediaPipe Text-to-Speech — documentação](https://developers.google.com/edge/mediapipe/solutions/audio/text_to_speech/index)
- [Kokoro original — GitHub](https://github.com/hexgrad/kokoro)
- [Modelo original — Hugging Face](https://huggingface.co/hexgrad/Kokoro-82M)

Exemplo de aquisição da variante CPU/GPU documentada pelo mantenedor da distribuição:

```bash
python -m pip install -U huggingface_hub
hf download litert-community/Kokoro-82M \
  kokoro_int8_fp16.litertlm \
  --local-dir ./models/kokoro
```

Não executar o download automaticamente durante instalação de dependências. O artefato tem centenas de megabytes e deve ser armazenado fora do histórico Git, em diretório de modelos/cache configurável. Depois do download, registrar tamanho, SHA-256, data, versão/revisão do repositório e licença apresentada nos metadados.

## Integração proposta

Manter uma interface de adaptador desacoplada do runtime:

- entrada: texto UTF-8, locale, voice ID, parâmetros de síntese;
- saída: áudio PCM/WAV com sample rate e canais explicitamente declarados;
- metadados: modelo, versão, voz, runtime, backend, latência e duração;
- erros: modelo ausente, voz incompatível, texto inválido, memória insuficiente, backend indisponível e falha de síntese.

A aplicação consumidora deve poder trocar o runtime sem alterar a interface de alto nível. A síntese não deve bloquear o loop principal de interação; usar fila/canal assíncrono e limites de tamanho de texto.

## Plano de validação

O protocolo reproduzível está em [benchmark/README.md](benchmark/README.md) e as entradas fixas em [benchmark/cases.json](benchmark/cases.json).

Métricas mínimas:

1. latência até o primeiro áudio;
2. tempo total de síntese e real-time factor (RTF);
3. pico de RAM e uso de CPU;
4. backend efetivamente utilizado (CPU/GPU);
5. falhas, cortes, clipping e áudio vazio;
6. avaliação humana de inteligibilidade, pronúncia e naturalidade em pt-BR.

Comparar as três vozes com os mesmos textos. Executar primeiro a variante CPU como baseline; só então testar a variante GPU. Repetir cada caso após aquecimento e preservar logs/ambiente.

## Compatibilidade de hardware

A compatibilidade do runtime LiteRT com um delegate gráfico não equivale a suporte garantido para qualquer GPU. O teste no host-alvo deve confirmar driver, delegate carregado, dispositivo selecionado e ausência de fallback silencioso. Até essa validação, CPU é o caminho de referência.

## Licenciamento e proveniência

A página da distribuição LiteRT declara Apache-2.0 para o bundle autocontido. Preservar os avisos de licença e confirmar os metadados da revisão exata baixada. Não estender automaticamente essa conclusão a wrappers, runtimes ou ferramentas externas que venham a ser adicionados.

## Estado atual e critérios de conclusão

- [x] Recurso e origem identificados.
- [x] Suporte declarado a pt-BR e IDs das vozes registrados.
- [x] Variantes CPU/GPU e tamanhos aproximados documentados.
- [x] Protocolo e conjunto fixo de casos de benchmark definidos.
- [ ] Artefato baixado e SHA-256 registrado.
- [ ] Runtime instalado em ambiente isolado e versão fixada.
- [ ] Síntese real das três vozes validada.
- [ ] Benchmark CPU concluído no host-alvo.
- [ ] Backend GPU avaliado sem presumir compatibilidade.
- [ ] Avaliação humana de pronúncia/naturalidade concluída.

**Não classificar como integrado ou validado até concluir os itens pendentes.**
