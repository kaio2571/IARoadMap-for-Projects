# Roadmap — Engenharia backend

**Status em 2026-12-12:** pesquisa e proposta documental adicionadas; implementação de gates e validação operacional ainda pendentes.

## Objetivo

Organizar a evolução da qualidade backend em torno de contratos, segurança, integridade de dados, resiliência, observabilidade, performance e recuperação. O roadmap complementa AIVP, Norma de Eficiência de Geração, Manipulação Inteligente de Código e os ADRs específicos de segurança/sandbox.

Não presume arquitetura de microserviços, linguagem, framework, banco ou orquestrador. Cada decisão técnica precisa de requisitos, threat model, perfil de carga e evidência.

## Princípios

- Autorização é verificada no servidor, no escopo do recurso e da operação.
- Input validation não substitui autenticação, autorização, parameterization ou output encoding.
- Falhas de rede, duplicidade, concorrência e indisponibilidade são estados normais a tratar.
- Persistência deve proteger invariantes mesmo quando caminhos de aplicação falham.
- Observabilidade deve apoiar diagnóstico sem coletar segredos ou dados sensíveis desnecessários.
- Um mecanismo não é considerado implementado por estar especificado ou citado.

## Fase 0 — Pesquisa e contratos de engenharia

**Estado:** concluída documentalmente em 2026-12-12; padrões ainda propostos.

- [x] Pesquisar padrões OWASP ASVS 5.0.0 e API Security Top 10 2023.
- [x] Pesquisar validação de entrada, logging, REST Security e RFC 9457.
- [x] Pesquisar OpenTelemetry, SRE/SLI/SLO e error budget.
- [x] Pesquisar config, backing services e disposability do Twelve-Factor.
- [x] Criar [Padrão de engenharia backend](../architecture/backend-engineering-standard.md).
- [x] Criar registro de fontes, síntese e limitações.
- [ ] Revisar o padrão por domínio e registrar uma decisão arquitetural antes de torná-lo obrigatório.

## Fase 1 — Contratos API e validação

**Estado:** pendente de implementação transversal.

- [ ] Criar exemplos OpenAPI ou contratos equivalentes para APIs reais do projeto.
- [ ] Validar request/response, content type, limite de payload, paginação e versionamento.
- [ ] Padronizar erros por RFC 9457 quando HTTP for usado.
- [ ] Implementar validação sintática e semântica server-side.
- [ ] Cobrir campos extras, limites, objetos aninhados e transições de workflow com testes negativos.
- [ ] Criar testes de compatibilidade de consumidores.

**Gate:** clientes não conseguem contornar validação ou sequência de negócio alterando somente a interface; contratos permanecem verificáveis por CI.

## Fase 2 — Identidade, autorização e abuso

**Estado:** pesquisa documentada; mapeamento para o threat model de cada serviço pendente.

- [ ] Mapear requisitos aplicáveis do OWASP ASVS por sistema e nível de risco.
- [ ] Mapear riscos OWASP API1–API10 por endpoint.
- [ ] Testar autorização por objeto, propriedade, função e tenant.
- [ ] Revisar autenticação, sessões, revogação, rotação e permissões de serviço.
- [ ] Aplicar quotas, rate limits, limites de concorrência e payload.
- [ ] Revisar SSRF, CORS, configuração, inventário e consumo inseguro de dependências externas.
- [ ] Definir armazenamento e rotação de segredos; impedir exposição em logs e artefatos.

**Gate:** teste negativo comprova que um principal não acessa objetos, campos ou operações fora do seu escopo; limites de recursos e respostas de erro estão documentados.

## Fase 3 — Integridade de dados e migrações

**Estado:** pendente de padronização por engine.

- [ ] Documentar ownership e invariantes dos dados.
- [ ] Mapear transações, isolamento, constraints e concorrência para o engine escolhido.
- [ ] Criar migrações versionadas, testadas em upgrade e rollback/forward-fix.
- [ ] Testar requests concorrentes, duplicidade, deadlocks e serialization failures.
- [ ] Verificar planos de execução e índices com dados representativos.
- [ ] Definir backup, retenção, restore e reconciliação.

**Gate:** falhas/retries não criam duplicidade, corrupção ou estados inconsistentes; migrações e restauração são testadas.

