# Skill Packs

Índice dos pacotes de skills mantidos neste diretório. O arquivo de índice não existia na revisão auditada; foi criado junto com a nova skill.

## Pacotes

| Pacote | Conteúdo | Estado nesta alteração |
|---|---|---|
| [strict-task-governance/SKILL.md](strict-task-governance/SKILL.md) | Oito regras transversais de governança de tarefas, com enunciado, exemplo de violação e exemplo de correção. | Novo · versão 1.0.0 |
| [ia-roadmap-quality-assurance-agent-skills.zip](ia-roadmap-quality-assurance-agent-skills.zip) | Pacote ZIP de skills de garantia de qualidade. | Existente · não alterado |
| [ia-roadmap-security-agent-skills.zip](ia-roadmap-security-agent-skills.zip) | Pacote ZIP de skills de segurança. | Existente · não alterado |
| [ia-roadmap-visual-experience-agent-skills.zip](ia-roadmap-visual-experience-agent-skills.zip) | Pacote ZIP de skills de experiência visual. | Existente · não alterado |

## Auditoria recursiva e base examinada

**Snapshot auditado:** `main` em `9b8eaa12594f00fa58ad6e7dc7278c926b61c03c` (2026-12-27). A árvore Git foi obtida recursivamente sem truncamento: 1.408 entradas, 1.303 arquivos e 146 documentos Markdown.

A revisão normativa deu prioridade a:

- `AGENTS.md` e `resources/icon-libraries/AGENTS.md`;
- os 27 documentos de `architecture/`;
- os 13 registros de decisão de `decisions/`;
- os 6 documentos de `roadmap/`;
- os 50 arquivos em `experiments/prototypes/`, incluindo contratos, protótipos e testes;
- as 53 skills em `.agents/skills/*/SKILL.md`, além do catálogo e manifesto;
- política geral da extensão, documentação do Prompt Injector e material de treinamento do roteador;
- instruções e prompts de `knowledge/entries/`;
- benchmarks e documentos de pesquisa relacionados a contexto, evidência, repetição e planejamento.

A árvore inteira foi inventariada por diretório. Recursos binários, ícones, fontes, exemplos de produto e demais arquivos sem função normativa não foram convertidos em regras de governança. Foram mantidos como contexto de domínio quando relevantes; não são tratados como contratos transversais.

## Cruzamento das oito regras

| Regra incorporada | Normas e evidências existentes | Ajuste específico desta skill |
|---|---|---|
| **Escopo** | `AGENTS.md` §2.1; `software-change-lifecycle.md`; `intelligent-code-manipulation.md`; `extension/agent/general-fallback-policy.md`. | Torna explícito que só se alteram os itens autorizados no Pedido; dependências fora do escopo exigem pausa e autorização. |
| **Anti-overengineering** | `AGENTS.md` §2.1; ciclo de mudança; padrões frontend/backend; ADR-0007 e ADR-0010. | Registra escolha pela abordagem com menos arquivos e justificativa prévia quando um arquivo exigir mais de 50 linhas. |
| **Anti-loop** | `control-memory-spec.md`; `loop_guard.py`; `execution_control.py`; `strict-progress-gate-v1.1.md`; matriz inicial de testes. | Acrescenta regra conversacional para repetição de frases/padrões e teto de 1.500 palavras, sem confundir isso com detecção semântica garantida. |
| **Anti-alucinação** | AIVP; contratos do núcleo; política de recuperação; política de evidência do DISS; prompts de resposta com evidências e síntese fiel. | Padroniza a expressão “não verificado” e proíbe inventar nomes de símbolos, caminhos, flags ou configurações. |
| **Anti-deriva** | `AGENTS.md` §2.1; Retrieval Policy; DISS; política geral de fallback. | Exige reler o pedido original nas continuações e reafirmar o objetivo depois de dez trocas. |
| **Anti-silêncio** | Norma de execução e comunicação; Strict Progress Gate; Execution Control; instrução de procedimento verificável. | Proíbe confirmações vazias e exige conteúdo entregue ou bloqueio descrito com precisão. |
| **Anti-complacência** | ADR-0006, ADR-0007, ADR-0008; arquitetura Losango; política de evidências contraditórias. | Define como responder à discordância do usuário: reavaliar por evidência, corrigir quando errado ou sustentar a conclusão com justificativa. |
| **Anti-fragmentação** | `AGENTS.md` §2.1; arquitetura inicial; ADR-0007; arquitetura Losango; ciclo de mudança. | Proíbe dividir voluntariamente a entrega e exigir pedidos de continuação; separa divisão autorizada de limite técnico incontornável. |

