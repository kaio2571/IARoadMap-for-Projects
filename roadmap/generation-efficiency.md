# Roadmap — eficiência de geração e manipulação de código

**Data:** 2026-12-01  
**Status geral:** normas e arquitetura propostas; implementação de runtime pendente.

## Objetivo

Elevar a eficiência do trabalho de modelos usados por API, navegador ou inferência local, reduzindo latência, custo, operações redundantes e regressões. A camada de orquestração é independente do fornecedor; cada integração é limitada às capacidades efetivamente declaradas e testadas.

## Documentos canônicos

- [Norma de eficiência de geração](../architecture/generation-efficiency-standard.md).
- [Norma de manipulação inteligente de código](../architecture/intelligent-code-manipulation.md).
- [Arquitetura do runtime de inferência](../architecture/inference-runtime.md).
- [Contratos do núcleo](../architecture/core-contracts.md).
- [Browser–Repository Bridge](../architecture/browser-repository-bridge.md).
- [AIVP](../architecture/artifact-intelligence-verification-protocol.md).
- [Benchmark de eficiência](../experiments/generation-efficiency-benchmark.md).

## Regras de execução

- Inspecionar o estado real e a revisão antes de editar qualquer artefato.
- Definir baseline, requisitos, riscos, orçamento e critérios de aceitação antes de implementar.
- Não repetir mecanismo já documentado; estender a fonte canônica.
- Fazer alterações incrementais em branch isolada e preservar workspaces/PRs existentes.
- Executar a menor implementação útil, testar e auditar antes de ampliar o escopo.
- Não declarar capacidade de navegador, API ou motor local sem teste por plataforma e versão.
- Não promover otimização sem benchmark comparável e verificação de não regressão.
- Registrar fatos, hipóteses, limitações e evidências separadamente.

## Fase 0 — Consolidação de contratos

**Estado:** especificação documental proposta.

- [x] Definir fronteira entre orquestração externa, capacidades observáveis e mecanismos internos do provedor.
- [x] Definir regras de orçamento de contexto, cache, paralelismo, streaming, cancelamento e observabilidade.
- [x] Definir protocolo de patch, snapshot, pré-condições, conflito, rollback e verificação.
- [x] Definir arquitetura independente de backend e Capability Report.
- [x] Definir benchmark e critérios de promoção.
- [ ] Revisão adversarial dos contratos e limites numéricos.

Gate: cada regra tem proprietário arquitetural, evidência exigida e critério de teste; nenhuma regra presume acesso interno ao provedor.

## Fase 1 — Baseline e instrumentação
- [ ] Selecionar tarefas e snapshots reproduzíveis.
- [ ] Instrumentar tempo de inspeção, montagem de contexto, TTFT observável, intervalo entre tokens, chamadas, latência de ferramentas e tempo total.
- [ ] Registrar tokens/custos somente quando informados pelo backend.
- [ ] Em inferência local, medir CPU, RAM, GPU, VRAM, energia e temperatura com ferramentas identificadas.
- [ ] Separar cold start, cache frio e cache aquecido.

Gate: baseline pode ser reproduzido e os campos desconhecidos estão explicitamente marcados.

## Fase 2 — Contexto e reutilização
- [ ] Integrar ContextBundle ao Context Engine e à política FCI/Retrieval.
- [ ] Implementar estimativa de orçamento por tokenizer/backend quando disponível.
- [ ] Implementar cache de aplicação com chave e invalidação por snapshot/hash/versão.
- [ ] Conectar telemetria de prompt cache somente em APIs que a exponham.
- [ ] Testar compactação, mudança de branch, conflito e isolamento entre workspaces.

Gate: zero reutilização de conteúdo obsoleto ou entre escopos não autorizados; nenhuma omissão/truncamento silencioso.

## Fase 3 — Orquestração e agenda
- [ ] Integrar TaskGraph ao scheduler.
- [ ] Agrupar consultas independentes e serializar dependências.
- [ ] Adicionar limites de concorrência, backpressure, timeout, cancelamento e idempotência.
- [ ] Instrumentar retries e detectar chamadas repetidas sem progresso.
- [ ] Testar falhas parciais, encerramento abrupto e retomada.

Gate: não há corrida de escrita ou execução duplicada; cancelamento e retomada têm evidência.

## Fase 4 — Manipulação inteligente de código
- [ ] Implementar schema tipado de PatchProposal e PatchApplyReceipt.
- [ ] Implementar preview de diff e validação de snapshot/hash/path.
- [ ] Aplicar mudanças em workspace isolado, com rollback.
- [ ] Implementar locks por arquivo e detecção de edição concorrente.
- [ ] Integrar AIVP e verificador independente.
- [ ] Validar preservação de codificação, finais de linha, permissões e arquivos não relacionados.

Gate: nenhuma mutação sem autorização, precondições, checkpoint e recibo; regressões preservadas.

## Fase 5 — Adaptadores de navegador e API
- [ ] Estender Capability Report para cada plataforma alvo.
- [ ] Implementar somente as operações permitidas pelo contrato da plataforma.
- [ ] Testar streaming, estado de geração, descoberta/retorno de ferramentas e cancelamento onde suportados.
- [ ] Detectar quebra de DOM/versão e desativar o adaptador com segurança.
- [ ] Não anunciar controle de KV cache, batching ou speculative decoding em interfaces web de terceiros.
- [ ] Manter integração manual/degradada quando não houver canal estável e autorizado.

Gate: matriz pública por plataforma/versão, com estados testado, experimental, incompatível ou desconhecido; sem injeção em estado incerto.

## Fase 6 — Inferência local adaptativa
- [ ] Comparar motores e versões em hardware declarado.
- [ ] Implementar monitoramento e reserva de recursos.
- [ ] Implementar scheduler e descarregamento com histerese.
- [ ] Testar cache KV, offloading, quantização, batching, prefill e speculative decoding individualmente.
- [ ] Selecionar configurações por perfil de carga e não apenas por tamanho do modelo.

Gate: melhora reproduzível de latência, throughput ou memória sem regressão inaceitável de qualidade/estabilidade.

## Fase 7 — Promoção e manutenção
- [ ] Executar benchmark de ablação com repetições.
- [ ] Publicar configuração, hardware, modelo, adapter, versões e resultados.
- [ ] Auditar segurança, privacidade, custos e regressões.
- [ ] Promover somente capacidades que cumpram os critérios de aceitação.
- [ ] Definir monitoramento de regressão por atualização de navegador, API ou motor.

Gate final: tarefa aceita pelo verificador independente, benefício medido, não regressão e documentação consolidada.

## Critério global de conclusão

A linha não será considerada implementada porque os documentos foram publicados. Ela só poderá ser promovida quando as fases aplicáveis possuírem código, testes, evidências reproduzíveis, integração e limitações documentadas. A especificação atual não altera o desempenho interno do ChatGPT no navegador.
