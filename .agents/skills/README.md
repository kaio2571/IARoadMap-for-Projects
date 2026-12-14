# Catálogo de 53 Agent Skills

**Versão:** 0.1.0 · **Estado:** semente experimental · **Formato:** Agent Skills aberto.

Uma skill descreve um procedimento reutilizável; não é modelo, fine-tune, agente independente ou permissão de ferramenta.

## Responsabilidades
- **Modelo:** capacidades inferenciais e modalidades realmente suportadas.
- **Skill:** workflow e critérios de uma tarefa.
- **Domain Profile:** conhecimento e mapa especializado de domínio.
- **DISS:** resolução multilabel e seleção de contexto.
- **Host/runtime:** ferramentas, permissões, recursos e execução.
- **Policy/AIVP/Gates:** autoridade, segurança e verificação.

## Seleção
Resolver intenção e domínios com DISS, filtrar por domínio/tags/capacidades reais e carregar somente os corpos selecionados, verificando SHA-256. Quatro skills ativas é o limite inicial recomendado, não quota rígida. Quando faltar orçamento, omitir arquivos inteiros, nunca truncar instruções. `NEEDS_CLARIFICATION`, `OUT_OF_TAXONOMY` e `BLOCKED_POLICY` bloqueiam ativação; `PROVISIONAL` exige opt-in. O protótipo é determinístico, sem classificador semântico ou scores calibrados.

## Coleção
### Engenharia de software

- [`requirements-decomposition`](./requirements-decomposition/SKILL.md) — Decomposição de requisitos; domínio(s): software_engineering.
- [`repository-audit`](./repository-audit/SKILL.md) — Auditoria de repositório; domínio(s): software_engineering, cybersecurity.
- [`system-architecture`](./system-architecture/SKILL.md) — Arquitetura de sistemas; domínio(s): software_engineering, backend, frontend, llm_agents.
- [`code-implementation`](./code-implementation/SKILL.md) — Implementação de código; domínio(s): software_engineering, frontend, backend.
- [`code-review`](./code-review/SKILL.md) — Revisão de código; domínio(s): software_engineering, cybersecurity.
- [`root-cause-debugging`](./root-cause-debugging/SKILL.md) — Diagnóstico de causa-raiz; domínio(s): software_engineering, devops.
- [`test-strategy-design`](./test-strategy-design/SKILL.md) — Estratégia de testes; domínio(s): software_engineering.
- [`quality-assurance-validation`](./quality-assurance-validation/SKILL.md) — Garantia de qualidade independente, aceitação e regressões; domínio(s): software_engineering, frontend, backend, databases, devops, llm_agents.
- [`api-contract-design`](./api-contract-design/SKILL.md) — Projeto de contratos de API; domínio(s): backend, software_engineering.
- [`database-design-migrations`](./database-design-migrations/SKILL.md) — Modelagem e migrações de banco; domínio(s): databases, backend.
- [`frontend-engineering`](./frontend-engineering/SKILL.md) — Engenharia frontend; domínio(s): frontend, graphic_design.
- [`backend-engineering`](./backend-engineering/SKILL.md) — Engenharia backend; domínio(s): backend, databases.
- [`ci-cd-diagnostics`](./ci-cd-diagnostics/SKILL.md) — Diagnóstico de CI/CD; domínio(s): devops, software_engineering.
- [`linux-platform-operations`](./linux-platform-operations/SKILL.md) — Operação Linux; domínio(s): devops, hardware_computing.
- [`performance-profiling`](./performance-profiling/SKILL.md) — Perfilamento de desempenho; domínio(s): software_engineering, gpu_compute, hardware_computing.

### IA e modelos

- [`ml-experiment-design`](./ml-experiment-design/SKILL.md) — Desenho de experimentos de ML; domínio(s): machine_learning, mathematics.
- [`dataset-curation`](./dataset-curation/SKILL.md) — Curadoria de datasets; domínio(s): machine_learning, artificial_intelligence.
- [`model-architecture-selection`](./model-architecture-selection/SKILL.md) — Seleção de arquitetura de modelo; domínio(s): machine_learning, artificial_intelligence, hardware_computing.
- [`model-training-optimization`](./model-training-optimization/SKILL.md) — Otimização de treinamento; domínio(s): machine_learning, gpu_compute.
- [`model-fine-tuning`](./model-fine-tuning/SKILL.md) — Adaptação e fine-tuning; domínio(s): machine_learning, artificial_intelligence.
- [`inference-runtime-optimization`](./inference-runtime-optimization/SKILL.md) — Otimização de inferência; domínio(s): artificial_intelligence, gpu_compute, hardware_computing.
- [`model-quantization`](./model-quantization/SKILL.md) — Quantização de modelos; domínio(s): machine_learning, hardware_computing, gpu_compute.
- [`model-evaluation-benchmarking`](./model-evaluation-benchmarking/SKILL.md) — Avaliação e benchmark de modelos; domínio(s): artificial_intelligence, machine_learning, mathematics.
- [`rag-knowledge-engineering`](./rag-knowledge-engineering/SKILL.md) — Engenharia de RAG e conhecimento; domínio(s): llm_agents, databases, artificial_intelligence.
- [`agent-workflow-orchestration`](./agent-workflow-orchestration/SKILL.md) — Orquestração de fluxos de agentes; domínio(s): llm_agents, software_engineering.
- [`prompt-context-engineering`](./prompt-context-engineering/SKILL.md) — Engenharia de prompts e contexto; domínio(s): llm_agents, artificial_intelligence.
- [`multimodal-system-integration`](./multimodal-system-integration/SKILL.md) — Integração de sistemas multimodais; domínio(s): artificial_intelligence, computer_vision, audio_ai.
- [`model-routing-resource-management`](./model-routing-resource-management/SKILL.md) — Roteamento e gestão de recursos; domínio(s): artificial_intelligence, gpu_compute, hardware_computing.

