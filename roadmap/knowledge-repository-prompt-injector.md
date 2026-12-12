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

- Criar extensão WXT + TypeScript.
- Implementar popup com uma única ação primária explícita para executar análise, recuperação, composição e inserção verificada.
- Executar a seleção automática das regras pelo agente; manter pesquisa e seleção manual do catálogo como complemento opcional.
- Apresentar preview integral e fallback de cópia manual por seleção de texto, sem botão de ação separado.
- Carregar e validar o agente ao abrir o popup, mas não ler nem alterar o composer antes do clique explícito.
- Escolher primeiro alvo de plataforma por teste de viabilidade.
- Criar adaptador isolado, com leitura do rascunho e substituição condicionada à comparação do texto original.
- Não implementar envio automático.

**Gate:** inserção real e verificada, com fallback manual, em um navegador e uma plataforma declarados.

## Fase 5 — Atualização e cache

- Definir distribuição por revisão imutável.
- Implementar download e validação atômica.
- Implementar cache local.
- Implementar last-known-good.
- Implementar aviso de versão desatualizada.
- Testar falha de rede, arquivo ausente, hash divergente e catálogo incompleto.

**Gate:** nenhuma atualização inválida substitui a última versão íntegra.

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