## Fase 4 — Resiliência, integração e jobs

**Estado:** pendente de implementação e benchmark.

- [ ] Adicionar deadlines e timeouts explícitos por dependência.
- [ ] Definir retries apenas para erros transitórios, com backoff exponencial, jitter e limite total.
- [ ] Garantir idempotência/deduplicação para operações com side effects.
- [ ] Definir política de cache, invalidação e isolamento por tenant.
- [ ] Para jobs duráveis, implementar estado, deduplicação, retry, cancelamento e fluxo de mensagens não processáveis.
- [ ] Avaliar backpressure, bulkheads e circuit breakers conforme o perfil de falha.
- [ ] Testar desligamento gracioso e interrupção de dependências.

**Gate:** cenários de timeout, retry, duplicidade, indisponibilidade e shutdown preservam invariantes e deixam estado observável.

## Fase 5 — Observabilidade e operação

**Estado:** pesquisa documentada; instrumentação por serviço pendente.

- [ ] Mapear traces, métricas e logs em convenções OpenTelemetry quando apropriado.
- [ ] Propagar contexto/correlation IDs sem colocar dados pessoais em baggage ou labels de alta cardinalidade.
- [ ] Definir SLI/SLO somente para serviços com criticidade e baseline definidos.
- [ ] Criar dashboards e alertas para latência, erro, saturação, filas e dependências.
- [ ] Definir runbooks, ownership, incidentes, postmortems e rollback.
- [ ] Redigir segredos, tokens e dados sensíveis de logs, traces e spans.

**Gate:** uma falha reproduzível pode ser rastreada entre serviços sem coletar conteúdo sensível indevido; alertas representam impacto ao usuário.

## Fase 6 — Performance, capacidade e segurança contínua

**Estado:** pendente.

- [ ] Criar baseline por endpoint e classe de carga (p50/p95/p99, throughput, recursos e custo).
- [ ] Medir banco, fila, rede, pool, cache e dependências por estágio.
- [ ] Rodar carga, soak, stress e fault injection com limites explícitos.
- [ ] Executar análise de dependências, secrets, SAST/DAST e revisão de autorização.
- [ ] Definir budgets por serviço sem copiar números de outros produtos.
- [ ] Revalidar performance e segurança após mudanças arquiteturais.

**Gate:** desempenho e capacidade são declarados para perfil e ambiente específicos; ausência de teste é NOT_RUN, não PASS.

## Gate de conclusão backend

- [ ] Contrato e schema atualizados;
- [ ] validação server-side e autorização testadas;
- [ ] falhas, concorrência, timeout e idempotência testados conforme escopo;
- [ ] persistência, migração e recuperação verificadas;
- [ ] logs/telemetria respeitam privacidade e cardinalidade;
- [ ] testes de contrato, integração e segurança executados;
- [ ] métricas e baseline identificam a configuração testada;
- [ ] rollback/recuperação e limitações registrados.

## Métricas recomendadas

- taxa de sucesso de operações por endpoint;
- latência p50/p95/p99 e throughput por classe de carga;
- erros por tipo, dependência e versão;
- saturação de CPU, memória, conexões, threads, fila e I/O;
- taxa de retry, duplicidade e operações idempotentes;
- lock wait, deadlocks e serialization retries;
- idade/atraso de fila e taxa de DLQ;
- SLO/error budget quando definido;
- falhas de autorização detectadas em testes;
- tempo de recuperação, restore e rollback.

## Dependências

- [Padrão de engenharia backend](../architecture/backend-engineering-standard.md)
- [AIVP](../architecture/artifact-intelligence-verification-protocol.md)
- [Norma de Manipulação Inteligente de Código](../architecture/intelligent-code-manipulation.md)
- [Norma de Eficiência de Geração](../architecture/generation-efficiency-standard.md)
- [Threat Model Browser–Repository Bridge](../architecture/threat-model-browser-repository-bridge.md)
- [ADR-0003 — Gate de segurança read-only](../decisions/ADR-0003-readonly-security-gate.md)
- [ADR-0004 — Backend Linux em camadas](../decisions/ADR-0004-linux-sandbox-backend.md)
- [Registro de pesquisa frontend/backend](../research/frontend-backend-engineering-practices-2026-12-12.md)

