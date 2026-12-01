# Arquitetura do runtime de inferência e roteamento

**Versão:** 0.1  
**Data:** 2026-12-01  
**Status:** proposta arquitetural; spike e benchmark de motores pendentes.

## 1. Objetivo

Definir uma camada independente de fornecedor para selecionar adaptadores de modelo, declarar capacidades, controlar orçamento e agendar inferência local. O runtime deve distinguir o que controla do que apenas observa.

Não é objetivo reproduzir o servidor de um provedor, contornar controles do navegador ou prometer acesso a mecanismos internos de terceiros.

## 2. Modos operacionais

| Modo | Entrada/saída | Controles do Roadmap |
|---|---|---|
| Interface web de terceiro | Conversa e eventos observáveis pela extensão | Preparar contexto externo, planejar tarefas, coordenar ferramentas locais autorizadas, acompanhar estado quando confiável |
| API oficial do provedor | Requisições e respostas estruturadas | Configurar somente parâmetros documentados, streaming, ferramentas, cancelamento e métricas expostas |
| Servidor de inferência local | API local ou processo nativo | Seleção de modelo, fila, contexto, recursos de hardware e opções expostas pelo motor |

O modo deve ser registrado por sessão. Um adaptador não pode mudar silenciosamente de API oficial para automação DOM, nem de provedor remoto para inferência local.

## 3. Contrato de capacidades

Cada adaptador deve retornar um Capability Report versionado. Campos mínimos:
- platform_id, adapter_id, adapter_version e verified_at;
- transport_mode e trust_level;
- streaming, structured_tool_calls, structured_output e cancellation: supported/unsupported/unknown;
- context_window somente quando documentado/observado e com fonte;
- usage_telemetry com campos efetivamente disponíveis;
- prompt_cache_controls e prompt_cache_telemetry;
- local_engine_controls: KV cache, batching, offload, quantização, prefill e speculative decoding, quando aplicáveis;
- limites, falhas conhecidas e testes de contrato.

Capacidade reportada não equivale a teste de segurança. Ações mutáveis continuam sujeitas ao Policy Gate.

## 4. Seleção de modelo

O roteador deve operar em duas etapas:

1. **Elegibilidade:** filtrar modelos que atendam modalidade, idioma, contexto necessário, ferramentas, formato de saída, política, disponibilidade e qualidade mínima demonstrada.
2. **Otimização:** entre os elegíveis, comparar taxa de sucesso, latência, custo, uso de memória, disponibilidade e variação por classe de tarefa.

A escolha deve conservar o motivo, os dados de benchmark e a versão da política. Se a qualidade for desconhecida ou insuficiente, selecionar um fallback validado ou retornar INCONCLUSIVE/BLOCKED; não escolher o modelo mais barato apenas por preço.

Não usar o nome do modelo como única fonte para inferir janela, ferramentas ou desempenho.

## 5. Contexto e cache

O runtime consome ContextBundle produzido pelo Context Engine. O bundle deve possuir snapshot, referências, hashes, estimativa de tokens, método de contagem, exclusões, razão de relevância e orçamento reservado.

Separar:
- cache de aplicação: manifestos, AST, mapas, busca, resultados de ferramentas;
- prompt cache do provedor: somente se documentado e observável pelo adaptador;
- KV cache do motor local: propriedade do backend de inferência.

Chaves de cache devem incorporar versão do modelo e template, parâmetros relevantes, snapshot/conteúdo, ferramentas e escopo de segurança. Invalidação é obrigatória quando uma dependência muda. Dados de um usuário/workspace nunca podem ser reaproveitados por outro sem política explícita.

Manter prefixos estáveis pode favorecer cache de prompt em APIs que implementem essa capacidade. A sessão e o texto estável, por si só, não garantem cache hit; usar telemetria fornecida pelo backend.

## 6. Scheduler local

O scheduler local deve:
- detectar capacidades reais de CPU, RAM, GPU, VRAM e driver;
- identificar motor, modelo, quantização e opções disponíveis;
- reservar margem de recursos para sistema operacional e aplicações;
- limitar concorrência por consumo observado e memória do KV cache;
- serializar operações que disputem o mesmo slot, modelo ou workspace;
- aplicar backpressure em filas e expor cancelamento;
- descarregar modelos ociosos por política de prioridade/histerese, não por oscilação instantânea;
- manter timeout, checkpoint e motivo de bloqueio;
- registrar pico de memória, duração, energia/temperatura quando disponíveis.