## Incorporado

1. As oito regras enumeradas no pedido: escopo, anti-overengineering, anti-loop, anti-alucinação, anti-deriva, anti-silêncio, anti-complacência e anti-fragmentação.
2. Para cada regra: enunciado operacional, exemplo de violação e exemplo de correção, em português.
3. Os limites práticos já presentes no material de origem: justificativa para mudanças acima de 50 linhas em um arquivo; interrupção de repetição improdutiva; indicação de fatos não verificados; comunicação de bloqueios; preservação do objetivo e entrega integral.
4. A precedência de instruções superiores, autorização humana, `AGENTS.md` e contratos especializados.

## Não incorporado e justificativa

- **Anti-vazamento como regra independente:** não está entre as oito regras enumeradas neste pedido. Proteção de segredos e dados sensíveis já está coberta por `AGENTS.md`, threat models e skills de segurança; duplicá-la aqui criaria duas fontes para o mesmo controle.
- **Checklist composto de governança como uma nona regra:** não é uma categoria independente. As oito regras são verificadas individualmente; o checklist agregado foi deixado fora para evitar duplicação.
- **Normas especializadas de frontend, backend, segurança, DISS, AIVP, UI, pesquisa e domínio:** não foram copiadas para a skill transversal. Permanecem nos seus documentos canônicos e continuam aplicáveis conforme a tarefa.
- **Enforcement determinístico, registro no runtime e ativação automática no boot:** não foram implementados. A integração exigiria alterar `AGENTS.md`, `.agents/skills/registry.json`, o loader ou runtimes consumidores, arquivos fora do escopo autorizado. Os documentos de Agent Skills do repositório também definem skills como contexto de workflow, não como autoridade ou permissão.
- **Remoção ou alteração da extensão de navegador:** fora do escopo deste pedido; nenhum arquivo da extensão foi modificado.
- **Alteração de testes, código, manifestos, registry, documentação especializada, versionamento ou dos três ZIPs existentes:** não necessária para criar esta skill e este índice; todos permanecem intactos.

## Compatibilidade e limite de ativação

O pacote usa a estrutura `skill-packs/strict-task-governance/SKILL.md` e frontmatter com `name`, `description` (gatilhos de ativação) e `version`. O conteúdo é portátil como documento de skill, mas **não está registrado no catálogo experimental `.agents/skills/registry.json`**. Portanto, o carregamento automático por Agent local, Claude Code ou outro runtime é **não verificado** e não deve ser presumido. Cada runtime precisa reconhecer o diretório ou receber uma integração autorizada.

A presença deste arquivo não prova que um agente o leu no boot, que o carregou durante uma conversa ou que consegue impor suas regras de forma determinística. Os protótipos Loop Guard, Execution Control e Agent Skills Runtime permanecem sujeitos aos limites documentados em `experiments/prototypes/README.md` e `architecture/agent-skills-runtime-integration.md`.

## Limite de alteração desta entrega

Somente dois caminhos são adicionados nesta branch:

- `skill-packs/strict-task-governance/SKILL.md`
- `skill-packs/README.md`

Nenhum arquivo existente foi modificado.
