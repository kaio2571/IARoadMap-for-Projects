# Protocolo de benchmark — Kokoro pt-BR

**Estado:** protocolo definido; medições ainda não executadas.  
**Baseline:** bundle LiteRT CPU/GPU `kokoro_int8_fp16.litertlm`.  
**Comparação:** bundle `kokoro_int8_gpu_fp16.litertlm`, somente após validar delegate compatível.

## 1. Objetivo

Medir viabilidade de síntese local em português brasileiro, sem confundir velocidade de geração com qualidade perceptiva. Nenhum resultado deve ser registrado sem identificar host, runtime, modelo, voz, backend e condições de execução.

## 2. Ambiente a registrar

- distribuição e versão do Linux;
- kernel e driver gráfico;
- CPU, número de threads e governor;
- GPU, driver e delegate efetivamente carregado;
- RAM total e pico de RSS do processo;
- versão do Python, MediaPipe/LiteRT e dependências;
- nome do bundle, revisão upstream, tamanho e SHA-256;
- configuração de threads, aquecimento e concorrência.

## 3. Casos de teste

Usar exatamente as entradas de `cases.json`. Não alterar pontuação ou texto entre vozes e backends. Registrar separadamente qualquer normalização aplicada pelo runtime.

Executar cada caso com as vozes `pf_dora`, `pm_alex` e `pm_santa`.

## 4. Procedimento

1. Validar hash e metadados do bundle.
2. Fazer uma execução de aquecimento por voz, fora das medições.
3. Executar cada caso pelo menos 5 vezes por voz; usar 10 repetições na rodada confirmatória.
4. Salvar WAVs com nomes determinísticos e logs JSON/CSV.
5. Medir latência da chamada, latência até o primeiro áudio (se streaming), duração do áudio, tempo de síntese e pico de RSS.
6. Calcular `RTF = tempo_de_síntese_segundos / duração_do_áudio_segundos`; menor que 1 indica geração mais rápida que tempo real.
7. Inspecionar duração, silêncio inesperado, clipping, áudio vazio e exceções.
8. Repetir com a variante GPU apenas após confirmar no log o delegate e dispositivo realmente utilizados.
9. Não comparar medições feitas com configurações de threads ou condições térmicas diferentes sem identificar essa diferença.

## 5. Avaliação de qualidade

Realizar avaliação humana cega dos áudios, em ordem aleatória, usando escala de 1 a 5 para:

- inteligibilidade;
- naturalidade/prosódia;
- pronúncia de palavras e nomes;
- leitura de números, datas e siglas.

Incluir falantes de português brasileiro. A escolha da voz padrão não pode ser feita apenas por RTF.

## 6. Critérios mínimos de aceitação

- 100% dos casos produzem WAV não vazio e decodificável;
- nenhuma exceção ou truncamento inexplicado;
- RTF mediano abaixo de 1,0 para o fluxo de fala interativo, ou justificativa explícita para uso não interativo;
- pico de memória dentro do orçamento definido pela aplicação;
- voz escolhida com média humana >= 4/5 em inteligibilidade e pronúncia;
- backend GPU só é considerado acelerado se o delegate/dispositivo forem confirmados e houver ganho repetível sem regressão de qualidade.

Os limites são gates propostos para o primeiro experimento, não resultados já alcançados. Ajustes exigem decisão registrada.

## 7. Artefatos de saída

Guardar fora do Git os WAVs brutos se forem volumosos; versionar apenas resultados agregados, scripts, metadados e hashes. Cada rodada deve conter:

- `environment.json`;
- `results.csv`;
- `summary.json`;
- hash do bundle e dos casos;
- logs de backend;
- decisão: aprovado, reprovado ou inconclusivo.

**Proibição:** não preencher tabelas com valores estimados nem declarar aceleração GPU sem evidência do runtime.
