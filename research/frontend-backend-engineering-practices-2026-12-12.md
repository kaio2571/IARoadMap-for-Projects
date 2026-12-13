# Pesquisa — boas práticas de engenharia frontend e backend

**Data de consolidação:** 2026-12-12  
**Escopo:** práticas de programação e validação para frontend web e serviços backend/API.  
**Natureza:** pesquisa técnica e síntese para revisão arquitetural; não é certificação nem aprovação automática de políticas.

## 1. Resumo executivo

A pesquisa foi organizada em dois conjuntos complementares:

- **Frontend:** estrutura modular por capacidade do produto, contratos nas fronteiras, estado classificado por origem, semântica HTML, WCAG 2.2, comportamento assíncrono robusto, Core Web Vitals, CSP, redução de XSS e testes em camadas.
- **Backend:** fronteiras de domínio e API, validação server-side, autorização por objeto/propriedade/função, limites contra abuso, idempotência e retries limitados, transações, migrações seguras, workers duráveis, observabilidade e SLO proporcionais à criticidade.

A conclusão principal é não adotar uma stack universal nem tornar toda aplicação distribuída. Regras externas (W3C, OWASP, IETF e documentação oficial) sustentam controles específicos. A organização de módulos, gates internos, anti-padrões e roteiro de adoção é uma síntese proposta para o IA Roadmap.

## 2. Fontes e cobertura

