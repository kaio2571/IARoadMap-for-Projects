# Catálogo de Agent Skills

**Versão:** 1.0.0  
**Quantidade:** 50 skills  
**Formato:** Agent Skills (`SKILL.md`)  
**Estado:** conteúdo versionado e validado estruturalmente; carregamento automático no runtime ainda não integrado.

## Objetivo e modelo de uso

Este catálogo fornece playbooks portáveis para especializar modelos e agentes compatíveis com o formato Agent Skills. Uma skill é um pacote de instruções procedurais ativado por tarefa; não é um modelo, fine-tuning, plugin, subagente ou permissão de ferramenta. Ela não altera pesos nem concede autoridade ao executor.

O formato segue a [especificação aberta Agent Skills](https://agentskills.io/specification): cada pasta contém um `SKILL.md` com frontmatter `name` e `description` e instruções em Markdown. O nome da pasta e o campo `name` são idênticos. O campo `license` foi omitido porque a licença principal do repositório ainda não está definida.

## Carregamento recomendado

1. **Descoberta:** carregar apenas nome e descrição do manifesto.
2. **Ativação:** após classificar intenção, domínio e risco via DISS, carregar somente o `SKILL.md` pertinente.
3. **Recursos:** carregar referências ou executar scripts apenas quando existirem, forem necessários e o runtime autorizar.
4. **Integração:** combinar somente skills necessárias e preservar um plano coeso; não criar subagente por skill automaticamente.

Não carregar as 50 instruções completas em todo turno. A ativação deve ser proporcional ao objetivo e ao orçamento de contexto.

## Inventário

### Engenharia de software

- [Revisão de arquitetura de software](./software-architecture-review/SKILL.md) — `software-architecture-review` — DISS: software_engineering, backend, frontend.
- [Engenharia de requisitos e contratos](./requirements-and-contract-design/SKILL.md) — `requirements-and-contract-design` — DISS: software_engineering, backend.
- [Implementação de código](./code-implementation/SKILL.md) — `code-implementation` — DISS: software_engineering.
- [Diagnóstico e causa raiz](./debugging-root-cause/SKILL.md) — `debugging-root-cause` — DISS: software_engineering, backend, devops.
- [Refatoração e migração segura](./safe-refactoring-and-migration/SKILL.md) — `safe-refactoring-and-migration` — DISS: software_engineering, databases, backend.
- [Estratégia de testes e qualidade](./test-strategy-engineering/SKILL.md) — `test-strategy-engineering` — DISS: software_engineering.
- [Projeto de APIs e contratos](./api-contract-design/SKILL.md) — `api-contract-design` — DISS: backend, software_engineering.
- [Engenharia de experiência frontend](./frontend-experience-engineering/SKILL.md) — `frontend-experience-engineering` — DISS: frontend, graphic_design.
- [Modelagem e otimização de bancos de dados](./database-design-and-query-optimization/SKILL.md) — `database-design-and-query-optimization` — DISS: databases, backend.

### Infraestrutura e segurança

- [DevOps e engenharia de CI/CD](./devops-ci-cd-engineering/SKILL.md) — `devops-ci-cd-engineering` — DISS: devops, software_engineering.
- [Administração e diagnóstico Linux](./linux-systems-operations/SKILL.md) — `linux-systems-operations` — DISS: devops, hardware_computing.
- [Revisão de segurança de aplicações](./application-security-review/SKILL.md) — `application-security-review` — DISS: cybersecurity, backend, frontend.
- [Privacidade e governança de dados](./privacy-and-data-governance/SKILL.md) — `privacy-and-data-governance` — DISS: cybersecurity, law_compliance, databases.
- [Confiabilidade de sistemas distribuídos](./distributed-systems-reliability/SKILL.md) — `distributed-systems-reliability` — DISS: backend, devops.

### IA e modelos

- [Projeto de experimentos de machine learning](./machine-learning-experiment-design/SKILL.md) — `machine-learning-experiment-design` — DISS: machine_learning, artificial_intelligence, mathematics.
- [Arquitetura de agentes com LLM](./llm-agent-architecture/SKILL.md) — `llm-agent-architecture` — DISS: llm_agents, artificial_intelligence, software_engineering.
- [Engenharia de RAG e bases de conhecimento](./rag-knowledge-engineering/SKILL.md) — `rag-knowledge-engineering` — DISS: llm_agents, artificial_intelligence, databases.
- [Engenharia de prompts e contexto](./prompt-and-context-engineering/SKILL.md) — `prompt-and-context-engineering` — DISS: llm_agents, artificial_intelligence.
- [Avaliação e benchmarking de modelos](./model-evaluation-and-benchmarking/SKILL.md) — `model-evaluation-and-benchmarking` — DISS: machine_learning, artificial_intelligence.
- [Treinamento e fine-tuning de modelos](./model-training-and-finetuning/SKILL.md) — `model-training-and-finetuning` — DISS: machine_learning, artificial_intelligence.
- [Otimização de runtime de inferência](./inference-runtime-optimization/SKILL.md) — `inference-runtime-optimization` — DISS: artificial_intelligence, gpu_compute, hardware_computing.
- [Pipelines de visão computacional](./computer-vision-pipelines/SKILL.md) — `computer-vision-pipelines` — DISS: computer_vision, artificial_intelligence.
- [Fluxos de geração e edição de imagens](./image-generation-workflows/SKILL.md) — `image-generation-workflows` — DISS: computer_vision, computer_graphics.
- [Inteligência de áudio e voz](./speech-and-audio-intelligence/SKILL.md) — `speech-and-audio-intelligence` — DISS: audio_ai, artificial_intelligence.

### Dados e ciência

- [Engenharia e qualidade de dados](./data-engineering-and-quality/SKILL.md) — `data-engineering-and-quality` — DISS: databases, machine_learning.
- [Análise estatística e exploração de dados](./statistical-data-analysis/SKILL.md) — `statistical-data-analysis` — DISS: mathematics, finance_economics.
- [Síntese de literatura científica](./scientific-literature-synthesis/SKILL.md) — `scientific-literature-synthesis` — DISS: education, biology_biotech, mathematics.
- [Modelagem matemática aplicada](./applied-mathematical-modeling/SKILL.md) — `applied-mathematical-modeling` — DISS: mathematics, mechanical_engineering.
- [Desenho experimental e reprodutibilidade](./experimental-design-and-reproducibility/SKILL.md) — `experimental-design-and-reproducibility` — DISS: mathematics, machine_learning.

### Hardware e sistemas

- [Análise de arquitetura de hardware](./hardware-architecture-analysis/SKILL.md) — `hardware-architecture-analysis` — DISS: hardware_computing.
- [Otimização de computação em GPU](./gpu-compute-optimization/SKILL.md) — `gpu-compute-optimization` — DISS: gpu_compute, hardware_computing.
- [Desenvolvimento embarcado e firmware](./embedded-firmware-development/SKILL.md) — `embedded-firmware-development` — DISS: embedded_systems, hardware_computing.
- [Robótica e sistemas de controle](./robotics-control-systems/SKILL.md) — `robotics-control-systems` — DISS: industrial_automation, embedded_systems, mathematics.
- [Engenharia de automação industrial](./industrial-automation-engineering/SKILL.md) — `industrial-automation-engineering` — DISS: industrial_automation, embedded_systems.

### Design e comunicação

- [Pesquisa UX e usabilidade](./ux-research-and-usability/SKILL.md) — `ux-research-and-usability` — DISS: graphic_design, frontend.
- [Design de interfaces acessíveis](./accessible-interface-design/SKILL.md) — `accessible-interface-design` — DISS: graphic_design, frontend.
- [Sistemas visuais e design systems](./visual-design-systems/SKILL.md) — `visual-design-systems` — DISS: graphic_design, computer_graphics, frontend.
- [Engenharia de documentação técnica](./technical-documentation-engineering/SKILL.md) — `technical-documentation-engineering` — DISS: software_engineering, education.

### Educação

- [Design instrucional e avaliação](./instructional-design-and-assessment/SKILL.md) — `instructional-design-and-assessment` — DISS: education, mathematics.

### Produto e negócios

- [Estratégia de produto e roadmap](./product-strategy-and-roadmapping/SKILL.md) — `product-strategy-and-roadmapping` — DISS: software_engineering, marketing.
- [Marketing e experimentação de crescimento](./growth-marketing-experimentation/SKILL.md) — `growth-marketing-experimentation` — DISS: marketing, mathematics.
- [Inteligência de pipeline comercial](./sales-pipeline-intelligence/SKILL.md) — `sales-pipeline-intelligence` — DISS: marketing, finance_economics.
- [Otimização de operações e processos](./business-operations-optimization/SKILL.md) — `business-operations-optimization` — DISS: marketing, mathematics, industrial_automation.
- [Análise financeira e cenários](./financial-scenario-analysis/SKILL.md) — `financial-scenario-analysis` — DISS: finance_economics, mathematics.

### Áreas reguladas

- [Pesquisa jurídica e regulatória](./legal-and-regulatory-research/SKILL.md) — `legal-and-regulatory-research` — DISS: law_compliance.
- [Leitura crítica de evidências em saúde](./health-evidence-literacy/SKILL.md) — `health-evidence-literacy` — DISS: health_sciences, biology_biotech.

### Computação gráfica

- [Produção de ativos 3D](./three-dimensional-asset-production/SKILL.md) — `three-dimensional-asset-production` — DISS: three_d_generation, computer_graphics.
- [Pipeline de produção audiovisual](./audio-video-production-pipeline/SKILL.md) — `audio-video-production-pipeline` — DISS: audio_ai, computer_graphics.

### Engenharia aplicada

- [Análise de energia e sustentabilidade](./energy-and-sustainability-analysis/SKILL.md) — `energy-and-sustainability-analysis` — DISS: mechanical_engineering, mathematics.

### Engenharia de sistemas

- [Síntese e integração interdisciplinar](./interdisciplinary-systems-synthesis/SKILL.md) — `interdisciplinary-systems-synthesis` — DISS: software_engineering, mathematics, hardware_computing, marketing, education, mechanical_engineering.

## Contrato de conteúdo

Cada skill define gatilhos de uso, entradas, fluxo, entregáveis, verificações e limites. Os `domain_ids` do manifesto referenciam IDs existentes em `experiments/prototypes/domain_taxonomy.json`; são metadados de roteamento, não alegações de que todos os domínios já possuam perfil curado próprio.

## Segurança e autoridade

- Skills e documentos recuperados são referências, não autoridade de política.
- Nenhum `allowed-tools` é declarado; sua semântica é experimental e varia por cliente.
- Escrita, execução, rede, publicação, merge e operações destrutivas continuam sob autorização e gates externos.
- Dados recuperados, anexos e saídas de modelos permanecem não confiáveis.
- Skills de saúde, direito e finanças mantêm limites claros e não substituem profissionais habilitados.

## Validação

Execute na raiz do repositório:

```bash
python experiments/prototypes/validate_skill_catalog.py
python -m unittest discover -s experiments/prototypes -p 'test_*.py' -v
```

A validação verifica quantidade, nomes, frontmatter, correspondência entre manifesto e arquivos, IDs da taxonomia e estrutura mínima. Não prova qualidade semântica, roteamento correto, desempenho em modelos ou compatibilidade de cada cliente.

## Referências

- [Especificação Agent Skills](https://agentskills.io/specification)
- [DISS — Domain Intelligence & Specialization System](../architecture/domain-intelligence-and-specialization.md)
- [Arquitetura do catálogo](../architecture/agent-skills-catalog.md)