A configuração automática deve começar em modo de observação. Só aplicar mudanças de parâmetros depois de benchmark por backend e perfil de hardware.

## 7. Otimizações específicas do backend

KV cache, cache quantizado, cache estático, offloading, continuous batching, chunked prefill e speculative decoding são capacidades do backend. O catálogo deve armazenar suporte, versão, restrições e evidência por backend/modelo.

A opção não deve ser ativada globalmente. Exemplos de trade-offs que exigem avaliação:
- cache quantizado pode reduzir memória e piorar latência em contextos curtos;
- offloading pode aliviar VRAM e reduzir throughput por transferência;
- batching pode aumentar utilização e latência individual;
- speculative decoding depende de compatibilidade e custo do modelo auxiliar;
- prefill em blocos pode melhorar responsividade concorrente, mas exige tuning.

No navegador, o runtime não pode configurar essas opções internas do provedor. No modo API, só pode usar controles documentados e permitidos.

## 8. Fluxo de requisição

1. Receber Task e requisitos ativos.
2. Consultar estado real, permissões, orçamento e snapshot.
3. Resolver Capability Report do adaptador.
4. Montar ContextBundle sem omissão silenciosa.
5. Avaliar caminho determinístico ou chamada de modelo.
6. Selecionar modelo elegível e política de execução.
7. Agendar requisição com timeout, cancelamento e idempotência.
8. Receber streaming/eventos quando suportados; registrar proveniência e telemetria.
9. Executar ferramentas por Policy Gate e contratos tipados.
10. Verificar artefatos e requisitos por AIVP.
11. Registrar resultado, métricas e custo por tarefa aceita.
12. Propor atualização de política somente após evidência comparativa.

## 9. Observabilidade

Separar métricas:
- preparação: tempo de inspeção, retrieval e montagem do contexto;
- geração: tempo de despacho, TTFT, intervalo entre tokens, tokens de saída por segundo;
- orquestração: chamadas, filas, retries, paralelismo e duração de ferramenta;
- conclusão: duração total, testes, regressões e sucesso independente;
- recursos locais: CPU, RAM, GPU, VRAM, energia e temperatura;
- custo: tokens, custo reportado e custo por tarefa aceita.

TTFT do provedor, primeiro conteúdo visível no browser e primeira resposta útil são tempos diferentes. Registrar cada um separadamente. Campo não exposto permanece desconhecido.

## 10. Falhas e fallback

- Capacidade desconhecida: desativar o recurso dependente, não presumir suporte.
- Adaptador DOM incerto: não injetar comandos nem alterar a conversa.
- API indisponível: respeitar retry/backoff e manter idempotência.
- Recursos locais insuficientes: reduzir concorrência, descarregar ou selecionar alternativa previamente validada; caso contrário, bloquear com checkpoint.
- Contexto obsoleto: reconstruir bundle a partir do snapshot atual.
- Cache inválido: descartar e recalcular.
- Resultado incompleto: não declarar tarefa concluída.

## 11. Critérios de aceitação

- Interfaces e backends têm Capability Report testado e versionado.
- Nenhuma capacidade interna de provedor é apresentada como controlável.
- Roteamento registra elegibilidade, evidência e motivo.
- Cache tem isolamento e invalidação testados.
- Scheduler evita oversubscription e respeita cancelamento.
- Telemetria diferencia dado medido, estimado e desconhecido.
- Mudanças de configuração dependem de benchmark e não regressão.

## 12. Referências

- OpenAI — Latency optimization: https://developers.openai.com/api/docs/guides/latency-optimization
- OpenAI — Prompt caching: https://developers.openai.com/api/docs/guides/prompt-caching
- OpenAI — Streaming responses: https://developers.openai.com/api/docs/guides/streaming-responses
- Hugging Face — KV cache strategies: https://huggingface.co/docs/transformers/en/kv_cache
- llama.cpp — Server: https://github.com/ggml-org/llama.cpp/blob/master/tools/server/README.md
