# ADR-0011 — Complementação progressiva das regras no composer

- **Status:** superseded by ADR-0012 — o roteamento progressivo permanece, mas o mecanismo de entrega inline foi substituído por anexos Markdown.
- **Data:** 2026-12-13.
- **Escopo:** Firefox WebExtension do IA Roadmap, inicialmente em `chatgpt.com` e `chat.openai.com`.

## Contexto

O fluxo anterior da extensão somente classificava a solicitação e montava o contexto quando o usuário acionava o botão do popup. Isso obrigava o usuário a redigir toda a solicitação antes de receber as regras pertinentes do IA Roadmap.

## Decisão histórica (substituída)

A proposta original inseria um bloco delimitado no campo de mensagem. O mecanismo de entrega foi substituído por anexação de arquivo conforme ADR-0012. Permanecem válidos o debounce, a classificação local, a abstenção fora de escopo, a verificação do snapshot e a preservação da solicitação original.

1. O content script observa eventos de edição apenas no composer visível dos hosts permitidos.
2. A extensão aguarda 900 ms sem edição antes de iniciar uma nova avaliação.
3. O rascunho atual é classificado pelo roteador local; o texto não é enviado a um serviço externo para classificação.
4. Fora do escopo ou sem facetas suficientes, o agente se abstém.
5. O background confirma o snapshot de `main`, recupera `AGENTS.md` e documentos técnicos selecionados pelas facetas e sinais da tarefa, todos da mesma revisão Git.
6. O contexto gerado é delimitado por marcadores de propriedade da extensão. A solicitação original permanece numa seção delimitada no final.
7. Quando o rascunho muda, o bloco gerenciado é substituído, nunca anexado repetidamente.
8. A escrita só ocorre se o composer ainda contiver exatamente o rascunho analisado e o digest SHA-256 do pacote for válido.
9. A complementação automática é ativada por padrão, mas pode ser desativada por uma preferência persistida no popup.
10. O botão manual continua disponível para compor o conjunto integral dos documentos indexados.

## Limites e segurança

- Não ler histórico da conversa, mensagens anteriores ou elementos fora do composer atual.
- Não clicar em Enviar, simular Enter ou submeter mensagens.
- Não alterar mensagens já enviadas.
- Restringir o adaptador a `https://chatgpt.com` e `https://chat.openai.com`.
- Suspender a atualização se a revisão atual da `main` não puder ser confirmada.
- Se a solicitação não corresponder às regras ou a composição falhar, remover apenas o bloco automático gerenciado, preservando o texto do usuário.
- Para evitar deslocamento de seleção/cursor, o primeiro protótipo só atualiza quando o cursor está no final do composer.
- Este limite e a recuperação documental direcionada pertenciam à entrega inline original e não se aplicam ao modo de arquivo definido em ADR-0012.
- O preâmbulo permanece conteúdo de nível usuário; não equivale a instrução system/developer e não concede autoridade ou permissões.

## Consequências

O usuário passa a ver regras pertinentes no mesmo campo em que redige a solicitação, sem precisar acionar o popup a cada tarefa. A composição ocorre após uma breve pausa, e regras antigas são substituídas conforme a tarefa muda.

A mudança não implementa despacho de workers, não executa agentes remotos e não altera a arquitetura de execução do Losango. A homologação visual no Firefox real permanece necessária antes de declarar a integração de produção.