### Multimodal e gráficos

- [`computer-vision-pipeline`](./computer-vision-pipeline/SKILL.md) — Pipeline de visão computacional; domínio(s): computer_vision, artificial_intelligence.
- [`image-generation-control`](./image-generation-control/SKILL.md) — Controle de geração de imagens; domínio(s): computer_vision, computer_graphics, graphic_design.
- [`image-editing-consistency`](./image-editing-consistency/SKILL.md) — Edição consistente de imagens; domínio(s): computer_vision, computer_graphics, graphic_design.
- [`audio-speech-processing`](./audio-speech-processing/SKILL.md) — Processamento de áudio e voz; domínio(s): audio_ai, artificial_intelligence.
- [`video-understanding-production`](./video-understanding-production/SKILL.md) — Compreensão e produção de vídeo; domínio(s): computer_vision, audio_ai, computer_graphics.
- [`three-d-generation-pipeline`](./three-d-generation-pipeline/SKILL.md) — Geração e validação 3D; domínio(s): three_d_generation, computer_graphics.
- [`graphics-rendering-optimization`](./graphics-rendering-optimization/SKILL.md) — Otimização de renderização; domínio(s): computer_graphics, gpu_compute.
- [`visual-experience-polish`](./visual-experience-polish/SKILL.md) — Refinamento visual, responsividade e aproveitamento de interface; domínio(s): frontend, graphic_design, computer_graphics.

### Hardware, ciência e dados

- [`embedded-firmware-engineering`](./embedded-firmware-engineering/SKILL.md) — Engenharia embarcada e firmware; domínio(s): embedded_systems, hardware_computing.
- [`industrial-automation-engineering`](./industrial-automation-engineering/SKILL.md) — Engenharia de automação industrial; domínio(s): industrial_automation, embedded_systems.
- [`data-pipeline-engineering`](./data-pipeline-engineering/SKILL.md) — Engenharia de pipelines de dados; domínio(s): databases, machine_learning, backend.
- [`statistical-analysis`](./statistical-analysis/SKILL.md) — Análise estatística; domínio(s): mathematics, machine_learning, finance_economics.
- [`scientific-literature-review`](./scientific-literature-review/SKILL.md) — Revisão de literatura científica; domínio(s): education, biology_biotech, artificial_intelligence.
- [`mathematical-modeling`](./mathematical-modeling/SKILL.md) — Modelagem matemática; domínio(s): mathematics, mechanical_engineering.
- [`bioinformatics-research`](./bioinformatics-research/SKILL.md) — Pesquisa em bioinformática; domínio(s): biology_biotech, health_sciences, mathematics.
- [`reproducibility-audit`](./reproducibility-audit/SKILL.md) — Auditoria de reprodutibilidade; domínio(s): machine_learning, mathematics, education.

### Segurança e gestão

- [`security-threat-modeling`](./security-threat-modeling/SKILL.md) — Modelagem de ameaças; domínio(s): cybersecurity, software_engineering, law_compliance.
- [`security-assurance-review`](./security-assurance-review/SKILL.md) — Auditoria de controles, riscos e evidências de segurança; domínio(s): cybersecurity, software_engineering, backend, frontend, devops, llm_agents.
- [`privacy-data-governance`](./privacy-data-governance/SKILL.md) — Privacidade e governança de dados; domínio(s): law_compliance, cybersecurity, backend.
- [`accessibility-ux-audit`](./accessibility-ux-audit/SKILL.md) — Auditoria UX e acessibilidade; domínio(s): frontend, graphic_design, education.
- [`product-discovery-strategy`](./product-discovery-strategy/SKILL.md) — Discovery e estratégia de produto; domínio(s): marketing, software_engineering.
- [`market-research-analysis`](./market-research-analysis/SKILL.md) — Pesquisa e análise de mercado; domínio(s): marketing, finance_economics.
- [`business-financial-analysis`](./business-financial-analysis/SKILL.md) — Análise de negócios e finanças; domínio(s): finance_economics, mathematics.
- [`legal-regulatory-research`](./legal-regulatory-research/SKILL.md) — Pesquisa jurídica e regulatória; domínio(s): law_compliance.
- [`health-science-information-support`](./health-science-information-support/SKILL.md) — Apoio informacional em saúde; domínio(s): health_sciences, biology_biotech.

## Validação local
```bash
python experiments/prototypes/agent_skills_registry.py --validate
(cd experiments/prototypes && python -m unittest -v test_agent_skills_registry)
```

## Limites
A existência dos diretórios não prova uso por runtimes. Integração com DISS/Context Engine/Task Planner, revisão especializada, benchmark de ativação e avaliação adversarial permanecem pendentes. A licença do repositório ainda não está definida; não presumir redistribuição.

Formato: https://agentskills.io/specification · https://learn.chatgpt.com/docs/build-skills · https://github.com/openai/skills/blob/main/skills/.system/skill-creator/SKILL.md
