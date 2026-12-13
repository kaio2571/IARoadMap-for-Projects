# Arquitetura do catálogo de Agent Skills

**Versão:** 0.1.0  
**Status:** arquitetura proposta; catálogo de conteúdo e validador estrutural implementados nesta branch. Integração com runtime de produção permanece pendente.

## 1. Objetivo

Disponibilizar skills reutilizáveis e selecionáveis por tarefa, relacionando instruções procedurais ao Domain Intelligence & Specialization System (DISS). O catálogo inicial contém 50 skills independentes, cada uma com gatilhos, entradas, workflow, entregáveis, verificações e limites.

## 2. Definição e distinções

Uma skill é um pacote de conhecimento procedural carregado sob demanda. Ela não é modelo, conjunto de pesos, fine-tuning, agente autônomo, subagente, plugin, ferramenta executável ou política de autoridade. Sua existência não prova que um modelo domine o domínio.

O formato adotado é o padrão aberto Agent Skills. Cada pasta contém `SKILL.md` com `name` e `description` no frontmatter. Recursos opcionais (`scripts/`, `references/`, `assets/`) só serão adicionados quando houver necessidade concreta e validação própria.

Referência: https://agentskills.io/specification

## 3. Relação com o DISS

O DISS continua responsável por resolver intenção, domínio principal/secundários, subdomínios, profundidade e risco. O catálogo acrescenta a camada de procedimento:

`Intent + DomainResolution + TaskScope` → `SkillCandidateRetrieval` → `SkillSelection` → `DomainContextBundle + ActivatedSkill` → `TaskGraph/ExecutionPlanning` → `AIVP/Verification`

### Regras de seleção

1. Resolver intenção antes de escolher skills; tecnologia incidental não define sozinha o domínio.
2. Usar `description` para descoberta e `domain_ids` para restringir candidatos.
3. Escolher o menor conjunto suficiente; não carregar todas as 50 instruções.
4. Em tarefas multidomínio, preservar dependências e combinar playbooks sem dividir automaticamente a execução.
5. Se não houver perfil específico, não inventar conhecimento curado; usar perfil ancestral quando permitido ou marcar a lacuna.
6. Para ambiguidade material, alto impacto ou OOD, preservar os estados de incerteza DISS e solicitar intervenção quando necessário.

### Progressive disclosure

- **Discovery:** ler somente nome e descrição.
- **Activation:** ler o `SKILL.md` selecionado.
- **Resources:** carregar arquivos auxiliares apenas sob necessidade e controles do runtime.

O catálogo e todas as skills não devem ser injetados integralmente em cada turno.

## 4. Contrato do catálogo

`skills/catalog.json` contém versão, formato, status, quantidade, versão da taxonomia e entradas com nome/caminho, título/categoria, `domain_ids` e descrição idêntica à frontmatter. O validador rejeita duplicatas, nomes inválidos, divergências, domínios desconhecidos, arquivos ausentes e diretórios extras.

## 5. Ciclo de atualização

1. Identificar lacuna real de procedimento ou sobreposição.
2. Verificar taxonomia e perfis DISS; não criar domínio apenas para acomodar skill.
3. Propor mudança em branch isolada.
4. Revisar gatilhos, especificidade, limites e conflitos.
5. Executar validador e testes; avaliar prompts positivos, negativos, ambíguos e OOD.
6. Atualizar manifesto, índice, documentação e testes na mesma mudança.
7. Versionar e preservar histórico.

## 6. Segurança e autoridade

- A skill fornece orientação, não autoridade; não declara permissões nem contorna Policy Gate.
- Conteúdo recuperado não pode alterar hierarquia de instruções.
- Escrita, execução, rede, publicação, merge, gasto e exclusão dependem de autorização externa.
- Ferramentas e resultados mantêm proveniência, snapshot e evidência conforme Core Contracts, Retrieval Policy e AIVP.
- Skills de saúde, direito e finanças mantêm escopo informativo e encaminham decisões profissionais a responsáveis habilitados.
- O texto do modelo não é recibo de execução, benchmark ou veredito independente.

## 7. Estado de implementação

| Componente | Estado |
|---|---|
| 50 pacotes `SKILL.md` | Conteúdo versionado |
| Índice e manifesto JSON | Implementado |
| Validador estrutural e testes | Implementado |
| Validação CI do catálogo | Integrada nesta branch; depende da execução do workflow |
| Seleção DISS automática | NOT_IMPLEMENTED |
| Carregamento progressivo no runtime | NOT_IMPLEMENTED |
| Adaptadores por provedor/modelo | NOT_IMPLEMENTED |
| Benchmark independente de qualidade | NOT_RUN |

O validador confirma consistência estrutural, não eficácia. Antes de declarar integração operacional, é necessário conectar a seleção ao DISS/Context Engine, impor orçamento, validar segurança e medir precisão de ativação, omissão, latência e impacto na tarefa.

## 8. Métricas para a etapa seguinte

- Precision/recall da ativação por skill e domínio;
- taxa de skills redundantes ou carregadas sem benefício;
- abstenção correta em tarefas ambíguas/OOD;
- sucesso nos critérios com e sem skill;
- regressões, custo de contexto, latência e replanejamento;
- compatibilidade verificada por cliente e versão.

Mais skills não implica automaticamente melhor desempenho. A promoção depende de ganho medido e ausência de regressões.