| Domínio | Fonte primária | Informação sustentada | Limite da fonte |
|---|---|---|---|
| Acessibilidade | [W3C WCAG 2.2](https://www.w3.org/TR/WCAG/) | Critérios testáveis para conteúdo acessível; Recommendation W3C de 12/12/2024 | Não substitui teste em tecnologia específica nem cobre toda necessidade individual |
| Formulários | [W3C WAI — Labeling Controls](https://www.w3.org/WAI/tutorials/forms/labels/) | Associação de labels, instruções e finalidade de controles | Tutorial não certifica todo formulário ou aplicação |
| Performance web | [web.dev — Core Web Vitals](https://web.dev/articles/vitals) | Alvos LCP ≤2,5 s, INP ≤200 ms e CLS ≤0,1; avaliação no p75 para boa experiência | Valores são referência de experiência, não SLA universal; métricas evoluem |
| Segurança frontend | [MDN — CSP implementation](https://developer.mozilla.org/en-US/docs/Web/Security/Practical_implementation_guides/CSP) | CSP estrita com nonce/hash, evitar inline/eval, testar Report-Only e restringir embeds/base URI | Implementação depende de controle dos headers/servidor e compatibilidade do site |
| AppSec web | [OWASP ASVS 5.0.0](https://asvs.owasp.org/) | Framework de requisitos para projetar, desenvolver e testar aplicações e serviços web; 5.0.0 estável | Selecionar requisitos aplicáveis; referência não equivale a conformidade |
| Segurança de APIs | [OWASP API Security Top 10 2023](https://owasp.org/www-project-api-security/) | Riscos de autorização por objeto/propriedade/função, autenticação, consumo de recursos, SSRF, configuração, inventário e consumo inseguro de APIs | Documento de conscientização e risco, não substitui análise do sistema |
| Segurança REST | [OWASP REST Security Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/REST_Security_Cheat_Sheet.html) | Validação de entradas, content types, estados de workflow, respostas de erro e audit logs | Recomendações precisam ser adaptadas ao contrato da API |
| Validação | [OWASP Input Validation Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Input_Validation_Cheat_Sheet.html) | Validação sintática e semântica, limites, allowlist e validação no servidor | Validação não substitui autorização, encoding ou parameterization |
| Erros HTTP | [IETF RFC 9457](https://www.rfc-editor.org/rfc/rfc9457) | Formato padronizado de Problem Details para erros de APIs HTTP | Aplicar onde HTTP/JSON for o contrato adequado |
| Observabilidade | [OpenTelemetry — Signals](https://opentelemetry.io/docs/concepts/signals/) | Traces, metrics, logs e baggage como sinais distintos | Suporte e semântica dependem de SDK, instrumentação e backend |
| Operação | [Google SRE Workbook — Monitoring](https://sre.google/workbook/monitoring/) | Métricas úteis para diagnosticar impacto e causa; relação entre SLI/SLO | Política de SLO precisa refletir o serviço e seu público |
| Confiabilidade | [Google SRE — Error Budget Policy](https://sre.google/workbook/error-budget-policy/) | Error budget como mecanismo para equilibrar mudança e confiabilidade | Política organizacional não deve ser copiada sem autoridade e contexto |
| Configuração | [Twelve-Factor — Config](https://12factor.net/config) | Separar configuração variável por deploy do código e proteger segredos | O mecanismo concreto pode ser env vars, secret manager ou outro contrato |
| Dependências | [Twelve-Factor — Backing Services](https://12factor.net/backing-services) | Tratar serviços externos e armazenamentos como recursos conectados/substituíveis | Não obriga uso de serviços externos nem microserviços |
| Ciclo de vida | [Twelve-Factor — Disposability](https://12factor.net/disposability) | Processos iniciam rapidamente e encerram com graceful shutdown | Requisitos operacionais variam com runtime e plataforma |
| Persistência | [PostgreSQL — Transaction Isolation](https://www.postgresql.org/docs/current/transaction-iso.html) | Semântica de isolamento e anomalias em PostgreSQL | Não extrapolar detalhes de PostgreSQL para outros engines |
| Retentativas | [Google Cloud — Retry strategy](https://docs.cloud.google.com/gemini/platform/models/retry-strategy) | Backoff exponencial, jitter, limites, códigos transitórios e idempotência | Exemplos referem-se a SDKs/serviços Google; usar como evidência do padrão, não copiar parâmetros cegamente |
| Logs | [OWASP Logging Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html) | Excluir, mascarar ou proteger tokens, passwords, PII, campos sensíveis e outros segredos | Regras legais/consentimento e retenção dependem da jurisdição/produto |

## 3. Síntese frontend

### Práticas prioritárias

1. **Arquitetura por capacidade:** separar UI, domínio, acesso a dados e adaptadores sem criar abstrações sem uso.
2. **Contratos runtime:** validar payloads externos mesmo em projetos com TypeScript.
3. **Estado explícito:** distinguir estado da URL, dados remotos, preferências, formulário e estado efêmero.
4. **HTML semântico:** controles nativos, labels associados, nomes acessíveis, foco e teclado.
5. **Acessibilidade contínua:** WCAG 2.2 AA como alvo de avaliação; automação combinada com revisão humana.
6. **Performance medida:** Core Web Vitals em p75 e baseline por dispositivo; lazy load, divisão de código e imagens responsivas somente conforme a rota crítica.
7. **Segurança DOM:** reduzir sinks HTML, usar CSP estrita e não confiar em validação client-side.
8. **Testes por risco:** unitário, componente, integração, E2E browser, acessibilidade e visual.

### Pontos que não devem virar regra universal

- Framework e biblioteca de estado.
- SPA versus MPA.
- SSR, SSG ou client rendering.
- Design system compartilhado entre produtos com necessidades distintas.
- Budgets numéricos de bundle, imagem ou JavaScript sem baseline e perfil de usuário.
- Ferramenta única como prova de conformidade WCAG.

## 4. Síntese backend

### Práticas prioritárias

1. **Domínio e contratos:** módulos por capacidade, APIs versionadas e erros padronizados.
2. **Validação completa:** sintaxe, semântica, tamanho e conteúdo, sempre no servidor.
3. **Autorização em cada operação:** objeto, propriedade e função; escopo por usuário/tenant.
4. **Resource controls:** limites de payload, paginação, rate, concorrência e custo.
5. **Resiliência:** timeout, deadline, cancelamento, retries somente transitórios, backoff/jitter e idempotência.
6. **Integridade:** transações curtas, constraints, isolamento adequado e migrações compatíveis.
7. **Assíncrono:** fila durável e consumidores idempotentes quando a tarefa exigir.
8. **Observabilidade:** traces, métricas e logs correlacionados, sem secrets/PII.
9. **Confiabilidade:** SLI/SLO, error budget e recuperação proporcionais à criticidade.
10. **Verificação:** testes de contrato, integração, concorrência, carga, segurança, migração e restore.

### Pontos que não devem virar regra universal

- Microserviços, Kubernetes, event sourcing, CQRS, filas ou cache.
- Banco SQL ou NoSQL por preferência.
- SLO idêntico para todo produto.
- Retries em toda chamada.
- Circuit breaker em fluxo que não tenha dependência ou risco que o justifique.
- Escolher índices sem examinar plano e distribuição de consultas.

## 5. Organização das novas adições

- architecture/frontend-engineering-standard.md: proposta de padrão de programação e validação frontend.
- architecture/backend-engineering-standard.md: proposta de padrão de programação, APIs e operação backend.
- roadmap/web-engineering.md: fase dedicada a práticas de frontend, integrada ao roadmap web existente.
- roadmap/backend-engineering.md: fases de API/segurança, persistência, confiabilidade, observabilidade e validação backend.
- AGENTS.md: roteamento para os novos documentos, sem promovê-los silenciosamente a normas obrigatórias.

## 6. Limitações da pesquisa

- Fontes consultadas representam normas e recomendações amplamente usadas, mas não esgotam todas as stacks, linguagens, setores regulados ou ameaças.
- O Top 10 OWASP de API é a edição 2023 consultada; o ASVS 5.0.0 é a versão estável identificada na pesquisa.
- Os thresholds Core Web Vitals podem evoluir; recalibrar a referência antes de usar em novas decisões.
- Recomendações de PostgreSQL valem para PostgreSQL, não automaticamente para SQLite, MySQL, MariaDB ou bancos distribuídos.
- A aplicação em um projeto real requer threat model, perfil de carga, contratos e benchmark do próprio sistema.
- Os documentos adicionados são propostas e não demonstram que o runtime do IA Roadmap já automatiza esses controles.

## 7. Referências diretas

As URLs, títulos e escopo de cada referência estão relacionados na tabela da seção 2. Data de acesso/consolidação: 2026-12-12.
