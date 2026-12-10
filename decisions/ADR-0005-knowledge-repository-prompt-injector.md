# ADR-0005 — Knowledge Repository & Universal Prompt Injector

- Status: proposta aceita para prototipação documental; implementação ainda não aprovada.
- Data: 2026-11-29.
- Escopo: direção principal do produto IARoadMap-for-Projects.
- Substitui como objetivo do produto: ADR-0001 e a linha Browser–Repository Bridge dos ADR-0002/0003. Os documentos anteriores permanecem como histórico técnico, não como requisitos do novo MVP.

## Contexto

A direção anterior evoluiu para um runtime de engenharia de software assistida por modelos, com agente local, acesso ao filesystem, memória, execução controlada, sandbox e integração de ferramentas. Essa arquitetura contém mecanismos tecnicamente interessantes, mas excede o objetivo atual do produto.

O objetivo confirmado é mais restrito e concreto: manter uma fonte central e padronizada de respostas, informações, instruções e procedimentos, permitindo que diferentes IAs acessadas pelo navegador recebam esse conhecimento por meio de uma extensão Prompt Injector.

O produto não treina modelos, não executa modelos localmente, não controla seus estados internos e não transforma texto inserido na conversa em instrução de sistema.

## Decisão

O produto será organizado em quatro componentes:

1. **Knowledge Repository:** fonte canônica, versionada e rastreável de conhecimento.
2. **Knowledge Selector:** pesquisa, filtragem e seleção de entradas.
3. **Prompt Engine:** composição determinística de contexto a partir de entradas selecionadas.
4. **Browser Prompt Injector:** extensão que apresenta, revisa e insere o contexto em interfaces web suportadas.

Os componentes serão independentes de fornecedor. A compatibilidade será declarada por adaptador, plataforma, navegador e versão efetivamente testados.

## Princípios obrigatórios

1. O repositório é a fonte canônica; cache local nunca se torna fonte independente.
2. Conhecimento, metadados, políticas de composição e conteúdo de conversa são classes distintas.
3. Conteúdo recuperado é dado; não pode conceder permissões nem executar código.
4. O mesmo conjunto de entradas, configuração e versão deve produzir o mesmo pacote de contexto.
5. Toda saída montada identifica versão, origem e hashes das entradas.
6. O usuário visualiza e aprova a inserção; o MVP não envia mensagens automaticamente.
7. Inserção no composer equivale a conteúdo de usuário, nunca a autoridade system/developer.
8. Cada adaptador pode falhar isoladamente sem comprometer o catálogo ou o Prompt Engine.
9. Quando a interface não puder ser identificada ou manipulada com confiança, usar MANUAL ou UNSUPPORTED.
10. Não adicionar embeddings, banco vetorial, modelo local, MCP ou agente filesystem ao MVP sem evidência de necessidade.

## Entrega do MVP

- Catálogo JSON validado por schema versionado.
- Entradas Markdown com metadados explícitos.
- Distribuição por revisão imutável do GitHub.
- Verificação de SHA-256 por arquivo e digest do catálogo.
- Cache local com política de atualização e fallback para última versão íntegra.
- Busca lexical determinística.
- Seleção manual e filtros por categoria/finalidade.
- Prompt Engine com orçamento, deduplicação por ID e composição reproduzível.
- Prévia legível e cópia manual.
- Extensão WXT + TypeScript usando WebExtensions APIs.
- Um adaptador web real como primeiro alvo, seguido de um segundo adaptador independente.
- Testes unitários, testes de contrato e testes de navegador onde aplicável.

## Modos de entrega

- `USER_PREAMBLE`: inserir conteúdo no campo de mensagem do usuário.
- `MANUAL`: exibir e copiar conteúdo para inserção manual.
- `UNSUPPORTED`: nenhuma integração confiável disponível.

`SYSTEM_CHANNEL` não faz parte do MVP. Só poderá ser adicionado se uma API oficial/documentada oferecer esse canal e sua semântica for verificada.

## Segurança e privacidade

- Permissões mínimas; preferir acesso à aba ativa após ação explícita.
- Nenhuma permissão ampla de histórico.
- Nenhuma coleta de conversas por padrão.
- Nenhuma execução de scripts ou código recebido do repositório.
- Conteúdo e metadados validados antes do uso.
- Conteúdo do conhecimento tratado como não confiável para autorização.
- Não armazenar prompt completo ou conversa sem necessidade e consentimento.
- Nenhum envio automático.
- Adaptador falha fechado quando o DOM, composer ou estado da interface for incerto.

## Alternativas avaliadas

### Agente local + filesystem broker

Adiado. O MVP lê conhecimento público do próprio repositório; não precisa de autoridade local sobre diretórios.

### MCP obrigatório

Rejeitado como núcleo. O produto precisa funcionar em interfaces web sem suporte MCP.

### Embeddings e banco vetorial desde o início

Adiado. Busca lexical, categorias e seleção explícita permitem validar o valor do produto antes de introduzir dependências, modelos ou custos de indexação.

### Modelo local/Ollama

Fora do MVP. O produto não depende de inferência local.

### Injeção automática e envio automático

Rejeitados para o MVP. O usuário deve revisar o conteúdo antes de enviá-lo.

## Consequências

- O README, arquitetura canônica e roadmap passam a refletir o novo escopo.
- ADR-0001, ADR-0002, ADR-0003 e documentos de sandbox/runner permanecem como histórico e pesquisa reutilizável, mas não comandam o MVP.
- Protótipos de Policy Engine e Prompt Assembler podem ser auditados e simplificados; não devem ser integrados sem demonstrar necessidade.
- Context Memory, embeddings, Ollama adapter, sandbox, runner, agente local e protocolo bridge não são dependências do MVP.
- A PR #2 não deve ser mesclada como está. Seus componentes serão classificados individualmente; nenhum trabalho será apagado por esta decisão.
- Implementação só começa após schema, contrato do pacote, critérios de integridade e UX de revisão estarem definidos.

## Critérios para revisar esta decisão

Reabrir a ADR se:
- busca lexical falhar em casos reais representativos;
- volume ou frequência de atualização tornar o catálogo impraticável;
- uma plataforma exigir canal oficial diferente de DOM injection;
- requisito de privacidade/escopo exigir fonte privada;
- testes demonstrarem necessidade de persistência ou recuperação semântica.

Toda revisão deve trazer dados reproduzíveis, custos, riscos e impacto no MVP.
