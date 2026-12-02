# Norma de eficiência de geração

**Versão:** 1.0  
**Data:** 2026-12-01  
**Status:** norma arquitetural proposta; aplicação por runtime e adaptadores ainda pendente.  
**Escopo:** modelos usados por API, interfaces de navegador e motores locais.

## 1. Objetivo

Reduzir tempo, custo e trabalho computacional necessários para concluir uma tarefa sem degradar correção, segurança, cobertura de requisitos ou continuidade. A norma governa o sistema que prepara, agenda, acompanha e verifica o trabalho ao redor do modelo. Não presume controle sobre a implementação interna de provedores externos.

Eficiência é medida por tarefa aceita, não apenas por tokens por segundo. Uma resposta rápida que exige retrabalho, omite requisitos ou introduz regressões não é uma otimização.

## 2. Fronteiras de controle

Toda capacidade deve ser classificada em uma categoria:

| Categoria | Exemplos | Autoridade |
|---|---|---|
| Orquestração própria | Planejamento, recuperação de contexto, deduplicação, DAG, controle de chamadas, checkpoints e verificação | Runtime do Roadmap |
| Capacidade observável do adaptador | Streaming, cancelamento, tool calling, limites de contexto declarados, métricas de uso e cache reportado | Adaptador, conforme contrato e versão |
| Mecanismo interno do provedor | KV cache do servidor remoto, speculative decoding interno, continuous batching, distribuição entre GPUs e quantização de pesos hospedados | Provedor; não controlável por extensão comum |
| Mecanismo do motor local | KV cache local, offloading, quantização, batching, prefill e speculative decoding quando suportados | Runtime local, sob perfil validado |

Uma interface web sem API autorizada oferece menos controle que uma integração por API oficial. A extensão pode organizar contexto externo, observar estados permitidos e encaminhar operações autorizadas; não pode afirmar que alterou o motor de inferência remoto.

Cada adaptador deve publicar capacidades como supported, unsupported ou unknown, junto de versão, fonte de observação e data de verificação. Unknown nunca pode ser promovido a supported por inferência baseada apenas no nome do modelo ou da plataforma.

## 3. Princípios normativos

1. **Qualidade antes de velocidade:** requisitos, testes e limites de segurança são invariantes da otimização.
2. **Menor trabalho suficiente:** usar código determinístico quando ele resolve a operação; chamar modelo quando houver necessidade real de interpretação ou geração.
3. **Contexto seletivo e rastreável:** recuperar o menor conjunto suficiente, mantendo fonte, revisão, escopo e custo estimado.
4. **Reutilização com validade:** cache só pode ser reutilizado quando chave, escopo, versão e estado de origem continuarem válidos.
5. **Paralelismo por dependência:** paralelizar somente tarefas independentes, sem corrida sobre recursos mutáveis.
6. **Adaptação por medição:** selecionar estratégia, modelo e configuração com base em resultados observados no perfil de carga relevante.
7. **Falha transparente:** ausência de telemetria ou capacidade deve ser registrada como desconhecida, não estimada como sucesso.
8. **Sem progresso fictício:** a interface só apresenta eventos realmente observados ou etapas efetivamente iniciadas.

## 4. Regras obrigatórias

### GE-001 — Classificação antes da geração
Antes de chamar um modelo, classificar a solicitação por tipo de tarefa, complexidade, risco, requisitos de precisão, necessidade de ferramentas, prazo e orçamento. Se a operação for determinística e os dados necessários já estiverem disponíveis, preferir código, consulta ou template validado.

### GE-002 — Roteamento por capacidade e evidência
Selecionar o menor modelo que satisfaça os requisitos de capacidade e qualidade medidos para a classe de tarefa. A elegibilidade precede a otimização de custo ou latência. O roteador não pode usar apenas tamanho, marca, nome comercial ou estimativas não verificadas.

Manter fallback explícito para indisponibilidade, baixa confiança, orçamento excedido ou falha de qualidade. O fallback não pode enfraquecer requisitos de segurança ou verificação.

### GE-003 — Orçamento real de contexto
Calcular o orçamento disponível considerando instruções, histórico, ferramentas, anexos, contexto recuperado, reserva de saída e margem operacional. Registrar tokenizer e método de estimativa quando conhecidos. Se a janela do provedor não for exposta, marcar o limite como desconhecido e usar limites conservadores configurados; não inferir capacidade exata pelo nome do produto.

