# Padrão-base de design para sites

**Status:** norma canônica obrigatória para engenharia, composição visual e validação de sites do ecossistema.  
**Referência visual-base:** [`references/web-design/exemplo.html`](../references/web-design/exemplo.html), HTML fornecido pelo usuário e capturado da página [LobeHub — Coleção de ícones](https://lobehub.com/pt-BR/icons).  
**Regra central:** aplicar a linguagem visual do ecossistema com decisões rastreáveis; exigir fidelidade estrutural estrita somente quando a tarefa for reproduzir uma referência.  
**Natureza:** reconstrução independente de padrões observados, sem copiar código, marca, logotipo, conteúdo proprietário ou identidade de terceiros.

## Objetivo

Estabelecer uma linguagem visual consistente, legível, responsiva, acessível e verificável para sites do ecossistema. A referência versionada define a linguagem visual-base, mas não é um wireframe universal nem determina que todo produto tenha catálogo, hero, painel lateral ou rodapé idênticos. O resultado deve ser adequado à tarefa, ao conteúdo e às restrições reais do produto.

## Escopo e precedência

Aplicar esta norma a todo HTML, CSS, JavaScript e interface web criado ou alterado no ecossistema. Antes da implementação, classificar a tarefa:

1. **Reprodução baseada em referência:** quando o usuário solicitar reconstrução, equivalência visual ou uso explícito de uma referência, aplicar integralmente o perfil de fidelidade e a matriz de `web-design-reference-spec.md`.
2. **Novo site ou produto:** aplicar os princípios visuais, tokens, acessibilidade, interação e qualidade desta norma. Usar `exemplo.html` como linguagem visual-base, mas escolher a composição das áreas conforme as funções reais do produto; não copiar a anatomia da página-fonte por obrigação.
3. **Manutenção de site existente:** preservar o baseline funcional e visual aprovado. Alterar somente o escopo solicitado; registrar regressões e não introduzir redesign não solicitado.
4. **Referência explícita do usuário:** uma referência de design fornecida ou escolhida para a tarefa prevalece sobre a referência-base do repositório quanto à composição visual. Os contratos de acessibilidade, segurança, proveniência e validação continuam obrigatórios.

Em todos os perfis, separar evidência, requisito funcional, adaptação, hipótese e lacuna. Uma preferência estética do agente nunca substitui um requisito documentado.

## Perfil A — reconstrução baseada em evidências

Aplicar esta seção quando a tarefa exigir reproduzir ou adaptar uma referência visual específica. Não usar este perfil para impor um layout de catálogo a produtos cuja função não o exige.

Esta seção tem prioridade sobre preferências estéticas próprias do agente ou do desenvolvedor.

1. **Não interpretar livremente.** Não substituir a referência por um layout autoral, por um template genérico ou por uma estética que o agente considere equivalente.
2. **Inspecionar antes de construir.** Abrir e analisar o HTML de referência e os recursos associados disponíveis. Não se basear somente em uma descrição textual, lembrança, screenshot isolado ou resumo anterior.
3. **Extrair evidências concretas.** Identificar hierarquia e ordem das regiões, estrutura do cabeçalho, largura e alinhamento dos containers, composição do hero, tipografia, escalas, espaçamentos, grids, cartões, bordas, raios, superfícies, sombras, divisores, controles, estados, rodapé, responsividade e comportamento de tema.
4. **Registrar a origem das decisões.** Para cada padrão visual relevante, apontar o elemento, regra CSS, token, classe, breakpoint ou comportamento observado que o fundamenta. Separar claramente:
   - **Evidência:** observação direta no HTML/CSS fornecido;
   - **Adaptação funcional:** mudança necessária para acomodar o conteúdo e as tarefas do novo produto;
   - **Lacuna:** detalhe não comprovado pela fonte, que precisa ser medido, testado ou explicitamente decidido.
5. **Preservar a composição reconhecível.** Reproduzir a organização visual e o ritmo da referência. Alterar textos, dados, imagens e funções para o domínio do novo site, mas não reorganizar livremente a página nem trocar componentes por alternativas autorais sem justificativa funcional documentada.
6. **Não confundir conteúdo com estrutura.** O conteúdo do LobeHub não deve ser copiado. O que deve ser preservado é o padrão de construção observado: hierarquia, composição, densidade, alinhamento, proporções, tratamentos visuais e interações.
7. **Não inventar elementos decorativos.** Gradientes, brilhos, ilustrações, animações, cores, efeitos ou componentes ausentes da evidência não devem ser adicionados por preferência pessoal. Só incluir quando a função do produto exigir e documentar a razão.
8. **Não declarar fidelidade sem comparação.** Antes de concluir, comparar a implementação com o HTML de referência em viewport equivalente, revisar desktop e mobile e registrar diferenças intencionais.
9. **Não substituir a fonte por memória.** Abrir diretamente `references/web-design/exemplo.html` no checkout do repositório antes de iniciar. Se o arquivo não estiver disponível, informar a limitação e não alegar reprodução fiel.
10. **A referência não é um kit de código para copiar.** Não reutilizar bundles, scripts, CSS compilado, componentes internos, conteúdo, logos ou assets proprietários do site de origem. Reconstruir os padrões de forma independente e respeitar licenças e marcas.

### Evidências observadas no `exemplo.html`

A inspeção direta do arquivo fornecido identificou, entre outros elementos:

- navegação superior horizontal com marca, grupos de navegação e ação principal;
- hero centralizado, com texto de contexto, título de grande hierarquia e descrição;
- controles de demonstração/instalação apresentados em grupos próximos ao conteúdo;
- catálogo dividido em seções por provedor, com títulos de seção e cartões de ícones;
- alternância de apresentação colorida/monocromática e controles de tema claro/escuro;
- superfícies neutras, divisores discretos e uso de cores de marca nos próprios ícones;
- rodapé extenso com grupos de links;
- regras responsivas observadas em breakpoints de aproximadamente 480 px, 576 px e 992 px, incluindo alterações de navegação, tipografia, espaçamento e direção dos layouts.

Essas observações são evidências estruturais do arquivo fornecido, não uma especificação completa de todos os tokens internos do LobeHub. Valores não identificados com segurança devem permanecer como lacunas, não ser inventados como se fossem extraídos da fonte.

## Fontes obrigatórias de ícones do ecossistema

Quando uma interface precisar de ícones, os agentes devem usar primeiro os recursos locais já catalogados neste repositório. Não desenhar logos substitutos, não usar emojis como substitutos de marcas e não buscar outra biblioteca antes de verificar as fontes canônicas.

### Prioridade 1 — logos de provedores, modelos e produtos de IA

- Diretório canônico: `resources/icon-libraries/provider-icons/`.
- Instruções e inventário: [provider-icons/README.md](../resources/icon-libraries/provider-icons/README.md).
- Usar o SVG local correspondente ao provedor, modelo, produto ou plataforma.
- Conferir o nome e a correspondência semântica; nunca usar o logo de uma empresa para representar outra.
- Preferir o ativo local em vez de imagens remotas, hotlinks ou CDN.
- Se não houver correspondência, registrar a ausência e só então procurar uma fonte oficial ou alternativa autorizada.

### Prioridade 2 — ícones gerais de interface

- Consultar [Catálogo de bibliotecas de ícones](../resources/icon-libraries/README.md).
- A coleção Font Awesome 4.7.0 é complementar e deve ser usada para ícones genéricos de interface quando adequada.
- Não usar Font Awesome para substituir um logo específico de provedor/modelo que exista na coleção canônica.

### Regras de integridade dos ícones

1. Preservar proporção, viewBox, cores e identidade do SVG original, salvo necessidade técnica justificada.
2. Não redesenhar, recolorir ou simplificar marcas de forma que altere seu reconhecimento.
3. Não inventar ícones para preencher lacunas. Usar fallback neutro e documentar a ausência.
4. Não carregar por CDN um ativo que já esteja disponível localmente.
5. Preservar atribuição, licença, avisos e proveniência de cada coleção; a presença no repositório não significa autorização irrestrita de redistribuição.
6. Verificar legibilidade em tamanhos pequenos, contraste e comportamento nos temas claro/escuro.
7. Para ícones funcionais sem logo de marca, usar a biblioteca geral local e manter consistência de estilo, tamanho e espessura.

## Princípios visuais

1. **Minimalismo funcional:** priorizar conteúdo, hierarquia e ações; evitar decoração sem função.
2. **Neutros como base:** fundos claros e escuros, superfícies discretas e contraste legível.
3. **Destaques controlados:** usar a cor de acento em ações primárias, foco e estados importantes, sem colorir toda a interface.
4. **Profundidade sutil:** bordas finas, sombras leves, transparência e blur apenas quando melhorarem a hierarquia.
5. **Ritmo consistente:** espaçamento, alinhamento, raios e alturas de controles padronizados.
6. **Tipografia hierárquica:** títulos fortes e compactos; corpo confortável, com line-height generoso.
7. **Responsividade real:** adaptar navegação, grids, espaçamento e controles a telas pequenas.
8. **Acessibilidade:** contraste adequado, foco visível, navegação por teclado, estados não dependentes somente de cor e respeito a `prefers-reduced-motion`.
9. **Tema persistente:** suportar claro e escuro, respeitando a preferência do sistema quando não houver escolha explícita.
10. **Identidade independente:** usar o padrão como fundação, sem copiar logotipos, textos, ilustrações ou elementos distintivos do LobeHub.

## Paleta e tokens

A referência observada utiliza fundo claro próximo de `#f8f8f8`, fundo escuro `#000000`, superfícies e textos semânticos, além de acentos violeta e detalhes dourados discretos. O violeta observado em efeitos inclui `#7c5cff` e `#a996ff`. Os demais tons devem ser calibrados por contraste e consistência em cada produto, não inferidos como valores oficiais do LobeHub.

| Token | Tema claro | Tema escuro | Uso |
|---|---|---|---|
| `--color-bg` | `#f8f8f8` | `#000000` | Fundo principal |
| `--color-surface` | superfície clara | superfície escura elevada | Cards, painéis e menus |
| `--color-surface-muted` | preenchimento neutro claro | preenchimento neutro escuro | Áreas secundárias |
| `--color-text` | texto escuro | texto claro | Conteúdo principal |
| `--color-text-muted` | texto secundário | texto secundário | Metadados e descrições |
| `--color-border` | borda neutra clara | borda neutra escura | Divisórias e contornos |
| `--color-accent` | `#7c5cff` | `#a996ff` | Ações primárias, foco e seleção |
| `--color-accent-soft` | violeta translúcido | violeta translúcido | Realces e estados sutis |
| `--color-gold-glow` | dourado translúcido | dourado translúcido | Decoração ambiental opcional |
| `--color-success/warning/danger` | semânticos | semânticos | Estados operacionais |

Os nomes dos tokens são o contrato estável. Componentes não devem codificar cores diretamente quando existir um token semântico equivalente. A implementação deve verificar contraste WCAG.

## Perfil visual opcional — Glassmorphism cinematográfico

O glassmorphism cinematográfico é um perfil visual **opt-in**, não uma regra universal nem uma substituição da base neutra do Roadmap. Ativar somente quando houver solicitação explícita ou requisito de produto; a função, a legibilidade e a acessibilidade prevalecem sobre a intensidade do efeito.

O perfil formaliza transparência em níveis, tokens neutros e estados semânticos (atenção/amarelo, risco/vermelho, benefício/verde), ícones acompanhados de texto, header fixo quando adotado, reflexo recortado pela geometria dos cards, animações opcionais e fallbacks para redução de movimento/transparência e ausência de blur.

- [Especificação normativa G-01 a G-17](glassmorphism-visual-profile.md).
- [Exemplo executável Glass UI](../examples/glassmorphism/index.html).
- [Documentação e evidências do exemplo](../examples/glassmorphism/README.md).

A adoção deve seguir o perfil completo e seus critérios de contraste real, reflow, teclado/foco e custo gráfico. Não inferir conformidade WCAG nem desempenho de produção somente pela demonstração.

## Tipografia e layout

- Usar uma família sans-serif legível, com fallbacks do sistema.
- Títulos com peso 650–750, line-height compacto e letter-spacing levemente negativo quando apropriado.
- Corpo entre 14–16 px como referência inicial; textos de apresentação podem ser maiores.
- Container de conteúdo com largura máxima aproximada de 1140–1200 px.
- Navegação superior discreta, com superfície translúcida/blur opcional e foco visível.
- Grid fluido; cards com padding consistente, borda sutil e raio médio/grande.
- Separadores finos e gradientes discretos, sem excesso de linhas ou sombras.

## Componentes-base

- **Header:** marca do produto, navegação objetiva, ações e alternância de tema.
- **Hero:** título de alta hierarquia, descrição curta e ações primária/secundária.
- **Cards:** superfície neutra, borda discreta, raio consistente e hover moderado.
- **Botões:** alturas consistentes, estados hover/active/disabled e foco evidente.
- **Inputs:** rótulos claros, estados de validação e mensagens de erro próximas ao campo.
- **Badges:** uso restrito a status ou categorias úteis.
- **Dividers:** linhas sutis, sem competir com o conteúdo.
- **Footer:** navegação complementar, status e informações legais.

## Navegação, escrita e composição de áreas

### Navegação minimalista
- Mostrar primeiro apenas as rotas e ações realmente necessárias ao fluxo principal.
- Preferir rótulos curtos, nomes reconhecíveis pelo usuário e agrupamentos objetivos.
- Evitar itens duplicados, menus excessivamente profundos, barras com muitos controles e navegação que obrigue o usuário a memorizar caminhos.
- Manter a localização atual e a hierarquia compreensíveis. Recursos secundários podem ficar em menus ou áreas de detalhes, mas sem esconder destinos essenciais.
- Em telas pequenas, preservar as mesmas tarefas essenciais com navegação compacta, sem retirar funcionalidades importantes.

### Detalhes avançados sob demanda
- Informações técnicas, opções avançadas, metadados extensos e explicações secundárias devem iniciar recolhidos quando não forem necessários à tarefa mais comum.
- O controle de expansão deve usar o rótulo discreto **“Mostrar detalhes”**. Ao expandir, trocar para **“Ocultar detalhes”** ou fornecer estado equivalente claramente anunciado.
- O conteúdo deve estar disponível por teclado e toque, ter estado acessível e não depender de hover.
- O rótulo pode ser visualmente pequeno, mas a área acionável deve ter tamanho adequado para toque e foco claramente visível.
- Não esconder avisos críticos, decisões irreversíveis, preço/condições essenciais ou informações necessárias para concluir a ação principal.

### Regra editorial dos terços
Aplicar uma estrutura de escrita em três níveis semânticos:
1. **Mensagem principal:** título ou frase de abertura que identifica o assunto/benefício.
2. **Contexto:** descrição de tamanho médio que explica o que é, para quem serve ou por que importa.
3. **Aprofundamento:** conteúdo da área, exemplos, dados, instruções ou ações necessárias.

A regra dos terços é uma diretriz de hierarquia e ritmo, não uma quota rígida de palavras nem a obrigação de produzir três parágrafos em toda situação. O texto deve permitir leitura em varredura: ideia principal primeiro, contexto em seguida e detalhe depois. Evitar introduções longas, frases redundantes e blocos densos sem subtítulos.

### Separação e identidade das áreas
- Diferenciar áreas por superfícies e tons discretamente distintos, próximos aos tokens de fundo e superfície do tema. A diferença deve orientar a leitura sem criar uma colcha de cores ou competir com o conteúdo.
- Cada área pode apresentar um ícone discreto e semanticamente correto junto de seu título. O ícone reforça reconhecimento; não substitui o título nem deve competir em tamanho com a informação.
- Toda área segue uma hierarquia reconhecível: ícone + título destacado; descrição de tamanho médio logo abaixo; conteúdo começa abaixo da descrição.
- Selecionar a construção do layout conforme a função real da área: comparação, catálogo, painel de indicadores, tutorial, formulário ou conteúdo editorial podem ter composições diferentes.
- Evitar repetir indiscriminadamente a mesma disposição de cards, colunas ou painéis em todas as áreas. Variedade deve ser funcional, não decorativa.
- Dentro de uma mesma área, blocos equivalentes devem compartilhar estrutura, dimensões relativas, tipografia, espaçamento, alinhamento e estados. Não introduzir variações aleatórias entre itens irmãos.
- Manter tokens, cores, bordas, foco, ícones e semântica coerentes em todo o site, mesmo quando a composição das áreas variar.

## Movimento e interação

Os comportamentos abaixo são requisitos explícitos para novos sites e interfaces do ecossistema:

### Abertura animada de interfaces laterais
- Menus laterais, painéis auxiliares e flyouts devem abrir com transição perceptível de opacidade e deslocamento curto a partir da lateral correspondente.
- Em desktop, o hover em toda a região acionadora/contêiner deve revelar o painel; o ponteiro deve conseguir atravessar do acionador até o painel sem que ele feche no caminho.
- A mesma interface deve abrir por foco de teclado e por clique/toque. Hover nunca pode ser a única forma de acesso.
- Fechamento por Escape, clique externo e retorno de foco devem existir quando o padrão de componente exigir.
- Duração de referência: 180–260 ms, com easing suave. Evitar movimento grande, atraso que torne a interface lenta ou animação que altere o fluxo do documento.

### Destaque contextual de cards
- Quando houver vários cards próximos em uma grade, o card sob hover ou foco deve se destacar em relação aos vizinhos por elevação sutil, contorno/acento e sombra coerente com o tema.
- Os cards vizinhos podem perder um pouco de ênfase, mas nunca ficar ilegíveis, desaparecer ou deixar de ser operáveis.
- O destaque deve usar `transform` e propriedades visuais, sem alterar dimensões do grid nem deslocar os demais cards.
- O mesmo destaque deve estar disponível via `:focus-within`; em telas sensíveis ao toque não simular hover persistente.

### Seleção textual e realce do navegador
- Não permitir seleção acidental em elementos exclusivamente decorativos, ícones, barras de controle e rótulos puramente funcionais, usando `user-select: none` de forma localizada.
- Personalizar `::selection` e `::-moz-selection` com o acento suave do tema para evitar o azul padrão destoante.
- Preservar seleção e cópia em parágrafos, descrições, documentação, código, snippets, inputs, textareas e conteúdo editável.
- Em controles móveis, `-webkit-tap-highlight-color` pode remover o flash azul de toque; isso não substitui o tratamento de seleção textual.
- Não aplicar `user-select: none` indiscriminadamente ao `body` ou a todos os descendentes.

### Regras transversais
- Transições curtas e discretas (aproximadamente 150–250 ms).
- Animar apenas propriedades necessárias; nunca usar `transition: all` como atalho.
- Blur e transparência devem ter fallback sólido e não prejudicar legibilidade.
- Respeitar `prefers-reduced-motion`, reduzindo ou removendo deslocamentos e transições não essenciais.
- Foco de teclado deve ser tão visível quanto hover. Nunca remover `:focus-visible` para eliminar contornos.
- A interface lateral e o destaque de cards devem continuar compreensíveis quando hover não existir.
- Consulte a seção 5.1 de [especificação detalhada](web-design-reference-spec.md) para exemplos CSS e testes.

## Implementação de referência

Centralizar os tokens em CSS custom properties e selecionar o tema por atributo, por exemplo `data-theme="light|dark"`. Persistência de preferência, detecção do tema do sistema e troca de tema devem ser implementadas pelo produto.

```css
:root,
[data-theme="light"] {
  color-scheme: light;
  --color-bg: #f8f8f8;
  --color-surface: #ffffff;
  --color-surface-muted: #f1f1f1;
  --color-text: #171717;
  --color-text-muted: #666666;
  --color-border: rgba(0, 0, 0, 0.10);
  --color-accent: #7c5cff;
  --color-accent-soft: rgba(124, 92, 255, 0.10);
}

[data-theme="dark"] {
  color-scheme: dark;
  --color-bg: #000000;
  --color-surface: #111111;
  --color-surface-muted: #1b1b1b;
  --color-text: #f5f5f5;
  --color-text-muted: #a3a3a3;
  --color-border: rgba(255, 255, 255, 0.12);
  --color-accent: #a996ff;
  --color-accent-soft: rgba(169, 150, 255, 0.14);
}

body {
  background: var(--color-bg);
  color: var(--color-text);
  font-family: Inter, ui-sans-serif, system-ui, sans-serif;
}
```

Os valores de superfícies e texto acima são uma base de implementação proposta para o ecossistema, não uma extração literal dos tokens internos do LobeHub. Ajustar os valores após teste visual e auditoria de contraste.

## Contrato universal de engenharia HTML/CSS/JavaScript

Estes requisitos se aplicam a qualquer página do ecossistema, independentemente do perfil visual:

1. **HTML semântico:** declarar `<!doctype html>`, idioma em `html[lang]`, `charset`, `viewport`, título único e landmark `main`. Usar headings em ordem lógica; links navegam, botões executam ações e controles nativos têm nomes acessíveis.
2. **Acessibilidade desde a estrutura:** texto alternativo para imagens informativas; `alt=""` para imagens decorativas; labels programáticos para controles; nomes para links/botões; foco visível; operação por teclado; estados ARIA sincronizados com o estado real; não depender apenas de cor ou hover.
3. **CSS previsível:** tokens semânticos, layout fluido, breakpoints orientados ao conteúdo, ausência de overflow horizontal em 320 CSS px, zoom de 200% e texto longo. Não usar `transition: all`; limitar `user-select: none` ao chrome não textual; respeitar `prefers-reduced-motion`.
4. **JavaScript robusto:** controles com estado explícito, feedback de loading/sucesso/erro/vazio quando aplicável, prevenção de duplo envio, cancelamento/timeout para operações assíncronas, tratamento de falha e ausência de dependência de hover.
5. **Segurança:** rejeitar URLs `javascript:`; escapar dados não confiáveis antes de inserir HTML; preferir APIs DOM seguras; não inserir secrets no cliente; justificar scripts/estilos externos, fixar versões e usar SRI quando aplicável; links `target="_blank"` devem proteger a relação com a janela de origem.
6. **Ativos e licenças:** priorizar bibliotecas locais canônicas, verificar correspondência, origem, versão e licença; não hotlinkar ativos locais nem copiar recursos da referência sem autorização.
7. **Desempenho:** evitar trabalho síncrono desnecessário, imagens sem dimensões/alternativas, dependências redundantes, bundles excessivos e animações que causem layout shift. Medir no navegador; não estimar performance a partir do tamanho do HTML.
8. **Resiliência:** a página deve preservar conteúdo e tarefas essenciais em falhas de rede, armazenamento, clipboard e recursos opcionais, conforme o perfil do produto.

A validação estática disponível em `experiments/prototypes/web_site_validator.py` verifica apenas parte desses contratos. Ela não substitui parser de conformidade HTML, navegador real, testes assistivos nem inspeção visual.

## Protocolo de construção para agentes

A referência HTML foi versionada em `references/web-design/exemplo.html`. Ela é a fonte visual-base obrigatória para inspeção dos padrões do ecossistema. A comparação estrutural detalhada é obrigatória quando a tarefa estiver no Perfil A; em sites originais, a inspeção serve para extrair princípios e tokens, não para copiar a arquitetura da página-fonte.

Antes de iniciar:
- abrir e inspecionar `references/web-design/exemplo.html` diretamente no checkout;
- registrar o commit e a URL de origem;
- mapear a estrutura e os padrões visuais observáveis;
- localizar os ícones locais aplicáveis e conferir suas instruções/licenças;
- identificar quais partes do produto exigem adaptação funcional.

Durante a implementação:
- manter a hierarquia, composição e padrões de interação evidenciados;
- adaptar apenas conteúdo, dados e funções necessárias ao produto;
- reutilizar os ícones locais adequados;
- registrar cada desvio visual relevante e sua justificativa;
- não introduzir uma direção de arte alternativa por iniciativa própria.

Na validação:
- comparar a página implementada com a referência em viewports equivalentes;
- verificar desktop, tablet e mobile;
- conferir tema claro/escuro, estados interativos, acessibilidade e ícones;
- listar diferenças intencionais, lacunas e itens ainda não validados;
- não declarar fidelidade visual sem evidência comparativa.

## Critérios de aceitação

- [ ] HTML de referência original inspecionado; arquivo e origem registrados.
- [ ] Hierarquia, regiões, alinhamentos, proporções e componentes mapeados antes da implementação.
- [ ] A composição da referência foi preservada; desvios têm justificativa funcional documentada.
- [ ] Temas claro e escuro funcionam em todas as páginas principais.
- [ ] Tokens semânticos centralizados; sem cores duplicadas sem justificativa.
- [ ] Layout responsivo em mobile, tablet e desktop.
- [ ] Contraste de texto e controles validado.
- [ ] Navegação por teclado e foco visível.
- [ ] Estados hover, active, disabled, loading e erro definidos.
- [ ] Interfaces laterais abrem com transição por hover em ponteiro, foco e clique/toque.
- [ ] Cards recebem destaque contextual sem reflow e sem tornar vizinhos ilegíveis.
- [ ] Seleção acidental removida de controles; `::selection` tematizado; texto/código/campos continuam selecionáveis.
- [ ] `:focus-visible` preservado em todos os estados e interações.
- [ ] Navegação minimalista, com hierarquia e rótulos claros, sem redundância desnecessária.
- [ ] Detalhes avançados iniciam recolhidos e usam controle “Mostrar detalhes” acessível, sem esconder informação essencial.
- [ ] Conteúdo aplica os três níveis editoriais: mensagem principal, contexto e aprofundamento.
- [ ] Áreas têm distinção cromática sutil, ícone discreto e hierarquia título/descrição/conteúdo.
- [ ] Áreas diferentes têm composições adequadas às suas funções, sem repetição mecânica.
- [ ] Blocos equivalentes dentro da mesma área mantêm formatação uniforme.
- [ ] Movimento reduzido respeitado.
- [ ] Ícones de provedores/modelos consultados primeiro na coleção canônica local.
- [ ] Ícones gerais consultados na biblioteca local complementar.
- [ ] Licenças, créditos e proveniência dos ícones preservados.
- [ ] Comparação visual realizada em viewports equivalentes e diferenças registradas.
- [ ] Marca, conteúdo e assets permanecem próprios do produto.

## Níveis de validação e gate de entrega

Declarar o nível efetivamente alcançado. Os níveis são cumulativos:

- **V0 — Não avaliado:** arquivo localizado ou gerado, sem verificação técnica suficiente.
- **V1 — Estrutura estática conferida:** parser/verificador estático, referências locais, semântica básica, labels, IDs, CSS crítico e sintaxe aplicável executados. Não prova comportamento em runtime.
- **V2 — Visual e funcional em navegador:** página renderizada em navegadores/ambientes declarados; fluxos principais, estados, console, links, teclado, toque, tema, responsividade e viewports registrados.
- **V3 — Validado por auditoria ampliada:** V2 mais contraste, acessibilidade automatizada e manual, leitor de tela quando aplicável, segurança, performance e regressões visuais avaliadas com ferramentas e escopo declarados.

Não usar “acessível”, “WCAG 2.2 AA”, “fiel”, “responsivo”, “seguro” ou “validado” como afirmação absoluta a partir de V1. Ferramentas automatizadas cobrem somente uma parte dos critérios; avaliação manual continua necessária.

### Gate mínimo por entrega

- [ ] Baseline, escopo e snapshot registrados.
- [ ] Perfil de tarefa (reprodução, novo produto ou manutenção) definido.
- [ ] Semântica HTML, idioma, viewport, título, landmark principal e nomes acessíveis conferidos.
- [ ] Referências locais, IDs e destinos verificados; nenhum caminho local fora da raiz.
- [ ] CSS sem `transition: all`, sem bloqueio global de seleção e com movimento reduzido quando houver animação.
- [ ] JavaScript e controles principais verificados; estados de erro/vazio/loading aplicáveis cobertos.
- [ ] Testes em 320, 375, 480, 576, 768, 992, 1200 e 1440 CSS px e zoom 200%, quando há interface responsiva.
- [ ] Navegação por teclado, foco, toque e tema avaliados.
- [ ] Licenças, fontes e ativos identificados.
- [ ] Evidências, testes não executados, limitações e desvios documentados.
- [ ] Nenhuma declaração excede o nível real de validação.

## Exemplo de produto — painel de IA local (Local Studio)

O exemplo [Local Studio](../examples/local-ai/index.html) demonstra como aplicar esta norma a um painel técnico de gerenciamento de modelos locais sem transformar a interface em uma tela única e excessivamente densa.

Regras observáveis no exemplo:

1. **Separação por tarefas:** visão geral, modelos, hardware, playground e atividade ficam em áreas distintas, com navegação persistente e rótulos objetivos.
2. **Densidade progressiva:** apresentar primeiro os dados necessários à tarefa atual; metadados, requisitos e configurações avançadas iniciam recolhidos.
3. **Expansão sob demanda:** usar transições curtas de opacidade/deslocamento para revelar navegação e detalhes; hover é um aprimoramento de ponteiro, nunca o único mecanismo. Foco de teclado e clique/toque devem oferecer acesso equivalente.
4. **Paleta funcional:** preto, branco e cinzas formam a base; amarelo indica atenção, vermelho indica risco e verde indica sucesso/benefício. Estados devem conter ícone ou texto, não depender apenas da cor.
5. **Minimalismo visual:** reduzir brilho, blur, gradientes e sombras; profundidade visual deve ajudar a hierarquia, não competir com os dados.
6. **Feedback honesto:** diferenciar visualmente dados demonstrativos, detecção real, conexão ativa e operação concluída. Não simular telemetria ou integração como se fossem reais.
7. **Responsividade e preferência de movimento:** manter as tarefas essenciais em telas estreitas e respeitar `prefers-reduced-motion`; controles expansíveis devem funcionar por teclado e toque.

O exemplo é uma referência de composição e interação, não um template obrigatório. Reutilizar sua arquitetura somente quando ela corresponder às tarefas do produto. Consultar [README do Local Studio](../examples/local-ai/README.md) para conhecer o escopo demonstrativo e os limites de integração.

## Exemplo de produto — Gerador de Currículos

O [Gerador de Currículos](../examples/resume-generator/index.html) demonstra a aplicação do contrato universal a um editor de formulário em etapas, com pré-visualização A4 e exportação via impressão do navegador.

Decisões e comportamentos observáveis:

1. **Progressão por tarefa:** onze etapas semânticas com navegação por âncoras e scroll snap obrigatório, mantendo uma etapa encaixada por vez na área útil da tela.
2. **Movimento como aprimoramento:** GSAP/ScrollTrigger são carregados por versão fixada e SRI; quando a rede, a CDN ou a biblioteca falha, a navegação e o conteúdo permanecem disponíveis com fallback nativo. Movimento reduzido remove as animações não essenciais.
3. **Composição visual:** tokens neutros, acento azul e glassmorphism seletivo; campos e conteúdo denso preservam superfícies sólidas e contraste. O perfil de transparência reduzida também possui fallback.
4. **Edição progressiva:** experiências, formação, cursos, idiomas e projetos são coleções repetíveis; os detalhes são apresentados conforme a etapa, e a prévia acompanha os dados preenchidos.
5. **Saída e geometria:** a prévia utiliza folha A4 e compartilha regras de impressão; a paginação final ainda depende do navegador e das configurações do diálogo de impressão.
6. **Privacidade local:** não há backend nem envio de currículo. A persistência dos dados do currículo é opcional e só ocorre quando o usuário ativa o controle correspondente; JSON e impressão são operações locais.
7. **Proveniência:** os SVGs de interface são incorporados a partir da biblioteca Lucide catalogada; a animação externa é uma dependência opcional, fixada por versão e SRI, não uma fonte de verdade para os dados ou controles.

Consultar a [documentação, limitações e proveniência](../examples/resume-generator/README.md) e os [testes de contrato](../examples/resume-generator/test_page.py). A aprovação estática da CI não equivale a teste V2/V3, certificação WCAG, garantia de compatibilidade com ATS ou prontidão de produção.

## Aplicação

Este padrão deve ser consultado obrigatoriamente ao iniciar novos sites, landing pages, catálogos, painéis e interfaces web do ecossistema. Agentes de programação devem tratá-lo como contrato de engenharia, não como sugestão estética. Em projetos existentes, aplicar por escopo e preservar o baseline; não fazer reformulação ampla sem aprovação e evidências próprias. Consulte também o [roadmap de engenharia web](../roadmap/web-engineering.md) para os gates de maturidade e o [validador estático](../experiments/prototypes/web_site_validator.py) para o subconjunto automatizado.

## Proveniência

A referência primária está versionada em [`references/web-design/exemplo.html`](../references/web-design/exemplo.html), blob SHA `59243fec4037a0233974604751031253d386ea21` no baseline auditado em 2026-12-01. O arquivo foi fornecido pelo usuário em 2026-12-01 e corresponde à página [LobeHub — Coleção de ícones para modelos de IA / LLM](https://lobehub.com/pt-BR/icons). A cópia versionada preserva o conteúdo HTML, com normalização de quebras de linha na ingestão pelo sistema de arquivos. O HTML é mantido como material de referência para inspeção estrutural e visual; sua presença não concede licença para reutilizar código, scripts, marcas, textos ou assets do LobeHub. A licença do conteúdo de terceiros não foi declarada nem alterada por este repositório.


---

## Especificação detalhada obrigatória

Este padrão agora é complementado por [Especificação de referência visual e funcional](web-design-reference-spec.md). O documento complementar detalha a anatomia, evidências, estados, contratos funcionais, responsividade, ativos, protocolo de reconstrução e critérios de aceitação dos componentes identificados em exemplo.html.

**Regra de precedência:** a especificação complementar é obrigatória para reprodução ou adaptação explicitamente baseada em `exemplo.html` (Perfil A). Para novos produtos, ela funciona como catálogo de evidências e padrões reutilizáveis; não impõe a anatomia da página-fonte. A lista resumida deste documento não substitui a inspeção nem a matriz de testes quando o Perfil A for aplicável.

### Requisitos adicionais de entrega

- Mapear cada região da referência para a implementação e justificar adaptações/remoções.
- Especificar cada controle por propósito, nome acessível, estado, evento, feedback, teclado, toque e erro.
- Distinguir evidência direta, evidência visual, contrato funcional, adaptação e lacuna.
- Testar cada estado relevante, incluindo vazio, loading, sucesso e erro quando aplicável.
- Comparar screenshots em viewports equivalentes e registrar diferenças.
- Declarar com precisão o nível de validação; nunca alegar fidelidade sem comparação visual e testes correspondentes.



## Complemento normativo — materialidade, texturas e movimento

A linguagem visual da referência inclui superfícies translúcidas, backdrop blur, camadas de luz, texturas, profundidade e movimento. Consultar a [Especificação de materialidade visual, vidro e movimento](web-design-material-motion-spec.md), que registra evidências, critérios de aceitação, redução de movimento e limitações de validação. Esta especificação complementa os padrões já existentes; não autoriza copiar código ou identidade de terceiros.
