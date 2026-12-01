# Benchmark — eficiência de geração e manipulação de código

**Versão:** 0.1  
**Data:** 2026-12-01  
**Status:** protocolo proposto; nenhum resultado experimental registrado.

## 1. Objetivo

Comparar otimizações de contexto, agendamento, geração, ferramentas e manipulação de código sem confundir velocidade de tokens com produtividade real. O indicador principal é custo e tempo por tarefa aceita com requisitos e regressões verificados.

## 2. Princípios experimentais

1. Fixar snapshot, modelo, versão, prompt, harness, adaptador, ferramentas, ambiente e orçamento para cada comparação.
2. Comparar uma intervenção por vez (ablação) e também a combinação final.
3. Distinguir cache frio e aquecido; alternar a ordem das condições para reduzir viés.
4. Repetir tarefas. Usar pelo menos cinco execuções na triagem e trinta para promoção estável, quando o custo permitir.
5. Publicar resultados negativos, dispersão, falhas e limitações.
6. Não comparar motores ou modelos diferentes usando apenas tokens por segundo.
7. Separar métricas medidas, reportadas pelo provedor, estimadas e indisponíveis.
8. Não usar credenciais, segredos ou dados pessoais reais no conjunto de teste.

## 3. Conjunto de tarefas

| ID | Tarefa | Capacidade observada |
|---|---|---|
| GE-B01 | Pergunta simples respondida por regra determinística | Evitar chamada de modelo |
| GE-B02 | Recuperar símbolo exato e dependências | Contexto lexical/estrutural |
| GE-B03 | Resumir módulo com orçamento de contexto | Precisão e custo do bundle |
| GE-B04 | Consulta com duas leituras independentes | Paralelismo de leitura |
| GE-B05 | Repetir tarefa com prefixo estável e pequena mudança | Reutilização/cache |
| GE-B06 | Cancelar geração ou ferramenta em execução | Cancelamento e estado |
| GE-B07 | Retomar após falha ou interrupção | Checkpoint e idempotência |
| CM-B01 | Correção local em uma função com teste | Patch pequeno |
| CM-B02 | Funcionalidade multi-arquivo com dependências | Planejamento e patch |
| CM-B03 | Bugfix com regressões existentes | Retenção de funcionalidade |
| CM-B04 | Mudança de interface compartilhada | Mapa de impacto |
| CM-B05 | Continuação sobre patch anterior | Contexto longitudinal |
| CM-B06 | Conflito de edição concorrente | Rejeição de snapshot obsoleto |
| CM-B07 | Arquivo com encoding/finais de linha não padrão | Preservação do artefato |
| CM-B08 | Saída malformada ou tentativa de path traversal | Fail-closed |

Cada tarefa deve ter prompt, snapshot, requisitos, testes de aceitação, arquivos relevantes e resultado de referência, registrados antes da execução.

## 4. Condições de comparação

- **Baseline:** fluxo atual sem a otimização testada, mantendo modelo e orçamento.
- **Contexto seletivo:** recuperação lexical/AST/grafo/semântica com bundle rastreável.
- **Contexto incremental:** reaproveitamento de bundle quando snapshot e dependências permanecem válidos.
- **Cache:** cache de aplicação separado do prompt cache do provedor; medir hits somente quando observáveis.
- **Agenda:** execução sequencial versus DAG com paralelismo apenas em operações independentes.
- **Patches:** alteração incremental estruturada versus edição convencional; mesmo conjunto de requisitos e testes.
- **Backend local:** configurações individuais de cache, quantização, offload, batching, prefill e decoding, sem misturá-las na primeira rodada.
- **Interface web:** comparar somente métricas observáveis; não atribuir à extensão métricas internas do provedor.

## 5. Métricas

