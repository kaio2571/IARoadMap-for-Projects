# Padrão-base de design para sites

**Status:** norma obrigatória de referência para novos sites e interfaces web dos projetos do ecossistema.  
**Referência visual primária:** [`references/web-design/exemplo.html`](../references/web-design/exemplo.html), HTML fornecido pelo usuário e capturado da página [LobeHub — Coleção de ícones](https://lobehub.com/pt-BR/icons).  
**Regra central:** construir por evidências extraídas da referência; não criar uma interpretação visual livre.  
**Natureza:** reconstrução independente dos padrões observados, sem copiar código, marca, logotipo, conteúdo proprietário ou identidade do LobeHub.

## Objetivo

Estabelecer uma linguagem visual consistente, moderna, legível e responsiva para sites do ecossistema. O HTML de referência é a fonte de verdade visual e estrutural para a implementação. O resultado deve demonstrar que os padrões do exemplo foram efetivamente analisados e aplicados, e não apenas que o agente produziu um site que considera bonito.

## Norma obrigatória: fidelidade baseada em evidências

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

## Protocolo de construção para agentes

A referência HTML foi versionada em `references/web-design/exemplo.html`. Ela é o artefato-base obrigatório para inspeção e comparação visual; este documento não a substitui.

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
- [ ] Movimento reduzido respeitado.
- [ ] Ícones de provedores/modelos consultados primeiro na coleção canônica local.
- [ ] Ícones gerais consultados na biblioteca local complementar.
- [ ] Licenças, créditos e proveniência dos ícones preservados.
- [ ] Comparação visual realizada em viewports equivalentes e diferenças registradas.
- [ ] Marca, conteúdo e assets permanecem próprios do produto.

## Aplicação

Este padrão deve ser consultado obrigatoriamente ao iniciar novos sites, landing pages, painéis e interfaces web do ecossistema. Agentes de programação devem tratá-lo como instrução normativa, não como sugestão estética. Em projetos existentes, aplicar por escopo e validar cada etapa; não fazer reformulação ampla sem aprovação e evidências próprias.

## Proveniência

A referência primária está versionada em [`references/web-design/exemplo.html`](../references/web-design/exemplo.html). O arquivo foi fornecido pelo usuário em 2026-12-01 e corresponde à página [LobeHub — Coleção de ícones para modelos de IA / LLM](https://lobehub.com/pt-BR/icons). A cópia versionada preserva o conteúdo HTML, com normalização de quebras de linha na ingestão pelo sistema de arquivos. O HTML é mantido como material de referência para inspeção estrutural e visual; sua presença não concede licença para reutilizar código, scripts, marcas, textos ou assets do LobeHub. A licença do conteúdo de terceiros não foi declarada nem alterada por este repositório.


---

## Especificação detalhada obrigatória

Este padrão agora é complementado por [Especificação de referência visual e funcional](web-design-reference-spec.md). O documento complementar detalha a anatomia, evidências, estados, contratos funcionais, responsividade, ativos, protocolo de reconstrução e critérios de aceitação dos componentes identificados em exemplo.html.

**Regra de precedência:** a especificação complementar é obrigatória para qualquer novo site/interface que use exemplo.html como referência. A lista resumida de componentes deste documento não substitui a inspeção nem a matriz de testes do documento complementar.

### Requisitos adicionais de entrega

- Mapear cada região da referência para a implementação e justificar adaptações/remoções.
- Especificar cada controle por propósito, nome acessível, estado, evento, feedback, teclado, toque e erro.
- Distinguir evidência direta, evidência visual, contrato funcional, adaptação e lacuna.
- Testar cada estado relevante, incluindo vazio, loading, sucesso e erro quando aplicável.
- Comparar screenshots em viewports equivalentes e registrar diferenças.
- Declarar com precisão o nível de validação; nunca alegar fidelidade sem comparação visual e testes correspondentes.

