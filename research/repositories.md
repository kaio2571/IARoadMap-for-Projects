# Repositórios prioritários

Data de levantamento: 2026-11-28. Esta é uma triagem arquitetural, não uma auditoria completa de código, segurança ou licença.

## Prioridade A — estudar primeiro

### OpenHands Software Agent SDK
- URL: https://github.com/OpenHands/software-agent-sdk
- Evidência observada: SDK Python/TypeScript/REST; agentes, ferramentas, conversas, workspaces, eventos, servidor, APIs tipadas e componentes de segurança.
- Padrões a estudar: arquitetura orientada a eventos, separação entre SDK e interface, workspace local/remoto, conversas persistentes, condensadores de contexto, validação de ações.
- Não copiar cegamente: complexidade operacional e escolhas de implementação precisam ser avaliadas contra nosso escopo.
- Auditoria pendente: commit/versão, licença do snapshot, dependências, sandbox, modelo de eventos e custo de execução.

### Aider
- URL: https://github.com/Aider-AI/aider
- Evidência observada na documentação pública: mapeamento do repositório, edição de arquivos, integração Git e fluxo Architect/Editor.
- Padrões a estudar: indexação estrutural, seleção de contexto por símbolos/arquivos, alterações rastreáveis e validação do diff.
- Licença: Apache-2.0 (arquivo LICENSE.txt verificado em 2026-11-28).
- Auditoria pendente: versão, estratégias de repo-map, recuperação de contexto, tratamento de conflitos e limites de edição.

### mini-SWE-agent (prioridade para estudo prático)
- URL: https://github.com/SWE-agent/mini-swe-agent
- Evidência observada: README atual descreve a versão v2, uma arquitetura deliberadamente minimalista, ambiente local ou isolado e suporte a vários provedores/modelos. O README do SWE-agent original diz explicitamente que mini-SWE-agent o substituiu e é a recomendação atual dos mantenedores.
- Padrões a estudar: loop mínimo, bash como interface, ambiente substituível, simplicidade auditável e benchmark.
- Licença: arquivo LICENSE não localizado na raiz consultada; esclarecer antes de reutilizar código.

### SWE-agent (referência histórica e comparativa)
- URL: https://github.com/SWE-agent/SWE-agent
- **Atualização importante:** o README atual informa que o desenvolvimento principal migrou para [mini-SWE-agent](https://github.com/SWE-agent/mini-SWE-agent), que substituiu o SWE-agent original e é a recomendação atual dos mantenedores.
- Licença do repositório SWE-agent: MIT (arquivo LICENSE verificado em 2026-11-28).
- Padrões a estudar: interface de ferramentas, ambiente de execução, observações compactas, avaliação reproduzível e relação entre ações e testes.
- Próxima leitura prioritária: mini-SWE-agent, não apenas o repositório legado. Auditar versão, licença, configuração do ambiente, limites de trajetória, política de retry e resultados comparáveis.

### GitHub Spec Kit
- URL: https://github.com/github/spec-kit
- Padrões a estudar: constituição/regras de projeto, especificação, planejamento, decomposição em tarefas e critérios de aceitação.
- Hipótese: especificação explícita reduz ambiguidades e mudanças de escopo; precisa ser medida, não presumida.
- Auditoria pendente: versão, licença, templates, dependência de ferramentas específicas e custo de manutenção documental.

## Prioridade B — mecanismos específicos

### Pi coding agent — memória de sessão em árvore
- URL: https://github.com/botiverse/pi-coding-agent
- Documento: https://github.com/botiverse/pi-coding-agent/blob/main/docs/sessions.md
- Evidência observada: sessões JSONL organizadas em árvore; continuar, retomar, criar sessão nova, fazer fork e resumir ramos.
- Padrões a estudar: histórico ramificado, recuperação de caminhos alternativos e descarte de trajetórias malsucedidas sem apagar a proveniência.
- Licença: não foi localizado arquivo LICENSE, LICENSE.txt, LICENSE.md ou COPYING na raiz consultada. Não reutilizar código até esclarecer os direitos de uso.
- Atenção: confirmar se este é o repositório canônico e confirmar versão/autor antes de adotar.

### RubLo/agent-harness
- URL: https://github.com/RubLo/agent-harness
- Evidência observada: regras, memória tipada em arquivos, hooks de pré-compactação e pré-commit, testes e disciplina TDD/BDD/eval-driven.
- Padrões a estudar: hooks determinísticos, memória atômica, regras ligadas a testes e evidência de conclusão.
- Limitação: projeto pequeno; tratar como catálogo de padrões, não como prova de maturidade.

### ssztyper/agent-harness
- URL: https://github.com/ssztyper/agent-harness
- Evidência observada: guardrails, gates, avaliações, políticas e princípio de verificar o estado final no ambiente.
- Padrões a estudar: enforcement fora do prompt, least privilege, gates de evidência e testes do próprio harness.
- Limitação: auditar código, atividade e licença antes de reutilizar.

### nhangen/agent-harness
- URL: https://github.com/nhangen/agent-harness
- Evidência observada: regras com avaliações por regra, skills e hooks que podem interromper uma execução.
- Padrões a estudar: ligar cada regra a um incidente, avaliação e mecanismo de enforcement.
- Limitação: extração pública de configuração maior; não presumir que todos os componentes sejam portáveis ou validados em outros ambientes.

## Estudos e benchmarks

- Harness Engineering, análise de onze sistemas: https://arxiv.org/abs/2609.00006
- Long-Horizon Software Engineering Agents: https://longhorizonswe.github.io/
- RoadmapBench: https://arxiv.org/abs/2605.15846
- LongCLI-Bench: https://github.com/finyorko/longcli-bench
- ABC-Bench: https://github.com/OpenMOSS/ABC-Bench
- CompactionBench/APEC: https://www.microsoft.com/en-us/research/wp-content/uploads/2026/10/CompactionBench_preprint.pdf

## Regra de seleção

Não escolher pela popularidade isolada. Pontuar cada projeto em:
1. relevância para o mecanismo;
2. qualidade e legibilidade do código;
3. testes e reprodutibilidade;
4. atividade e manutenção;
5. segurança e isolamento;
6. licença e compatibilidade;
7. custo de integração;
8. evidência de benefício.

Nenhum código será incorporado antes da auditoria de licença e dependências.