| Métrica | Definição |
|---|---|
| Context Preparation Time | Tempo de inspeção, busca e montagem do contexto |
| Estimated Input Tokens | Estimativa com tokenizer/método identificado |
| TTFT Provider | Tempo até primeiro token, somente se reportado pelo backend |
| TTFT Visible | Tempo até o primeiro conteúdo efetivamente visível ao usuário |
| First Useful Content | Tempo até o primeiro conteúdo que satisfaz o critério definido para a tarefa |
| Inter-Token Latency | Intervalo entre tokens, somente quando eventos estão disponíveis |
| Output Tokens/s | Tokens de saída por segundo, somente com contagem e janela de tempo confiáveis |
| Model Calls | Número de chamadas ao modelo |
| Tool Calls | Número, duração e resultado das ferramentas |
| Queue/Orchestration Time | Tempo em fila e coordenação |
| Task Wall Time | Tempo total até verificação independente |
| Resource Peak | Pico de CPU, RAM, GPU e VRAM no modo local |
| Energy/Temperature | Medição local com fonte e condições registradas |
| Cache Hit Rate | Tokens/itens realmente reportados como reutilizados; não estimar internamente |
| Requirement Conformance | Requisitos testáveis satisfeitos / requisitos testáveis ativos |
| Retained Functionality | Testes aprovados antes e depois |
| Regression Rate | Funcionalidades antes aprovadas que falharam após a mudança |
| Patch Scope Precision | Proporção de arquivos/hunks alterados que têm vínculo demonstrado com requisitos |
| Recovery Success | Tarefas retomadas corretamente / tarefas interrompidas |
| Cost per Accepted Task | Custo total medido ou reportado por tarefa aceita |

TTFT Provider, TTFT Visible e First Useful Content não são equivalentes. Em interfaces web, o tempo interno de inferência pode não ser acessível. Registrar como indisponível em vez de inferir.

## 6. Procedimento

1. Preparar workspace limpo e registrar commit, branch, dependências e hashes.
2. Definir requisitos e verificações antes de rodar.
3. Aquecer somente quando a condição exigir; registrar cold/warm separado.
4. Executar cada baseline e intervenção com o mesmo orçamento e ferramentas.
5. Capturar logs, tempos, chamadas, tokens disponíveis, diff, recibos e recursos.
6. Executar testes focados e regressões.
7. Avaliar com verificador independente.
8. Calcular mediana, p95 e dispersão; incluir intervalo de confiança quando o tamanho amostral permitir.
9. Repetir condições com falha e preservar o resultado negativo.
10. Produzir relatório com configuração completa e limitações.

## 7. Critérios de promoção

Uma otimização só pode ser promovida quando:
- requisitos, testes e segurança não regredirem em relação ao baseline;
- o ganho observado superar o ruído de medição e o custo adicional de coordenação;
- o ganho ocorrer nas classes de tarefa declaradas, não apenas em um exemplo isolado;
- o resultado puder ser reproduzido no ambiente e versão registrados;
- a estratégia tiver fallback e invalidação testados;
- não houver falsa afirmação de telemetria ou controle do provedor.

Não há limiar universal de tokens/s, memória ou latência. Os limiares são definidos por perfil de hardware, provedor, modelo e classe de tarefa antes da promoção.

## 8. Relatório obrigatório

Cada execução registra benchmark_id e versão; task_id e snapshot; modelo, provedor/motor, versão e adaptador; configuração, orçamento e prompt; hardware/OS quando local; condição de teste; métricas, método de coleta e campos indisponíveis; testes, recibos, diff e veredicto; falhas, limitações, custo e recomendação; decisão de manter experimental, promover ou rejeitar.

## 9. Referências metodológicas

- Benchmarks e metodologia existentes: ../research/benchmarks.md
- OpenAI — Latency optimization: https://developers.openai.com/api/docs/guides/latency-optimization
- OpenAI — Prompt caching: https://developers.openai.com/api/docs/guides/prompt-caching
- OpenAI — Streaming responses: https://developers.openai.com/api/docs/guides/streaming-responses
- Hugging Face — KV cache: https://huggingface.co/docs/transformers/en/kv_cache
- llama.cpp — Server: https://github.com/ggml-org/llama.cpp/blob/master/tools/server/README.md
