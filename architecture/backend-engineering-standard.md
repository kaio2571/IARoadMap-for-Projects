# Padrão de engenharia backend

**Status:** proposta técnica para revisão; ainda não é norma obrigatória autônoma.  
**Versão:** 0.1.0  
**Pesquisa consolidada em:** 2026-12-12  
**Escopo:** serviços HTTP/RPC, APIs, workers, processamento assíncrono, persistência, integrações e backends locais.

## 1. Objetivo e precedência

Estabelecer práticas de programação backend que complementem:

- [Norma de Manipulação Inteligente de Código](intelligent-code-manipulation.md);
- [AIVP](artifact-intelligence-verification-protocol.md);
- [Norma de Eficiência de Geração](generation-efficiency-standard.md);
- [Política de Recuperação e Autoridade de Fontes](retrieval-policy.md);
- [Threat Model Browser–Repository Bridge](threat-model-browser-repository-bridge.md);
- [ADR-0003 — Gate read-only](../decisions/ADR-0003-readonly-security-gate.md) e [ADR-0004 — Backend Linux em camadas](../decisions/ADR-0004-linux-sandbox-backend.md), nos respectivos escopos.

Este padrão não escolhe linguagem, framework HTTP, banco, fila, cache, arquitetura de microserviços nem provedor. A solução deve ser proporcional ao domínio e à carga comprovada. O conteúdo é proposta até revisão e aprovação arquitetural.

## 2. Arquitetura e contratos de serviço

### BE-001 — Modelar domínio e fronteiras

- Organizar módulos por capacidade de negócio, mantendo entidades, regras e invariantes próximas do domínio que as possui.
- Separar interface de transporte (HTTP/RPC/CLI), aplicação/casos de uso, domínio e adaptadores de persistência/serviços externos quando essa separação reduzir acoplamento real.
- Não impor arquitetura em camadas extensa a um serviço trivial; usar a menor estrutura que preserve testabilidade e evolução.
- Definir claramente propriedade de dados e responsabilidade de cada serviço. Evitar dois serviços gravando a mesma entidade sem contrato de consistência.
- Não transformar cada módulo em microserviço por preferência: distribuição adiciona rede, observabilidade, deploy, segurança e falhas parciais; exigir benefício mensurado.

### BE-002 — Contratos de API explícitos e evolutivos

- Definir método, path, autenticação, autorização, request/response, tipos, limites, erros, paginação, ordenação, idempotência e efeitos colaterais.
- Validar media type, tamanho do corpo e schema antes de executar lógica de negócio.
- Usar códigos HTTP coerentes e erros legíveis por máquina. Para APIs HTTP, considerar RFC 9457 (Problem Details) em vez de envelopes ad hoc incompatíveis.
- Versionar mudanças incompatíveis e manter compatibilidade retroativa quando clientes instalados ou integrações não puderem atualizar em conjunto.
- Documentar limites e políticas de rate limit; não expor endpoints administrativos no mesmo nível de exposição das operações comuns sem controle adequado.
- Não revelar stack traces, SQL, paths internos, tokens ou detalhes de infraestrutura em respostas ao cliente.

### BE-003 — Validação de entrada e invariantes

- Validar sintaxe e semântica: tipo, formato, intervalo, tamanho, enum, campos permitidos, relações entre campos e transições de estado.
- Validar no servidor todas as entradas, mesmo que o frontend faça validação equivalente.
- Preferir allowlists de campos/valores e schemas explícitos; rejeitar atributos inesperados quando mass assignment ou atualização parcial puder alterar campos protegidos.
- Aplicar limites antes de ler/parsing de corpos grandes; limitar profundidade de estruturas, quantidade de itens, uploads e custo de operações.
- Não confundir validação com autorização ou sanitização de saída. São controles distintos.
- Usar queries parametrizadas e encoding contextual; nunca montar SQL, comandos de shell ou HTML concatenando entrada não confiável.

## 3. Segurança, identidade e autorização

### BE-004 — Autenticação e autorização em toda operação sensível

