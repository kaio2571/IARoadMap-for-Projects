# Arquitetura do Catálogo de Agent Skills

**Versão:** 0.1.0 · **Status:** catálogo e fachada de preparação experimental; integração de produção pendente.

## Responsabilidades
| Elemento | Função |
|---|---|
| Modelo | Capacidades inferenciais e modalidades suportadas. |
| Skill | Procedimento contextual para uma tarefa. |
| Domain Profile | Conhecimento, vocabulário e riscos de um domínio. |
| DISS | Resolve domínios e orienta recuperação. |
| Host/runtime | Ferramentas, permissões, recursos e execução. |
| Policy/AIVP/Gates | Autoridade, segurança e verificação. |

Skills são workflows reutilizáveis, não modelos, fine-tunes, agentes autônomos ou permissões. A coleção não funde pesos nem garante aumento de capacidade.

## Formato
Local: `.agents/skills/<name>/SKILL.md`; frontmatter mínimo `name` e `description`; metadados IA Roadmap em `registry.json`. Formato aberto Agent Skills. Codex reconhece `.agents/skills`; outros runtimes exigem adaptadores próprios. Não declarar compatibilidade universal.
- https://agentskills.io/specification
- https://learn.chatgpt.com/docs/build-skills
- https://github.com/openai/skills/blob/main/skills/.system/skill-creator/SKILL.md

## Manifesto e seleção
Manifesto registra domínios DISS, tags, modalidades, capacidades de modelo/host, risco, revisão humana e SHA-256. Capacidades do host são metadados, não permissões. Descoberta progressiva: manifesto → DISS → filtro por domínio/tag/capacidade → carregar menor conjunto suficiente → verificar hashes → omitir skills inteiras quando exceder orçamento. Quatro skills é limite inicial recomendado.

O protótipo é determinístico; não há embeddings, classificador semântico nem confiança calibrada. `NEEDS_CLARIFICATION`, `OUT_OF_TAXONOMY` e `BLOCKED_POLICY` bloqueiam ativação automática; `PROVISIONAL` exige opt-in.

## Segurança
Instruções superiores, AGENTS.md, permissões do host e aprovações prevalecem. Conteúdo externo é dado não confiável. Skills não autorizam deploy, publicação, merge, gasto, exclusão ou atuação física. Conteúdos de saúde, direito, finanças e controle industrial não substituem profissionais habilitados.

## Implementação experimental
`experiments/prototypes/agent_skills_registry.py` valida manifesto, domínio, caminhos, frontmatter, seções, hashes e diretórios. `agent_skills_runtime.py` conecta experimentalmente DISS, Domain Context Builder, registry de skills e Task Planner, com filtro de capacidades, orçamento e associação de skills a pacotes. Não invoca modelos/ferramentas, não despacha trabalho e mantém `may_execute=false`. Consulte `architecture/agent-skills-runtime-integration.md`.

## Gates de promoção
- [ ] Revisão independente por especialistas, sobretudo riscos altos/críticos.
- [ ] Benchmark de ativação positiva/negativa em português e inglês.
- [ ] Testes adversariais de injection, ambiguidade e OOD.
- [ ] Integração com DISS, Context Engine, Task Planner e Verification Engine.
- [ ] Verificação real de capacidades do modelo/host e orçamento.
- [ ] Métrica de benefício, custo, redundância e regressões.
- [ ] Política de licença antes da redistribuição externa.

A existência do catálogo e CI verde comprovam apenas integridade estrutural e testes executados.