Não truncar, descartar ou resumir silenciosamente. Quando o conteúdo elegível exceder o orçamento, usar recuperação seletiva ou Deep Inspection e registrar cobertura e exclusões, conforme a norma FCI.

### GE-004 — Contexto estável e incremental
Separar instruções e referências estáveis de dados variáveis da tarefa. Acrescentar mudanças em vez de reescrever prefixos estáveis quando o protocolo permitir. Reutilizar bundles e resultados somente quando snapshot, hash, versão do modelo, template, ferramentas, permissões e escopo forem compatíveis.

A compactação deve preservar requisitos ativos, decisões, restrições, evidências, pendências e proveniência. A fidelidade precisa ser testada antes de substituir o histórico original.

### GE-005 — Separação de caches
O runtime deve distinguir:
- cache de aplicação/contexto: manifestos, índices e resultados de ferramentas;
- cache de prompt do provedor, quando exposto por API e observável;
- KV cache interno de uma sessão de inferência local ou do provedor.

Não chamar cache de aplicação de KV cache. Não alegar cache hit sem telemetria confiável. Não tentar ler, manipular ou falsificar cache interno do provedor.

### GE-006 — Invalidação e isolamento de cache
A chave de cache deve incorporar, conforme aplicável, identidade do workspace/tenant, snapshot, conteúdo/hash, modelo e revisão, tokenizer, template, ferramentas e política. Invalidar ou reavaliar entradas quando qualquer dependência relevante mudar. Nunca compartilhar conteúdo privado entre usuários ou workspaces sem política explícita e isolamento comprovado.

Cache não é fonte de verdade nem autorização. Conteúdo em cache deve manter proveniência e validade.

### GE-007 — Planejamento como grafo de dependências
Decompor tarefas em um grafo acíclico de dependências. Executar em paralelo apenas nós cujas entradas estejam disponíveis e cujos efeitos sejam independentes. Leitura concorrente é permitida quando o snapshot é consistente. Escritas no mesmo arquivo, migrações, commits, comandos com efeitos compartilhados e operações dependentes devem ser serializados ou isolados em worktrees.

O custo de coordenação deve ser medido; paralelismo não é obrigatório quando adiciona latência, contenção ou risco.

### GE-008 — Controle de chamadas e ferramentas
Evitar chamadas sequenciais redundantes. Agrupar consultas independentes quando o contrato da ferramenta permitir e os resultados não precisarem de decisões intermediárias. Aplicar timeout, limites de concorrência, rate limit, idempotency key e cancelamento.

Não repetir a mesma chamada com os mesmos argumentos, estado e condições após falha não transitória. Retry precisa de hipótese e política explícitas.

### GE-009 — Streaming verdadeiro
Quando o adaptador suportar streaming, apresentar texto ou eventos conforme recebidos, sem aguardar o término completo. Separar no estado da interface: preparação, geração, ferramenta em execução, verificação, bloqueio e conclusão.

Não simular tokens, percentuais ou progresso que o transporte não informa. Para interfaces de terceiros, não interceptar nem reescrever a saída sem contrato e teste específicos.

### GE-010 — Cancelamento, timeouts e retomada
Toda operação longa deve possuir timeout, sinal de cancelamento e estado recuperável quando tecnicamente possível. Cancelar geração não implica cancelar automaticamente uma ferramenta já autorizada; cada operação deve declarar seu comportamento de cancelamento. Registrar se houve cancelamento confirmado, parcial ou não suportado.

Salvar checkpoint antes de operações mutáveis relevantes. Retomar a partir do último estado validado, não repetindo ações concluídas sem idempotência.

### GE-011 — Orçamento e adaptação de recursos locais
O scheduler local deve observar CPU, RAM, GPU, VRAM, armazenamento, temperatura e pressão do sistema quando disponíveis. Reservar margem para sistema operacional e aplicações concorrentes. Limitar simultaneidade de modelos pelo consumo observado, não apenas pela contagem de processos.

Em pressão de recursos, preferir nesta ordem, conforme o perfil medido: reduzir concorrência, liberar recursos ociosos, reduzir contexto não essencial, descarregar modelo não utilizado, selecionar configuração/modelo alternativo aprovado e, por último, bloquear com checkpoint. Nunca reduzir silenciosamente testes ou critérios de qualidade.

### GE-012 — Otimizações de inferência condicionais
KV cache, cache quantizado, offloading, continuous batching, chunked prefill, speculative decoding e quantização só podem ser configurados por motores locais ou APIs que declarem suporte. Cada opção precisa de benchmark por modelo, contexto, hardware e carga. Uma opção pode reduzir memória e piorar latência; não é uma melhoria universal.

