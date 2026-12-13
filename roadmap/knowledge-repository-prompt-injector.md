# Roadmap — Knowledge Repository & Universal Prompt Injector

- Data: 2026-11-29
- ADR principal: ADR-0005
- Arquitetura canônica: knowledge-repository-prompt-injector.md
- Status: reorientação documental em andamento; produto ainda não implementado.

## Objetivo

Disponibilizar conhecimento padronizado e versionado para diferentes IAs acessadas pelo navegador, por meio de pesquisa, composição determinística de contexto e inserção revisável em interfaces suportadas.

## Regras de execução

- Inspecionar estado real antes de alterar.
- Trabalhar em branch própria; não modificar main diretamente.
- Não fazer merge sem pedido explícito.
- Uma etapa só avança com artefatos, critérios e evidências.
- Preservar protótipos e histórico até concluir análise de dependências.
- Não adicionar mecanismo ao MVP sem necessidade demonstrada.
- Não declarar suporte de plataforma sem teste real por navegador/versão.
- Não enviar mensagens automaticamente.
- Tratar todo conteúdo do catálogo como dado, nunca como código executável ou autoridade de permissão.

## Classificação do trabalho anterior

| Componente anterior | Destino |
|---|---|
| README e arquitetura de agente de engenharia | Histórico de pesquisa; retirar do objetivo principal |
| ADR-0001 runtime de engenharia | Supersedido como direção do produto |
| ADR-0002 Browser–Repository Bridge | Histórico; manter somente padrões úteis de adaptadores |
| ADR-0003 read-only broker | Histórico; controles de segurança reaproveitáveis |
| Bridge Protocol v0 | Não necessário no MVP |
| Policy Engine / Prompt Assembler | Auditar e simplificar; possível base do Prompt Engine |
| Context Memory Engine | Fora do MVP; preservar como protótipo experimental |
| Benchmark de retrieval | Pesquisa experimental; não é gate do MVP |
| Ollama Embedding Adapter | Fora do MVP |
| Execution Control / Loop Guard | Ferramentas internas de qualidade; não funcionalidade do produto |
| Evidence Authority / Runner / Sandbox | Fora do MVP; preservar sem integrar |
| Threat model da bridge | Referência histórica; extrair ameaças aplicáveis à extensão |

Não apagar protótipos nesta fase. Uma remoção exige inventário de dependências, justificativa e alteração separada.

## Fase 0 — Reorientação documental

- [x] Proposta arquitetural 2.0 definida.
- [x] Repositório e PR #2 inspecionados.
- [ ] Registrar ADR-0005.
- [ ] Publicar arquitetura canônica do novo produto.
- [ ] Publicar este roadmap.
- [ ] Atualizar README.
- [ ] Adicionar índice de documentos e esclarecer o status dos documentos históricos.
- [ ] Conferir links, nomes e consistência entre documentos.

**Gate:** objetivo, escopo, não objetivos, arquitetura, modos de entrega e critérios do MVP não se contradizem.

## Fase 1 — Knowledge Repository

