# Padrão de engenharia frontend

**Status:** proposta técnica para revisão; ainda não é norma obrigatória autônoma.  
**Versão:** 0.1.0  
**Pesquisa consolidada em:** 2026-12-12  
**Escopo:** aplicações web, SPAs, MPAs, PWAs, extensões e interfaces frontend com estado e interação.

## 1. Objetivo e precedência

Estabelecer práticas de programação específicas de frontend que complementem, sem duplicar ou substituir:

- [Padrão-base de design para sites](web-design-standard.md), fonte canônica de composição visual, tokens e interações;
- [Roadmap de engenharia web](../roadmap/web-engineering.md), que organiza validação estática, navegador, acessibilidade, performance e segurança;
- [AIVP](artifact-intelligence-verification-protocol.md), para inspeção, execução e evidências;
- [Norma de Manipulação Inteligente de Código](intelligent-code-manipulation.md), para alterações e preservação do baseline;
- [Norma de Eficiência de Geração](generation-efficiency-standard.md), para medição de custo e desempenho.

Este documento trata principalmente de arquitetura de interface, estado, dados, acessibilidade implementável, segurança no navegador, performance e testes. Em caso de conflito, contratos de segurança, plataforma e normas canônicas existentes prevalecem. O documento não escolhe framework, biblioteca de estado, bundler ou sistema CSS por padrão.

## 2. Princípios de arquitetura frontend

### FE-001 — Organizar módulos por capacidade de produto

- Agrupar código por funcionalidade/domínio quando isso tornar coesão e propriedade mais claras; manter componentes compartilhados em uma camada identificável.
- Separar apresentação, regras de interação, acesso a dados e integração com serviços em limites explícitos, proporcionais ao tamanho da aplicação.
- Manter regras de negócio fora de componentes puramente visuais quando puderem ser testadas sem DOM.
- Evitar tanto um componente monolítico que concentre fetch, validação, estado e layout quanto abstrações genéricas sem usos reais suficientes.
- Exportar contratos públicos pequenos. Evitar imports circulares e dependência de uma funcionalidade em detalhes internos de outra.
- Modularizar quando isso reduzir acoplamento, melhorar testes, permitir carregamento seletivo ou separar um domínio que evolui independentemente.

### FE-002 — Tipos e contratos nas fronteiras

- Validar dados vindos da rede, storage, URL, postMessage, arquivos e integrações no ponto de entrada; TypeScript ou anotações estáticas não validam payload em runtime.
- Definir schemas de request/response e modelos de UI com campos opcionais, estados de erro e versões explícitos.
- Converter DTOs externos para modelos internos em uma camada de adaptação quando os formatos externos não forem bons contratos de domínio.
- Tratar incompatibilidade de versão, campo ausente, valor fora de faixa e conteúdo parcial como cenários normais de integração.
- Não espalhar casts, any ou coerções silenciosas para contornar incompatibilidades.

### FE-003 — Escolher a fonte de verdade do estado

Classificar estado antes de escolher onde armazená-lo:

| Tipo | Exemplos | Orientação |
|---|---|---|
| Estado de URL | rota, filtros compartilháveis, paginação | Usar URL quando o estado precisar ser compartilhado, recarregado ou navegável |
| Estado remoto | entidades e listas vindas da API | Cache com chave, validade, invalidação e erro explícitos |
| Estado efêmero | menu aberto, campo em edição, hover/foco | Manter próximo do componente/fluxo que o controla |
| Preferência persistente | tema, idioma, configuração local | Persistir o necessário; versionar, validar e fornecer fallback |
| Estado de formulário | valores, touched, erros, envio | Separar erro local de validação e erro retornado pelo servidor |

Não manter cópias independentes do mesmo dado remoto sem estratégia explícita de sincronização. Cache não é fonte de verdade nem autorização. Evitar persistir tokens de sessão, credenciais ou segredos em storage acessível ao JavaScript; a arquitetura de autenticação deve ser definida com o backend.

### FE-004 — Modelar estados e concorrência da interface

- Cada fluxo assíncrono deve representar estados observáveis: idle, loading, success, empty, error e, quando aplicável, partial, retrying e cancelled.
- Não representar falha como lista vazia nem sucesso parcial como sucesso total.
- Cancelar requisições obsoletas quando a intenção do usuário mudar; descartar respostas antigas que chegarem depois de respostas mais novas.
- Impedir duplicação de ações críticas durante envio e tratar double-click/replay explicitamente.
- Em fluxos com etapas, dependências ou efeitos externos, usar transições explícitas (state machine ou reducer) em vez de combinações de booleanos que permitam estados impossíveis.
- Otimismo visual só é apropriado quando a reversão for clara; exibir reconciliação ou erro quando o servidor rejeitar a mutação.
- Preservar entrada do usuário após falha de rede ou validação, sempre que seguro.

## 3. HTML semântico, acessibilidade e interação

### FE-005 — Preferir semântica nativa