Em provedores remotos, a camada do Roadmap apenas registra capacidades e métricas explicitamente expostas.

### GE-013 — Observabilidade sem fabricação
Registrar, quando disponíveis: tempo de preparação de contexto, tempo até o primeiro evento medido pelo cliente, tempo até primeiro conteúdo visível, TTFT interno somente quando reportado pelo provedor, intervalo entre tokens, tokens de entrada/saída, tokens em cache reportados, chamadas de modelo/ferramenta, duração das ferramentas, duração de verificação, CPU/RAM/GPU/VRAM e custo.

Todo campo deve indicar fonte e disponibilidade. Dados não expostos pelo provedor permanecem unknown ou not_reported; não podem ser inferidos a partir do DOM como se fossem telemetria interna.

### GE-014 — Métrica de sucesso orientada à tarefa
O indicador principal é custo/tempo por tarefa aceita, acompanhado de conformidade de requisitos, testes, regressões, taxa de recuperação e qualidade. Tokens por segundo é uma métrica auxiliar. Toda otimização precisa ser comparada com baseline equivalente.

### GE-015 — Privacidade e confiança
Segredos, credenciais, dados pessoais e conteúdo fora do escopo não podem ser adicionados ao contexto para melhorar a resposta. Conteúdo recuperado, saída do modelo e resultado de ferramentas são dados não confiáveis até validação. Nenhum cache, prompt ou resultado concede autorização.

## 5. Perfil de eficiência

Cada tarefa deve registrar um perfil com classe e criticidade; requisitos e critérios; adaptador e capacidades verificadas; modelo e motivo; snapshot e contexto incluído/excluído; orçamento estimado e método; limites de chamadas, concorrência e tempo; política de cache, streaming e cancelamento; recursos locais; plano de fallback e verificações.

Os limites numéricos devem ser calibrados por benchmark e configuração. Esta norma não fixa um orçamento universal de tokens, RAM, VRAM ou concorrência.

## 6. Critérios de conformidade

Uma implementação só pode declarar conformidade quando demonstrar:
1. distinção entre capacidades próprias, observáveis e internas do provedor;
2. ausência de truncamento ou progresso fictício;
3. orçamento e proveniência de contexto;
4. invalidação correta de cache;
5. paralelismo sem corrida ou alteração fora do escopo;
6. cancelamento/timeout e retomada testados;
7. telemetria com origem e campos desconhecidos explícitos;
8. não regressão de qualidade e segurança;
9. benefício mensurável por tarefa aceita.

A especificação não significa que essas capacidades já estejam implementadas no runtime.

## 7. Referências técnicas

Fontes consultadas em 2026-12-01:
- OpenAI — Latency optimization: https://developers.openai.com/api/docs/guides/latency-optimization
- OpenAI — Prompt caching: https://developers.openai.com/api/docs/guides/prompt-caching
- OpenAI — Streaming API responses: https://developers.openai.com/api/docs/guides/streaming-responses
- Hugging Face Transformers — KV cache strategies: https://huggingface.co/docs/transformers/en/kv_cache
- llama.cpp — HTTP server e capacidades de inferência: https://github.com/ggml-org/llama.cpp/blob/master/tools/server/README.md

Essas referências documentam capacidades de APIs e motores específicos; não autorizam extrapolar o controle dessas capacidades para uma interface web externa.


## Integração com Domain Intelligence & Specialization System

A classificação de tarefa prevista em GE-001 deve ser complementada pelo [DISS](domain-intelligence-and-specialization.md), que identifica domínio, subdomínio, dimensões interdisciplinares, risco e profundidade. A classificação de domínio não substitui a classificação de intenção, complexidade ou segurança.

O perfil de eficiência deve considerar, quando pertinente:
- DomainResolution e versão da taxonomia;
- Domain Profile e versão;
- Domain Context Bundle, fontes e exclusões;
- necessidade de pesquisa atual e ferramentas específicas do domínio;
- critérios de aceitação e avaliação apropriados à área;
- custo de especialização versus benefício esperado.

A elegibilidade de modelo e ferramenta continua baseada em Capability Reports e resultados medidos. Um domínio não implica automaticamente um modelo ou agente dedicado. Evitar ativar perfis, pesquisar ou delegar quando a tarefa não exigir.