- [x] Definir JSON Schema inicial para catálogo, entrada e registro de fontes.
- [x] Criar scaffold do catálogo e registro de fontes vazios.
- [x] Definir convenção inicial de IDs, tipos, status e caminhos relativos.
- [ ] Fechar taxonomia inicial com categorias reais.
- [x] Criar cinco templates-base de instrução em status `draft` para exercitar o catálogo.
- [ ] Definir o primeiro domínio de conhecimento e aprovar 5–10 entradas reais e representativas.
- [x] Implementar validador JSON Schema e validações semânticas (IDs únicos, referências de fontes, paths confinados e arquivos existentes).
- [x] Implementar verificação SHA-256 por conteúdo.
- [x] Criar nove testes com fixture válida, aprovação sem verificação, IDs duplicados, fonte desconhecida, hash divergente, path traversal e symlink escape.
- [x] Executar e aprovar a suíte em CI ([run 46262204632](https://github.com/kaio2571/IARoadMap-for-Projects/actions/runs/46262204632)).
- [x] Registrar pesquisa documental das opções raw content, GitHub REST e GitHub Pages. (O spike de rede permanece pendente.)
- [ ] Definir publicação por commit imutável e estratégia de bundle após o spike.

**Dependência humana identificada:** selecionar o primeiro domínio/conjunto de conhecimento para que as entradas sejam reais, e não conteúdo inventado para preencher o catálogo.

**Gate:** catálogo validado, conteúdo rastreável e pacote reproduzível. Estado atual: contratos JSON, scaffolds, validador e testes unitários foram adicionados; CI aprovada no run 46262204632: validador executado com jsonschema 4.23.0, catálogo válido (5 entradas, 6 fontes) e 9 testes aprovados. Catálogo permanece vazio e não há conteúdo de domínio aprovado. A distribuição foi pesquisada documentalmente, mas o fetch cross-origin ainda precisa de protótipo em Firefox/Chromium.

## Fase 2 — Knowledge Selector

- Implementar normalização Unicode.
- Implementar busca por título, descrição, tags e keywords.
- Implementar filtros de categoria, tipo, finalidade e status.
- Definir ranking lexical determinístico.
- Implementar seleção manual.
- Criar corpus de consultas representativas em português e inglês.
- Medir precisão, cobertura e falsos positivos.

**Gate:** resultados determinísticos, explicáveis e suficientes para o corpus inicial. Se falhar, ajustar taxonomia e lexical antes de avaliar embeddings.

## Fase 3 — Prompt Engine

- Definir perfis de composição.
- Implementar ordenação determinística.
- Implementar deduplicação.
- Implementar orçamento e prioridade obrigatória/opcional.
- Implementar pacote de contexto com IDs, hashes, revisão e digest.
- Implementar preview.
- Testar conteúdo conflitante, desatualizado e excessivo.

**Gate:** mesma entrada e configuração geram o mesmo pacote; nenhuma omissão ou truncamento silencioso.

## Fase 4 — Browser Injector

- [x] Popup Manifest V3 com uma única ação primária explícita para análise, recuperação, composição e inserção verificada.
- [x] Seleção automática do roteador; seleção manual do catálogo permanece complementar e opcional.
- [x] Prévia integral e fallback de cópia manual.
- [x] Carregamento/validação do agente sem ler o composer até o clique explícito.
- [x] Adaptador isolado para leitura do rascunho e substituição condicionada à comparação do texto original.
- [x] Ausência de envio automático.
- [ ] Homologação física no Firefox e no composer real do ChatGPT, incluindo alterações concorrentes e recuperação.

**Estado v0.8.0:** extensão ampliada para FCI de todo o snapshot Git-tracked, manifesto verificável e injeção em lotes retomáveis. A revisão está em branch experimental; CI desta revisão e homologação física no Firefox/ChatGPT pendentes.

**Gate:** permanece aberto até inserção real e verificada com fallback manual em Firefox e ChatGPT declarados.

## Fase 5 — Atualização e ingestão integral

- [x] Fixar distribuição e leitura em commit SHA e Git tree SHA imutáveis.
- [x] Consultar HEAD da main em intervalo de cinco minutos enquanto o Firefox está ativo.
- [x] Forçar verificação do HEAD ao acionar a análise, bloqueando inserção quando a revisão atual não puder ser confirmada.
- [x] Enumerar todas as entradas Git-tracked do Git tree recursivo e criar manifesto por snapshot.
- [x] Baixar archive do commit imutável e conferir paths, tipos, Git blob SHA-1 e SHA-256.
- [x] Incluir conteúdo textual UTF-8 integral em chunks determinísticos, com offsets explícitos.
- [x] Incluir os bytes de blobs binários/indecodificáveis em Base64 reversível com hashes; registrar symlinks, submódulos e LFS pointers sem seguir conteúdo externo.
- [x] Mascarar padrões conhecidos de credenciais e manter hashes original/exportado.
- [x] Injetar sequencialmente, preservar checkpoint e exigir confirmação manual entre os lotes.
- [x] Anexar a tarefa original somente no lote final.
- [ ] Validar execução automatizada de FCI, retomada, limites e erros na CI desta revisão.
- [ ] Homologar envio manual de todos os lotes no Firefox e ChatGPT reais.

**Limites do FCI v0.8.0:** a cobertura é sobre o Git tree remoto, não arquivos locais untracked/ignored. Bytes binários/indecodificáveis são incluídos em Base64 (até 16 MiB acumulados), mas não como anexos multimodais nativos; destinos de symlinks, conteúdo de submódulos e objetos LFS externos não são expandidos. O limite é medido em caracteres, não tokens reais. A extensão não consegue provar processamento ou retenção do contexto pela IA-alvo.

**Gate:** CI automatizada aprovada, sequência de lotes e erros coberta por testes, seguida de homologação física no Firefox/ChatGPT.

## Fase 6 — Segunda plataforma e compatibilidade

- Implementar segundo adaptador independente.
- Testar Firefox e Chromium.
- Publicar matriz de compatibilidade por plataforma, navegador e versão.
- Implementar detecção de quebra e fallback.
- Testar composer ausente, DOM alterado e inserção parcial.

**Gate:** adaptadores isolados, sem assumir DOM universal.

## Fase 7 — Qualidade, distribuição e maturidade

- Auditar permissões da extensão.
- Auditar dependências e licença.
- Automatizar testes unitários e de contrato.
- Automatizar build para navegadores suportados.
- Documentar instalação e atualização.
- Criar política de release e versionamento do catálogo.
- Definir telemetria somente se necessária, opt-in e sem conteúdo de conversa.
- Executar testes de usabilidade e compatibilidade.

**Gate final:** MVP reproduzível, documentado, testado, seguro dentro dos limites declarados e com limitações explícitas.

## Critérios de aceitação do MVP

1. Catálogo público versionado.
2. Schema validado.
3. Pelo menos cinco entradas aprovadas e rastreáveis.
4. Busca lexical e filtros funcionais.
5. Seleção manual.
6. Prompt Engine determinístico.
7. Preview do pacote.
8. Digest e proveniência verificáveis.
9. Cache íntegro e atualização controlada.
10. Extensão com permissões mínimas.
11. Pelo menos um adaptador real com inserção verificada.
12. Fallback manual.
13. Nenhum envio automático.
14. Testes unitários e de contrato aprovados.
15. Documentação e matriz de suporte atualizadas.

## Bloqueios que exigem intervenção humana

- escolha de identidade visual final;
- decisão de publicação/distribuição que envolva conta ou credencial privada;
- licença final do projeto;
- aprovação de permissões que excedam o mínimo necessário;
- seleção de plataforma prioritária se os testes de viabilidade resultarem equivalentes e houver preferência de produto.

As demais etapas devem avançar autonomamente quando forem seguras e reversíveis.
