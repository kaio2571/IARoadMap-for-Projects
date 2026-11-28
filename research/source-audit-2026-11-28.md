# Auditoria inicial de fontes — 2026-11-28

Esta auditoria confirma metadados e documentos diretamente nos repositórios consultados. Não substitui uma revisão linha a linha do código, dependências, vulnerabilidades e histórico de releases.

| Projeto | Branch padrão | Licença verificada | Observação |
|---|---|---|---|
| OpenHands/software-agent-sdk | main | MIT | SDK modular; eventos, workspaces, ferramentas, conversas, condensadores e segurança. |
| Aider-AI/aider | main | Apache-2.0 em LICENSE.txt | README documenta repo-map, suporte a muitas linguagens e integração Git. |
| SWE-agent/SWE-agent | main | MIT | README atual diz que mini-SWE-agent substituiu o projeto original e concentra o desenvolvimento. |
| SWE-agent/mini-swe-agent | main | Não localizada na raiz | README consultado descreve v2, loop minimalista e múltiplos ambientes; licença ainda precisa ser localizada. |
| github/spec-kit | main | MIT | Toolkit de processos, templates e resultados documentados para agentes de programação. |
| botiverse/pi-coding-agent | main | Não localizada na raiz | Documento de sessões descreve armazenamento JSONL em árvore, retomada e branching. Não copiar código até resolver licença. |
| RubLo/agent-harness | main | Não localizada na raiz | Repositório pequeno; estudar padrões, não assumir maturidade. |

## Correção de prioridade

O SWE-agent original não deve ser a referência de implementação prioritária. O próprio README atual recomenda mini-SWE-agent:
https://github.com/SWE-agent/mini-swe-agent

## Evidências verificadas

- OpenHands README e LICENSE foram lidos via GitHub.
- Aider README e LICENSE.txt foram lidos via GitHub.
- SWE-agent README e LICENSE foram lidos via GitHub.
- Spec Kit README e LICENSE foram lidos via GitHub.
- Pi docs/sessions.md foi lido via GitHub; quatro nomes comuns de arquivo de licença não foram encontrados na raiz consultada.
- RubLo/agent-harness: README indexado e LICENSE não encontrado na raiz consultada.

## Restrições

- Não concluir que ausência de LICENSE na raiz significa automaticamente ausência de qualquer licença em subdiretórios; requer auditoria adicional.
- Não copiar arquivos, snippets substanciais ou dependências sem confirmar licenças e avisos de copyright.
- Licença MIT/Apache-2.0 de um repositório não cobre automaticamente suas dependências, modelos, datasets, assets ou serviços externos.
- Popularidade, README e benchmarks anunciados pelos próprios projetos não substituem validação independente.