- Autenticação identifica o principal; autorização decide se ele pode executar esta ação sobre este recurso e estes campos.
- Verificar autorização no servidor em toda função que acesse dados por ID, operação administrativa ou fluxo sensível.
- Aplicar menor privilégio, deny-by-default e escopo por tenant/conta/recurso.
- Verificar autorização em nível de objeto, propriedade e função; não confiar em IDs recebidos do cliente nem em filtros aplicados apenas pela interface.
- Separar identidade do usuário, identidade do serviço e permissões delegadas.
- Sessões e tokens devem ter emissão, expiração, rotação, revogação, armazenamento e transporte definidos. Segredos não devem ir para logs.
- Alteração de autorização, papel ou escopo deve gerar evento auditável sem registrar credencial.

Referências de risco: [OWASP API Security Top 10 2023](https://owasp.org/www-project-api-security/). Referência de verificação de controles: [OWASP ASVS 5.0.0](https://asvs.owasp.org/). Selecionar requisitos aplicáveis; não alegar conformidade integral pela simples menção ao padrão.

### BE-005 — Limitar abuso e consumo de recursos

- Aplicar rate limits por principal, tenant, endpoint e operação cara, com quotas e concorrência conforme risco e capacidade.
- Limitar tamanho de payload, página, upload, duração, quantidade de jobs, conexões e profundidade de consultas.
- Detectar automação abusiva e fluxos de negócio sensíveis; rate limiting não substitui autorização.
- Proteger contra SSRF, configuração insegura, API inventory ausente e consumo não limitado de serviços de terceiros.
- Responder com códigos de limite apropriados e metadados de retry quando aplicável.

### BE-006 — Segredos, configuração e supply chain

- Separar código de configuração por ambiente/deploy; injetar valores de configuração por mecanismo de ambiente ou secret manager apropriado.
- Não versionar credenciais, arquivos de ambiente reais, tokens ou chaves.
- Tratar bancos, filas, object storage, cache e APIs externas como backing services substituíveis por configuração, não como dependências ocultas no código.
- Fixar dependências, manter lockfiles, revisar dependências transitivas, SBOM/advisories e permissões de build/deploy.
- Aplicar patching, autenticação entre serviços, TLS e rotação de segredo conforme ameaça.
- Não assumir que ambiente privado, rede interna ou serviço de terceiro é confiável por definição.

## 4. Confiabilidade, consistência e processamento

### BE-007 — Timeouts, deadlines e retries

- Definir timeout finito para chamadas de rede, banco, subprocessos e dependências externas.
- Propagar deadline/cancelamento para operações descendentes; não manter recursos ocupados depois que o chamador desistiu.
- Repetir somente erros transitórios identificados e operações seguras para retry.
- Usar backoff exponencial com jitter, número máximo de tentativas e teto de tempo; respeitar Retry-After/quotas quando a API os definir.
- Não repetir automaticamente falhas permanentes (por exemplo, entrada inválida ou autenticação rejeitada).
- Operações não idempotentes exigem chave idempotente, deduplicação ou reconciliação antes de permitir repetição.
- Evitar retries multiplicados em todas as camadas; definir qual camada é responsável e limitar o orçamento total de tentativas.

### BE-008 — Concorrência e tolerância a falhas

- Aplicar limites de concorrência por dependência e por classe de trabalho.
- Usar backpressure para impedir crescimento ilimitado de filas e memória.
- Isolar dependências frágeis com bulkheads e circuit breakers quando o padrão de falha e a topologia justificarem.
- Não transformar ausência de resposta em sucesso vazio; distinguir timeout, indisponibilidade, erro permanente e resposta parcial.
- Aplicar cache com chave, escopo, versão, validade e invalidação explícitos. Cache não concede autorização e não pode servir dados de outro tenant.
- Definir degradação segura e fallback observável; não ocultar que o sistema operou em modo degradado.

### BE-009 — Transações e integridade de dados

- Definir limites de transação ao redor de invariantes de negócio, mantendo transações curtas.
- Usar constraints no banco como defesa final contra estados inválidos: PK, FK, UNIQUE, CHECK e NOT NULL quando apropriados.
- Escolher isolamento e locks de acordo com anomalias que o domínio precisa impedir; testar concorrência, deadlocks, retry de serialization failures e efeitos em throughput.
- Não presumir que uma sequência de writes em serviços distintos é atômica. Para consistência distribuída, declarar estratégia (saga, outbox/inbox, compensação ou reconciliação) e limites.
- Criar migrações versionadas, repetíveis quando possível e compatíveis com deploy incremental; preferir expand/contract para mudanças incompatíveis.
- Backups devem ter política de retenção e testes de restauração; backup não testado não comprova recuperação.

### BE-010 — Banco de dados e consultas

- Medir plano de execução antes de adicionar índices ou reescrever queries.
- Usar parâmetros, paginação estável, projeção mínima e limites de resultados.
- Evitar N+1, scans e ordenações inesperadas em rotas de alto volume; verificar plano, cardinalidade, estatísticas e lock contention.
- Dimensionar pools de conexões e concorrência conforme capacidade real do banco.
- Fazer benchmark com dataset e distribuição representativos. Não usar uma query isolada em tabela vazia como prova de escalabilidade.
- Documentar dependências específicas do engine. Exemplo: comportamento de isolamento e Serializable do PostgreSQL não deve ser assumido idêntico em outro banco.

## 5. Processos, jobs e ciclo de vida

### BE-011 — Workers e processamento assíncrono

- Usar fila durável quando a tarefa precisar sobreviver ao processo, ser desacoplada do request ou ser retomada.
- Projetar consumidores para entrega ao menos uma vez: o handler precisa ser idempotente ou deduplicar por chave.
- Definir retry limitado, backoff, visibilidade/lease, cancelamento, dead-letter ou fluxo equivalente e replay auditável.
- Registrar estado de job e transições; não usar apenas memória do processo como registro durável.
- Separar aceite do job, execução e conclusão; retornar identificador de acompanhamento quando a operação não for síncrona.
- Limitar tamanho da fila, concorrência, payload e duração; proteger contra poison messages.

### BE-012 — Stateless por padrão e shutdown gracioso

- Não depender de memória local para estado durável compartilhado entre instâncias.
- Minimizar tempo de startup e validar dependências críticas antes de declarar readiness.
- Ao receber sinal de encerramento, parar de aceitar novo trabalho, concluir/cancelar trabalho em curso segundo política explícita, liberar recursos e encerrar.
- Manter processos substituíveis e backing services configuráveis.
- Health checks devem distinguir liveness (processo saudável) de readiness (capaz de aceitar trabalho); evitar checks que causem tempestade na dependência.

## 6. Observabilidade, operação e SLO

### BE-013 — Traces, métricas e logs correlacionados

- Usar OpenTelemetry ou instrumentação compatível quando for útil à topologia, com correlação de trace/contexto entre serviços, workers e chamadas externas.
- Separar traces (trajeto de uma operação), métricas (medições agregáveis) e logs (eventos/contexto).
- Definir atributos semânticos, unidades, cardinalidade e retenção. Não criar label por usuário, request ID ou outro valor de cardinalidade ilimitada em métricas.
- Medir latência por estágio, taxa de erro, saturação, filas, conexões, retries, cache hit/miss e dependências.
- Redigir/maskar tokens, senhas, chaves, dados pessoais, corpo integral de request e campos de formulário sensíveis.
- Não logar segredo nem conteúdo sensível apenas para facilitar debugging. Definir acesso, retenção, integridade e exclusão de logs.

### BE-014 — SLI, SLO e resposta a incidentes

- Para serviços persistentes, escolher SLIs que representem o resultado do usuário: disponibilidade, latência, correção, durabilidade ou conclusão de jobs.
- Definir SLO e janela com baseline, volume, classe de operação e exclusões explícitas.
- Usar error budget como mecanismo de decisão sobre velocidade de mudança e trabalho de confiabilidade quando o serviço tiver criticidade e dados suficientes.
- Alertar sobre impacto no usuário e saturação antes de depender exclusivamente de logs.
- Manter runbooks, owner, caminhos de rollback, backups e postmortems sem culpa quando aplicável.
- Não fixar SLO genérico (por exemplo, 99,9%) sem requisito de produto e custo operacional explícitos.

## 7. Testes backend

### BE-015 — Pirâmide e tipos de verificação

1. **Unitários:** regras de domínio, validação e transições determinísticas.
2. **Integração:** banco, fila, cache, storage e serviços reais ou emuladores compatíveis.
3. **Contrato:** request/response, schema, versionamento e consumidores.
4. **End-to-end:** jornadas de negócio através de fronteiras reais.
5. **Concorrência:** transações, idempotência, lock, ordering, duplicidade e race conditions.
6. **Resiliência:** timeout, retry, circuit breaker, queda de dependência, saturação e shutdown.
7. **Carga:** throughput, latência p50/p95/p99, memória, conexões, fila e custo sob perfil declarado.
8. **Segurança:** autenticação, autorização por objeto/propriedade/função, validação, SSRF, resource exhaustion, secrets e configuração.
9. **Recuperação:** backup, restore, reprocessamento, migrações e rollback.

Mocks são úteis para falhas controladas, mas não substituem testes de integração nos contratos críticos. Registrar qual dependência foi simulada e qual foi real.

## 8. Gate de aceitação backend

Uma mudança backend deve trazer evidência proporcional ao risco para:

- [ ] contrato API versionado, schemas e erros consistentes;
- [ ] validação server-side e limites de payload/custo;
- [ ] autenticação e autorização por objeto, propriedade e função;
- [ ] timeout, cancelamento, retry e idempotência conforme operação;
- [ ] transações, constraints e migrações sem corrupção ou incompatibilidade;
- [ ] cache, fila e integração externa com política de consistência e falha;
- [ ] secrets fora do código e logs sem dados sensíveis;
- [ ] observabilidade com fonte, cardinalidade e retenção definidas;
- [ ] testes unitários, integração, contrato, concorrência, resiliência e segurança aplicáveis;
- [ ] plano de rollout, rollback e recuperação quando o estado persistente for afetado.

Não exigir microserviços, fila, cache, tracing distribuído ou SLO para todo backend. A ausência desses mecanismos pode ser a opção correta para uma aplicação pequena; documentar a decisão e adicionar complexidade quando custo/risco justificarem.

## 9. Anti-padrões a evitar

- autorização executada somente no frontend;
- confiar em ID ou campos enviados pelo cliente sem escopo de principal;
- queries montadas por concatenação;
- timeout infinito ou retry ilimitado;
- retry não idempotente sem chave/deduplicação;
- transação longa envolvendo chamada remota;
- compartilhar estado durável apenas na memória de um worker;
- cache compartilhado sem isolamento de tenant;
- logs com tokens, corpos sensíveis ou dados pessoais;
- SLO fixado por convenção sem medir serviço;
- arquitetura de microserviços sem necessidade comprovada;
- declarar backup/restauração, isolamento ou segurança sem teste correspondente.

## 10. Referências técnicas consultadas

Pesquisa consolidada em 2026-12-12. Ver o [registro de pesquisa frontend/backend](../research/frontend-backend-engineering-practices-2026-12-12.md).

- OWASP — [Application Security Verification Standard 5.0.0](https://asvs.owasp.org/).
- OWASP — [API Security Top 10 2023](https://owasp.org/www-project-api-security/).
- OWASP Cheat Sheet Series — [REST Security](https://cheatsheetseries.owasp.org/cheatsheets/REST_Security_Cheat_Sheet.html), [Input Validation](https://cheatsheetseries.owasp.org/cheatsheets/Input_Validation_Cheat_Sheet.html) e [Logging](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html).
- IETF — [RFC 9457: Problem Details for HTTP APIs](https://www.rfc-editor.org/rfc/rfc9457).
- OpenTelemetry — [Signals](https://opentelemetry.io/docs/concepts/signals/).
- Google SRE Workbook — [Monitoring](https://sre.google/workbook/monitoring/) e [Error Budget Policy](https://sre.google/workbook/error-budget-policy/).
- Twelve-Factor App — [Config](https://12factor.net/config), [Backing Services](https://12factor.net/backing-services) e [Disposability](https://12factor.net/disposability).
- PostgreSQL — [Transaction Isolation](https://www.postgresql.org/docs/current/transaction-iso.html).

Essas fontes definem controles e modelos específicos. Os requisitos BE-001–BE-015 são uma síntese de engenharia proposta para o IA Roadmap, com decisões condicionadas ao domínio, stack e medições.
