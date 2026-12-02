# ADR-0007 — Planejamento interdisciplinar e TaskGraph rastreável

- **Status:** Aceito para protótipo experimental; integração de produção pendente
- **Data:** 2026-12-01
- **Área:** Domain Intelligence & Specialization System (DISS)
- **Decisões relacionadas:** ADR-0006 — Domain Research & Technology Evaluation

## Contexto

As Fases 1–3 produzem uma resolução de domínio, contexto especializado com proveniência e validade, lacunas de pesquisa e avaliações tecnológicas. Ainda faltava converter essas entradas em um plano de trabalho interdisciplinar sem perder requisitos secundários, dependências, conflitos, critérios de verificação e limites de delegação.

Um plano baseado apenas em uma lista de tarefas não garante que requisitos de áreas secundárias cheguem à entrega integrada. Por outro lado, criar um agente ou subtarefa para cada domínio introduz fragmentação, overhead e dependências artificiais.

## Decisão

Implementar um planejador experimental que consome contratos estruturados e gera um TaskGraph acíclico, rastreável e não executável.

1. **Contexto pinado:** exigir DomainResolution e DomainContextBundle coerentes quanto à tarefa, taxonomia, domínios, workspace, snapshot, validade e orçamento.
2. **Requisitos explícitos:** cada requisito recebe um domínio, importância e critérios de aceitação verificáveis. Cada domínio resolvido, inclusive secundário, precisa estar representado.
3. **Work packages coesas:** o chamador propõe pacotes de trabalho. Um pacote pode conter mais de um domínio. Não dividir por rótulo; dividir somente quando a estrutura de dependências/contratos justificar.
4. **DAG:** dependências explícitas e contratos interdisciplinares versionados criam arestas produtor→consumidor. Dependências inexistentes e ciclos são rejeitados.
5. **Verificação em dois níveis:** cada pacote recebe verificação por domínio. Planos multidomínio exigem critérios de integração que cubram todos os requisitos e dependem de todas as verificações disciplinares.
6. **Conflitos explícitos:** conflito sem decisão referenciada bloqueia o plano. O planejador não arbitra conflitos por conta própria.
7. **Delegação condicionada:** apenas sinalizar candidatura quando independência, contexto isolável, contrato, evidências e benefício mensurado superior ao overhead estiverem documentados.
8. **Sem autoridade:** TaskGraph não executa, despacha agentes ou concede autorização. Policy Gate e o runtime permanecem autoridades separadas.

## Alternativas consideradas

### Criar um subagente por domínio
Rejeitada como padrão. A quantidade de rótulos não demonstra independência nem benefício. Pode aumentar latência, consumo de contexto, reconciliação e falhas de interface.

### Delegar decisões de conflito ao modelo planejador
Rejeitada. Preferências, limites de segurança e trade-offs podem exigir decisão do usuário ou de autoridade competente. Decisões devem ser explícitas e referenciadas.

### Gerar tarefas diretamente do texto livre
Adiada. Sem extração semântica validada, o sistema poderia inventar requisitos ou omitir obrigações. A primeira implementação exige RequirementSpec e WorkPackage estruturados; extração automática será um componente separado e avaliado.

### Permitir DAG sem verificação de entrega
Rejeitada. O trabalho de cada disciplina precisa ser verificado e os requisitos precisam ser reconciliados no nível integrado.

## Consequências

### Positivas
- Rastreabilidade de requisitos principais e secundários até a entrega integrada.
- Dependências e interfaces auditáveis e ordenáveis.
- Ciclos e referências inválidas detectados antes da execução.
- Conflitos e incertezas não são escondidos.
- Menos fragmentação artificial e delegação condicionada a benefício.

### Custos e limites
- O chamador precisa fornecer requisitos, pacotes, critérios e conflitos em formato estruturado.
- A qualidade do plano depende da completude e correção dessas entradas.
- O TaskGraph não comprova que tarefas são executáveis nem que critérios estão corretos.
- O protótipo ainda não integra Task Planner, Context Engine, Verification Engine, AIVP ou Policy Gate reais.
- Delegação permanece uma avaliação; não existe despacho de agentes.

## Critérios de validação

- Context bundle expirado, divergente ou fora do orçamento deve bloquear.
- Estados de domínio incertos ou bloqueados não podem ser promovidos silenciosamente.
- Cada domínio resolvido precisa de requisitos explícitos.
- Todo requisito precisa de work package e critério verificável.
- Interface versionada deve criar precedência produtor→consumidor.
- Ciclos e dependências inválidas devem falhar.
- Todo plano multidomínio deve fechar cobertura de requisitos no nível de integração.
- Conflito aberto deve bloquear.
- Pacote multidisciplinar coeso deve continuar unificado.
- Delegação deve falhar fechada sem evidência de benefício líquido.
- Nenhum resultado deve conceder autorização de execução.

## Estado de produção

A decisão e o protótipo não encerram o gate de produção. São necessários integração ao Task Planner e Verification Engine, adapters de proveniência confiáveis, avaliação de planos reais multidomínio, revisão de critérios e teste operacional das fronteiras de autorização.