- Usar elementos HTML de acordo com sua finalidade: headings hierárquicos, button para ações, anchor para navegação, form para envio, label para controles e regiões semânticas.
- Associar labels aos controles explicitamente e fornecer instruções, requisitos e mensagens de erro junto ao campo correspondente.
- Dar nome acessível a controles icon-only e estado programático a controles customizados.
- Preferir controles nativos a widgets ARIA implementados manualmente; ARIA acrescenta semântica, mas não implementa teclado, foco ou comportamento sozinho.
- Não usar elementos interativos aninhados nem eventos de mouse como único caminho para uma ação.

### FE-006 — Teclado, foco, mensagens e movimento

- Toda tarefa essencial deve ser executável por teclado, com ordem de foco previsível e indicador de foco visível.
- Gerenciar foco ao abrir/fechar diálogos, menus e painéis modais; suportar Escape quando adequado e devolver foco ao acionador.
- Mensagens de erro, sucesso e progresso que alterem a compreensão do fluxo devem ser anunciadas por tecnologia assistiva sem roubar foco indevidamente.
- Estados não podem depender somente de cor, hover ou posição.
- Respeitar prefers-reduced-motion; movimento não pode ser requisito para compreender conteúdo nem bloquear a interação.
- Testar reflow, ampliação, alvos de interação e foco não encoberto no viewport real.

### FE-007 — Critério de acessibilidade

- Usar WCAG 2.2 nível AA como alvo de engenharia para interfaces abrangidas, salvo requisito legal/contratual mais rigoroso.
- Tratar critérios WCAG como requisitos testáveis, vinculando cada defeito a critério e página/estado afetado.
- Combinar inspeção automatizada, testes de teclado, revisão com leitor de tela e avaliação humana de conteúdo e fluxo.
- Ferramentas automatizadas detectam apenas parte dos problemas; uma pontuação de ferramenta não certifica conformidade.
- Declarar conformidade somente após cobrir todos os critérios aplicáveis e registrar exceções justificadas.

