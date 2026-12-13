# Integração experimental do runtime de Agent Skills

**Versão:** 0.1.0  
**Estado:** fachada experimental conectada aos protótipos DISS, Domain Context Builder e Task Planner; integração de produção pendente.

## Objetivo

Ligar o catálogo de 50 Agent Skills a uma preparação de tarefa rastreável, sem confundir conhecimento de domínio, procedimento de skill, capacidades de modelo/host, planejamento ou autorização.

## Fluxo integrado

1. **Entrada:** tarefa, workspace/snapshot, janela de contexto, reserva de saída, orçamento de skills e capacidades explicitamente reportadas pelo chamador.
2. **DISS:** DomainResolver resolve intenção e domínios. NEEDS_CLARIFICATION, OUT_OF_TAXONOMY e BLOCKED_POLICY bloqueiam ativação; PROVISIONAL exige opt-in.
3. **Context Engine experimental:** DomainContextBuilder produz DomainContextBundle, com versões de taxonomia/perfis, hashes e revisões de fontes, exclusões, incertezas, validade e orçamento.
4. **Skills:** AgentSkillRegistry descobre metadados por domínio/tag/capacidade do modelo. A fachada filtra também capacidades requeridas do host; carrega somente corpos selecionados e verifica SHA-256, caminho, UTF-8, frontmatter e seções.
5. **Orçamento:** a reserva é aplicada antes da montagem. O orçamento de skills é separado do orçamento do Domain Context. O texto final serializado é medido novamente; em excesso, arquivos de skill inteiros são removidos, nunca truncados.
6. **Task Planner:** com PlanRequest estruturado opcional, a fachada fornece a resolução e o bundle efetivos ao InterdisciplinaryPlanner. Requisitos, pacotes, contratos, conflitos e critérios continuam sendo entrada estruturada do chamador. Skills são associadas aos pacotes por interseção explícita de domínio.
7. **Saída:** resolução, bundles, TaskGraph proposto, associações de skills, digest, estimativa, exclusões, bloqueios e limitações. may_execute permanece false.

## Entrada obrigatória

AgentSkillsRuntime.prepare exige:
- tarefa não vazia;
- workspace_id e snapshot_id;
- janela, tokens reservados e orçamento não negativo para skills;
- capacidades do modelo e host reportadas explicitamente;
- opt-in explícito para resolução PROVISIONAL.

PlanRequest é opcional. Quando fornecido, task e task_id devem corresponder à preparação. A fachada não inventa requisitos, pacotes ou critérios de aceitação.

## Limites de autoridade

- Skill é orientação de workflow em contexto de nível usuário, não instrução system/developer, política, autoridade, permissão, credencial ou chamada de ferramenta.
- required_host_capabilities filtra compatibilidade declarada; não concede acesso. O host deve autorizar cada operação em seu próprio Policy Gate.
- Hashes confirmam integridade local contra o manifesto, não autenticidade do publicador nem aprovação de trust store.
- Conteúdo de skill e perfil permanece dado de referência não confiável.
- Risco high/critical ou human_review_required propaga requires_human_review.
- A fachada não executa modelo, agente, comando, ferramenta, patch, commit, deploy ou merge.

## Critérios de aceitação e testes

- Seleção determinística por domínio/tag e capacidades declaradas.
- Estados DISS bloqueados e opt-in para PROVISIONAL.
- Hash verificado antes da inclusão dos corpos.
- Omissão integral de skills quando orçamento excede.
- Identidades de tarefa/workspace/snapshot/taxonomia consistentes no Task Planner.
- Associação de skills aos work packages sem ativar delegação.
- may_execute=false em todas as respostas.

Executar a partir da raiz do repositório:

    python experiments/prototypes/agent_skills_runtime.py --self-check

Executar a partir de experiments/prototypes:

    python -m unittest -v test_agent_skills_runtime

## Limitações atuais

- Protótipos locais e registro JSON, não runtime de produção.
- Capacidades e IDs de snapshot são declarados pelo chamador; não há atestação do adaptador nem inspeção de checkout vivo nesta fachada.
- O estimador padrão UTF-8/4 é heurístico; produção deve injetar tokenizer específico do backend.
- A seleção é determinística e lexical, sem embeddings ou benchmark independente de ativação.
- TaskGraph é proposta não executável; não há dispatch, execução, cancelamento operacional ou retomada neste módulo.
- Verification Engine, Policy Gate integrado, execução real por modelo/host, revisão especializada, benchmark de benefício e governança de licença permanecem gates pendentes.
- A licença do repositório continua não declarada; este documento não atribui licença ao projeto.

A integração experimental não promove a coleção a produção nem comprova compatibilidade universal com runtimes de terceiros.
