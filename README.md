# IARoadMap-for-Projects

> Knowledge Repository & Universal Prompt Injector — uma fonte central de conhecimento padronizado, com composição de contexto e entrega por extensões de navegador.

**Status:** nova direção arquitetural registrada; fase de consolidação documental.  
**Idioma principal:** português.  
**Distribuição inicial:** repositório público GitHub.  
**Licença:** ainda não definida; não presumir permissões de reutilização de código de terceiros.

## Objetivo

Manter respostas, informações, instruções, prompts e procedimentos padronizados em um repositório versionado e rastreável. Uma extensão de navegador permitirá pesquisar esse conhecimento, selecionar entradas, montar um contexto reproduzível e inseri-lo nas interfaces web de IAs suportadas.

O conhecimento é centralizado; a entrega é adaptável; o modelo permanece substituível.

O projeto não cria nem treina modelos, não controla pesos ou estados internos dos provedores e não transforma texto inserido no composer em instrução de sistema.

## Arquitetura principal

1. **Knowledge Repository** — catálogo, categorias, entradas, fontes e versões.
2. **Knowledge Selector** — busca lexical, filtros e seleção explícita.
3. **Prompt Engine** — composição determinística, orçamento, proveniência e preview.
4. **Browser Prompt Injector** — extensão que insere ou copia o contexto em plataformas suportadas.
5. **Platform Adapters** — adaptadores independentes, testados por plataforma e navegador.

## Documentos canônicos

- [ADR-0005 — Knowledge Repository & Universal Prompt Injector](decisions/ADR-0005-knowledge-repository-prompt-injector.md) — decisão de escopo e princípios obrigatórios.
- [Arquitetura do Knowledge Repository & Prompt Injector](architecture/knowledge-repository-prompt-injector.md) — componentes, contratos, pacote de contexto, segurança e testes.
- [Roadmap do produto](roadmap/knowledge-repository-prompt-injector.md) — fases, gates e critérios de aceitação.

## Princípios

1. O repositório é a fonte canônica; cache não substitui a origem.
2. Conhecimento, metadados, conteúdo de conversa e políticas de segurança são classes distintas.
3. Conteúdo recuperado é dado, nunca código executável ou autoridade de permissão.
4. Mesmo conjunto de entradas e configuração deve produzir o mesmo pacote.
5. Toda composição identifica versão, origem e hashes das entradas.
6. O usuário revisa e aprova a inserção; o MVP não envia mensagens automaticamente.
7. Texto inserido no composer é conteúdo de usuário, não instrução system/developer.
8. Cada adaptador falha isoladamente e oferece fallback manual.
9. Nenhuma compatibilidade é anunciada sem teste real por plataforma, navegador e versão.
10. Embeddings, modelos locais, MCP e agentes locais não são requisitos do MVP.

## Escopo do MVP

- Catálogo JSON validado por schema.
- Entradas Markdown com metadados e fontes.
- Revisão imutável e hashes SHA-256.
- Cache local e atualização controlada.
- Busca lexical determinística.
- Filtros por categoria, tipo e finalidade.
- Seleção manual e preview.
- Prompt Engine reproduzível, com orçamento e sem truncamento silencioso.
- Extensão WXT + TypeScript.
- Um adaptador real inicial e um segundo para validar a independência arquitetural.
- Cópia manual e inserção revisável.
- Testes unitários, contratos e navegador.

## Modos de entrega

- `USER_PREAMBLE`: inserir no campo de mensagem do usuário.
- `MANUAL`: apresentar/copiar para inserção manual.
- `UNSUPPORTED`: nenhuma integração confiável disponível.

Não prometer canal de sistema sem API oficial que realmente o ofereça.

## Fora do MVP

- Treinamento ou execução de modelos locais.
- Ollama, CUDA, ROCm ou GPU.
- Embeddings e banco vetorial.
- Agente local com acesso ao filesystem.
- MCP obrigatório.
- Sandbox, shell e execução de comandos.
- Captura automática de conversas.
- Envio automático de mensagens.
- APIs privadas ou mecanismos internos dos provedores.

## Segurança e confiabilidade

- Permissões mínimas de navegador; preferir acesso temporário à aba ativa.
- Nenhum acesso geral ao histórico.
- Nenhuma coleta de conversas por padrão.
- Nenhuma execução de código vindo do catálogo.
- Validação de schema, revisão e hashes.
- Conteúdo renderizado como texto seguro.
- Falha fechada quando a plataforma ou o composer não forem reconhecidos.
- Nenhuma alegação de sucesso sem verificação da inserção.

## Histórico técnico preservado

A pesquisa anterior sobre agentes de engenharia, Browser–Repository Bridge, memória, Policy Engine, execução controlada, sandbox e recuperação permanece no repositório como material histórico e experimental.

Esses artefatos não são requisitos do novo MVP. Não serão apagados automaticamente. Cada componente será classificado e só será reaproveitado se houver benefício demonstrável, testes aplicáveis e compatibilidade com ADR-0005.

Documentos de referência histórica:
- [ADR-0001 — direção inicial de pesquisa](decisions/ADR-0001-research-direction.md)
- [ADR-0002 — Browser–Repository Bridge](decisions/ADR-0002-browser-repository-bridge.md)
- [ADR-0003 — segurança read-only da bridge](decisions/ADR-0003-readonly-security-gate.md)
- [Arquitetura Browser–Repository Bridge](architecture/browser-repository-bridge.md)
- [Bridge Protocol v0](architecture/bridge-protocol-v0.md)
- [Roadmap anterior](roadmap/browser-repository-bridge.md)
- [Pesquisa comparativa de bridges](research/browser-ai-bridge-comparison.md)

## Estado de implementação

A nova direção está documentada na branch de proposta. A Fase 0 documental foi registrada e os primeiros contratos JSON do Knowledge Repository foram criados. O catálogo contém cinco templates-base em status `draft`; ainda não há entradas de domínio aprovadas. Um validador JSON Schema/semântico foi adicionado. A CI do PR executou o validador com jsonschema 4.23.0 e aprovou nove testes ([run 46262204632](https://github.com/kaio2571/IARoadMap-for-Projects/actions/runs/46262204632)). Prompt Engine e extensão ainda não foram implementados. Não declarar o MVP concluído antes dos gates do roadmap.

- [Knowledge Repository](knowledge/README.md)
- [Catálogo inicial](knowledge/catalog.json)
- [Schemas](knowledge/schemas/)
- [Pesquisa de distribuição do catálogo](research/knowledge-distribution-options.md)
- [Validador do catálogo](knowledge/validate.py) e [testes](knowledge/tests/test_validate.py)

## Licença

A licença do projeto ainda precisa de decisão explícita. Até lá, verificar a licença de cada dependência e não copiar código de terceiros sem autorização adequada.
