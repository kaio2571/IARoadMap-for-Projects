# ADR-0010 — Arquitetura Losango de Agentes e cinco gates internos

- **Status:** Aceito para protótipo experimental; integração de produção pendente
- **Data:** 2026-12-13
- **Área:** Orquestração multiagente do IA Local
- **Relacionados:** ADR-0003, ADR-0007, contratos do núcleo, AIVP, Generation Efficiency e Inference Runtime

## Contexto

O IA Local precisa transformar uma solicitação concentrada em investigação e execução paralelas, preservar divergências úteis, consolidar resultados e produzir uma entrega única verificável.

A proposta também define cinco agentes internos de revisão usados para construir e revisar essa arquitetura: Segurança, Viabilidade, Desempenho, Qualidade e Refinamento. Eles são diferentes dos workers operacionais que o TaskGraph poderá despachar.

O protótipo determinístico foi implementado em `experiments/prototypes/diamond_orchestrator.py` e integrado ao contrato do TaskGraph e ao ExecutionLedger opcional. A implementação valida WorkerResult, confronta afirmações, registra conflitos e decisões, gera pacotes dos cinco gates, valida GateReport e compõe DeliveryManifest somente após revisão independente. Não chama modelo, não despacha workers e não executa ações.

O estado atual do IA Roadmap exige cautela: o TaskGraph interdisciplinar é uma proposta não executável; a fachada Agent Skills não chama modelos nem executa ações; e os contratos de eficiência/inference runtime ainda requerem integração e benchmark. Portanto, a primeira entrega é uma especificação arquitetural, não uma promessa de runtime.

## Decisão proposta

Adotar a Arquitetura Losango de Agentes como modelo-alvo, com os seguintes princípios:

1. **Entrada única e rastreável:** solicitação original, requisitos, restrições, critérios e snapshot identificados.
2. **Divergência por dependência:** expansão em work packages independentes; a quantidade de workers é variável, não uma quota.
3. **Fonte compartilhada, contexto separado:** agentes consultam snapshots, memória e evidências comuns por referências, mantendo contexto próprio e escopo mínimo.
4. **Confrontação explícita:** deduplicar, comparar e preservar contradições; quantidade de votos não determina verdade.
5. **Convergência auditável:** sintetizar solução com cobertura de requisitos, decisões, alternativas, riscos e pendências.
6. **Refinamento em loop controlado:** `Continue`, `Replan`, `Block` ou `Complete`, sempre com progresso verificável.
7. **Cinco gates transversais:** Security, Feasibility, Performance, Quality e Refinement analisam marcos e relatam evidências separadamente.
8. **Autorização independente:** nenhum agente ou relatório concede permissões; Policy Gate e autoridade humana permanecem separados.
9. **Verificação independente:** implementador não aprova a própria entrega.
10. **Escalonamento por medição:** concorrência de inferência e ferramentas é limitada pelo consumo e pelos benchmarks observados, não por uma contagem fixa de agentes.

## Alternativas consideradas

### Um único agente com um prompt longo
Rejeitada como arquitetura principal: mistura planejamento, exploração, execução e verificação num único contexto, reduz isolamento de responsabilidades e dificulta rastrear divergências.

### Vários agentes em conversa livre sem contratos
Rejeitada: pode gerar mensagens redundantes, ciclos de discussão, contradições invisíveis, contexto excessivo e efeitos concorrentes sem rastreabilidade.

### Um agente por domínio ou um número fixo de dez workers
Rejeitada como padrão: domínio e quantidade não provam independência, benefício ou fronteira de trabalho. A delegação precisa satisfazer os critérios do ADR-0007.

### Cinco gates aprovados por votação
Rejeitada: segurança, viabilidade, desempenho, qualidade e refinamento são critérios distintos. Uma maioria não pode anular uma falha material de segurança ou evidência ausente.

### Cinco modelos/provedores diferentes obrigatórios
Adiada: a independência de revisão deve ser avaliada por diversidade real de sessão, modelo, método e evidência. Exigir cinco modelos diferentes aumentaria custo e complexidade sem benefício demonstrado. Os perfis podem ser executados sequencialmente num modelo comum na fase inicial, com a limitação de independência declarada.

## Consequências

### Positivas esperadas
- maior cobertura de alternativas e riscos;
- rastreabilidade da divergência até a decisão final;
- separação entre agentes de execução e agentes de revisão;
- uso compartilhado de conhecimento sem fundir contextos;
- adaptação de concorrência ao hardware;
- entrega verificável e recuperável.

### Custos e riscos
- overhead de coordenação, armazenamento, contexto e validação;
- necessidade de schemas versionados e controlador de estados;
- possíveis falsos positivos/negativos nos agentes de gate;
- risco de ancoragem entre revisores, mitigado por revisão inicial independente;
- dependência de Policy Gate, sandbox e verificador confiável;
- necessidade de benchmarks reais para provar benefício líquido.

## Gates de promoção

A proposta não deve ser tratada como implementação. A promoção para protótipo exige os critérios da arquitetura: TaskGraph consistente, perfis e schemas de gate, threat model, inventário de capacidades, baseline de desempenho, matriz de testes, evidência de preservação de requisitos, proveniência e revisão humana.

A promoção para execução real exige, adicionalmente, integração validada com scheduler, adaptadores, Policy Gate, workspace isolado, recibos, AIVP, cancelamento, retomada, observabilidade e testes adversariais.

## Limites de autoridade

- Gate Agent emite análise estruturada; não autoriza ferramenta.
- Refinement Gate não pode sobrepor FAIL de outro gate.
- Convergence Engine não arbitra conflitos que exigem decisão humana.
- TaskGraph candidato não despacha nem concede permissão.
- Apenas o verificador independente emite veredicto técnico de aceitação.
- Publicação, merge, deploy e operações destrutivas permanecem sob autorização apropriada.

## Estado

Esta ADR aprova somente o protótipo determinístico descrito e testado. Nenhum runtime de modelos, agente autônomo independente, dispatch, concorrência de inferência, sandbox ou verificador de produção é declarado implementado por esta decisão.