Fonte normativa: [WCAG 2.2 — W3C Recommendation](https://www.w3.org/TR/WCAG/). Para formulários, usar também o tutorial WAI de [identificação e associação de labels](https://www.w3.org/WAI/tutorials/forms/labels/).

## 4. Formulários e validação de dados

### FE-008 — Feedback rápido sem confiar no cliente

- Validar localmente tipo, formato, comprimento e regras simples para orientar o usuário antes do envio.
- Repetir no servidor toda validação de segurança e regra de negócio; qualquer validação no navegador pode ser contornada.
- Renderizar mensagens específicas, próximas ao campo e associadas programaticamente.
- Preservar valores digitados após falha de rede ou validação, sempre que seguro.
- Não transformar mensagens do servidor em HTML não confiável.
- Mostrar limites, tipos permitidos, unidades e efeitos de uma ação antes da confirmação.

## 5. Performance frontend

### FE-009 — Medir antes de otimizar

Usar dados de campo e testes reproduzíveis. Quando houver dados de usuários reais, acompanhar Core Web Vitals no percentil 75 e segmentar pelo menos mobile/desktop:

| Métrica | Alvo de boa experiência |
|---|---:|
| LCP | ≤ 2,5 s |
| INP | ≤ 200 ms |
| CLS | ≤ 0,1 |

Esses valores são referências publicadas pelo web.dev, não SLA universal. Definir budgets adicionais por aplicação, dispositivo e rede a partir de baseline real.

### FE-010 — Reduzir custo da rota crítica

- Entregar o mínimo de JavaScript necessário para a primeira interação; dividir código por rota/funcionalidade quando isso reduzir trabalho inicial medido.
- Evitar hidratação, re-renderizações ou bibliotecas grandes sem benefício demonstrado.
- Priorizar recursos críticos; lazy-load é adequado para conteúdo fora da tela/abaixo da dobra, não para o principal elemento LCP.
- Reservar dimensões para imagens, fontes e embeds para evitar layout shift.
- Usar imagens responsivas, compressão e formatos adequados; definir dimensões e loading conforme posição e criticidade.
- Evitar tarefas longas na main thread; mover processamento pesado para worker quando profiling demonstrar bloqueio e a API for apropriada.
- Tratar fontes, ícones, CSS e bibliotecas de terceiros como parte do orçamento da página.
- Comparar antes/depois em mesma versão de navegador, dispositivo, viewport, rede e conjunto de interações.

Fonte de referência: [Core Web Vitals — web.dev](https://web.dev/articles/vitals).

## 6. Segurança no navegador

### FE-011 — Tratar dados e DOM como fronteira de confiança

- Tratar API, query string, fragmentos, postMessage, arquivos, storage, embeds e conteúdo do usuário como não confiáveis.
- Preferir APIs que criem nós e definam textContent a sinks de HTML. Se HTML for funcionalmente indispensável, sanitizar com política e biblioteca apropriadas e validar a origem.
- Não interpolar dados não confiáveis em scripts, CSS, URLs ou atributos sem encoding contextual.
- Não usar eval, new Function ou execução dinâmica de string para processar conteúdo de usuário.
- Aplicar política de mesma origem, CORS, CSRF e autenticação junto do backend; esconder botão ou rota na interface não substitui autorização no servidor.
- Não inserir segredos, chaves de API privadas ou tokens de longa duração no bundle frontend.
- Evitar registrar dados pessoais, tokens, conteúdo de formulários e payloads sensíveis em logs, analytics ou replay de sessão.

### FE-012 — Content Security Policy e dependências

- Para aplicações que controlam seus headers, preferir CSP estrita baseada em nonce ou hash, com teste em modo Report-Only antes de enforcement quando necessário.
- Evitar unsafe-inline e unsafe-eval; refatorar handlers inline para listeners e remover avaliação dinâmica.
- Definir object-src none e base-uri none quando compatíveis com a aplicação.
- Usar Trusted Types quando houver suporte e sinks DOM que justifiquem a defesa adicional.
- Fixar versões e lockfiles, revisar permissões e scripts de instalação, monitorar advisories e reduzir dependências transitivas.
- Recursos remotos só devem ser introduzidos com razão documentada, origem confiável, política CSP e integridade apropriada quando suportada.

Referência técnica: [MDN — Practical implementation guides: CSP](https://developer.mozilla.org/en-US/docs/Web/Security/Practical_implementation_guides/CSP).

## 7. Estratégia de testes frontend

### FE-013 — Testar contratos e comportamento por nível

1. **Unitário:** funções puras, formatadores, reducers, seletores, regras de validação e máquinas de estado.
2. **Componente:** interação acessível, estado de formulário, loading/empty/error, teclado e feedback.
3. **Integração:** chamadas de API, cache, roteamento e adaptação de payloads.
4. **End-to-end:** jornadas críticas no navegador, incluindo autenticação, falhas de rede, refresh, navegação e concorrência.
5. **Acessibilidade:** automação (por exemplo, axe-core) combinada com revisão manual, teclado e leitor de tela.
6. **Visual:** snapshots com baseline revisado e viewport/browser fixos; diferenças por conteúdo dinâmico devem ser controladas sem mascarar regressões.
7. **Performance:** medir Web Vitals, long tasks, carregamento de rotas e tamanho de assets em ambiente descrito.

- Selecionar elementos por role, nome acessível e contrato visível, não por classes internas frágeis.
- Cobrir sucesso, erro, vazio, limite, cancelamento, duplo envio, resposta fora de ordem e sessão expirada.
- Testar compatibilidade nos navegadores declarados pelo produto; não inferir suporte universal pelo Chromium.
- Um teste verde comprova apenas o comportamento coberto naquele snapshot.

## 8. Gate de aceitação frontend

Uma mudança frontend deve trazer evidência proporcional ao risco para:

- [ ] contratos de dados e limites entre módulos;
- [ ] estados loading, empty, error, success e cancelamento aplicáveis;
- [ ] semântica HTML, labels, nomes acessíveis e navegação por teclado;
- [ ] layout responsivo e tema/redução de movimento quando aplicável;
- [ ] segurança de DOM, validação, CSP e exposição de segredos;
- [ ] Core Web Vitals/baseline quando a mudança afetar carregamento ou interação;
- [ ] testes unitários, componente, integração e browser adequados;
- [ ] inspeção pós-alteração, diffs e artefatos vinculados ao commit.

Não exigir todos os níveis para alterações triviais de texto ou documentação; registrar a não aplicabilidade. Não declarar WCAG, segurança ou performance como aprovadas sem a verificação correspondente.

## 9. Anti-padrões a evitar

- lógica de negócio acoplada ao DOM e difícil de testar;
- uma store global para todo estado, sem escopo nem invalidação;
- validação exclusivamente no cliente;
- autorização baseada em elementos ocultos ou botões desabilitados;
- HTML vindo de API inserido diretamente no DOM;
- retry infinito em eventos de interface;
- spinner sem timeout, cancelamento ou mensagem de falha;
- bundle pesado antes da primeira interação sem benefício medido;
- snapshots que mascaram mudanças dinâmicas importantes;
- declarar acessibilidade ou responsividade pela aparência isolada.

## 10. Referências técnicas consultadas

Pesquisa consolidada em 2026-12-12. Ver também [registro de pesquisa frontend/backend](../research/frontend-backend-engineering-practices-2026-12-12.md).

- W3C — [WCAG 2.2](https://www.w3.org/TR/WCAG/), Recommendation.
- W3C WAI — [Labeling Controls](https://www.w3.org/WAI/tutorials/forms/labels/).
- web.dev — [Core Web Vitals](https://web.dev/articles/vitals).
- MDN — [Content Security Policy implementation](https://developer.mozilla.org/en-US/docs/Web/Security/Practical_implementation_guides/CSP).

As referências sustentam requisitos específicos. A decomposição de módulos, estados e gates FE-001–FE-013 é uma síntese de engenharia proposta para o IA Roadmap, não uma transcrição de um único padrão externo.
