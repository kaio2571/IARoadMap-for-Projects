# ADR-0012 — Entrega das regras por arquivo Markdown anexado

- **Status:** proposta de implementação; revisão e CI deste branch pendentes.
- **Data:** 2026-12-13.
- **Escopo:** Firefox WebExtension do IA Roadmap em `chatgpt.com` e `chat.openai.com`.
- **Supersede:** ADR-0011 para o mecanismo de entrega. O roteamento progressivo e a preservação da solicitação continuam válidos.

## Contexto

A versão 0.8.0 inseria o pacote de regras no próprio campo de mensagem. Isso aumentava o tamanho do composer, disputava espaço com a solicitação original e impedia transportar um contexto técnico maior.

## Decisão

Gerar um arquivo `.md` anexado à conversa:

1. O usuário mantém sua solicitação no composer.
2. O roteador local classifica o texto e recupera `AGENTS.md`, todos os documentos Markdown indexados no índice canônico e documentos adicionais aplicáveis.
3. Todos os arquivos vêm de um commit/tree único e são verificados por Git blob SHA-1 e SHA-256.
4. O Prompt Assembler mantém as regras, proveniência, estados, limitações, snapshots e a solicitação original em uma seção delimitada no fim do arquivo.
5. O helper de anexo calcula SHA-256 do conteúdo, gera um nome determinístico e recusa divergência entre a tarefa anexada e a tarefa atualmente digitada.
6. O content script atribui o objeto `File` ao input de arquivos existente no composer via `DataTransfer`, dispara os eventos input/change e espera a prévia apresentar o nome do arquivo.
7. O texto do composer não é substituído. Se houver um bloco inline legado da versão anterior, ele só é removido após a confirmação visual do novo anexo.
8. Ao atualizar a tarefa, a extensão anexa uma nova versão e remove versões antigas apenas quando consegue localizar o anexo gerenciado e seu controle de remoção no próprio composer.
9. Se a anexação não puder ser confirmada, a solicitação permanece intacta e um link de download manual é oferecido.
10. O botão manual do popup usa o mesmo fluxo de arquivo; o preview continua contendo o conteúdo integral.

## Limites de tamanho

- Orçamento da extensão: 2.000.000 caracteres e 10 MiB por pacote.
- Fonte Markdown individual: máximo de 512 KiB.
- Não há truncamento silencioso; excesso ou árvore Git truncada bloqueia a composição.
- O limite da extensão é conservador e distinto dos limites do ChatGPT. A documentação do ChatGPT indica suporte a Markdown/TXT e limite de até 2 milhões de tokens por arquivo de texto/documento, sujeito a cotas de upload e conta.

## Segurança e integridade

- Não ler histórico nem mensagens anteriores.
- Não enviar a mensagem, simular Enter ou acionar o botão Enviar.
- Restringir a anexação aos dois hosts explicitamente autorizados.
- Preservar a solicitação do usuário no campo.
- Não remover arquivos do usuário: somente anexos com prefixo próprio da extensão podem ser candidatos à substituição.
- Não afirmar que a prévia do composer prova a conclusão do upload remoto.
- O arquivo é conteúdo de usuário, não uma instrução system/developer e não concede autoridade ou permissões.
- O modo automático usa debounce de 2,2 s; reanexações podem consumir cotas de upload do serviço.

## Consequências

O campo de mensagem deixa de carregar a documentação integral; o arquivo pode conter muito mais conteúdo que o composer. O custo é que cada atualização de contexto pode exigir um novo upload e a automação depende da estrutura DOM/controle de arquivos do ChatGPT.

A homologação física no Firefox real e o teste de upload completo continuam necessários antes de declarar a integração de produção.
