# Glass UI — exemplo de glassmorphism cinematográfico

Exemplo first-party de um perfil visual **opcional** para interfaces web do IA Roadmap. A página não substitui o padrão-base nem força glassmorphism em todos os produtos: o perfil só deve ser adotado quando o usuário ou o requisito do produto pedir essa linguagem visual.

## Abrir

Abra [`index.html`](index.html) em um navegador moderno. O exemplo é autocontido: HTML, CSS, JavaScript e SVGs inline. Não usa CDN, fonte remota, biblioteca runtime ou chamada de rede.

## Regras visuais explícitas

A especificação normativa completa está em [`architecture/glassmorphism-visual-profile.md`](../../architecture/glassmorphism-visual-profile.md). Os comentários `REGRA IA ROADMAP` no HTML associam a implementação aos seguintes princípios:

| Regra | Contrato |
|---|---|
| G-01 | Fundo, tipografia, divisórias e superfícies neutros. Glass cria profundidade, não ruído. |
| G-02 | Amarelo representa atenção; vermelho representa risco; verde representa benefício confirmado. O significado não muda entre temas. |
| G-03 | Usar três níveis de superfície; blur maior significa elevação visual, nunca maior gravidade. |
| G-04 | Estados usam ícone, rótulo e explicação. A cor isolada não comunica o estado. |
| G-05 | Validar contraste em ambos os temas sobre a composição real, não apenas pelos valores dos tokens. |
| G-06 | Não colorir grandes regiões com as cores semânticas sem motivo operacional. |
| G-07 | Não aplicar blur a textos, ícones essenciais ou controles; vidro não é obrigatório em todo componente. |
| G-08 | A intensidade vem de alpha, blur, borda, reflexo e luz ambiental neutra, sem neon semântico. |
| G-09 | Animações são decorativas e removíveis; conteúdo permanece compreensível sem movimento. |
| G-10 | A persistência da preferência de tema é opcional e uma falha de armazenamento não bloqueia a interface. |
| G-11 | Revelação progressiva só é ativada com `IntersectionObserver`; sem suporte, o conteúdo continua visível. |
| G-12 | Inclinação de cards é pequena, limitada a ponteiro fino e desligada em toque ou movimento reduzido. |
| G-13 | Header fixo deve ter camada própria, largura limitada e espaço reservado no conteúdo/âncoras. |
| G-14 | Brilho do card fica dentro da silhueta: pseudo-elemento `inset: 0`, `border-radius: inherit`, `pointer-events: none`; conteúdo fica acima dele. |
| G-15 | Quando a preferência de transparência reduzida for suportada, trocar blur por superfície sólida legível. |

## Paleta semântica

- **Neutros:** fundo, conteúdo, navegação, divisórias e controles.
- **Amarelo (`--attention`):** aviso, cautela ou pendência acionável; não implica necessariamente falha.
- **Vermelho (`--risk`):** risco, falha, perigo ou ação destrutiva; deve explicar impacto e próximo passo.
- **Verde (`--benefit`):** benefício realizado ou resultado verificado; não usar para promessas ou estimativas ainda não confirmadas.

Os tokens têm valores específicos por tema claro/escuro. Componentes usam tokens, em vez de espalhar valores de cor arbitrários.

## Superfícies e efeitos

- Nível 1: superfícies ambientais e agrupamentos discretos.
- Nível 2: cards e painéis de trabalho.
- Nível 3: elementos elevados/temporários, como menus e diálogos.
- A página demonstra blur de 24–46 px nas superfícies intensificadas, com fallback opaco se `backdrop-filter` não estiver disponível.
- Reflexo animado é desenhado dentro do retângulo arredondado do card; não deve cobrir foco, conteúdo ou ultrapassar a borda.
- Header de demonstração usa `position: fixed` e `main` reserva espaço para que conteúdo e destinos de âncora não fiquem encobertos.

## Movimento, acessibilidade e desempenho

- Transições são direcionadas a propriedades específicas; não usar `transition: all`.
- Luzes ambientais são lentas; shimmer é decorativo; inclinação do card tem amplitude pequena e não causa reflow.
- `prefers-reduced-motion: reduce` desativa animações, inclinação e revelação progressiva.
- `prefers-reduced-transparency: reduce` usa superfícies sólidas quando o navegador oferece suporte à media query.
- Foco visível, navegação por teclado, texto selecionável, semântica HTML e fallback sem blur são preservados.
- Em produtos reais, limitar superfícies com blur intenso em telas pequenas e medir uso de GPU, frame time, contraste e legibilidade em hardware-alvo.

## Validação e limites

A CI executa o validador estático oficial do IA Roadmap e os testes de contrato específicos deste exemplo. Isso alcança **V1**. Não declara V2/V3 nem conformidade WCAG: zoom real a 200%, contraste medido, leitor de tela, avaliação manual assistiva, desempenho em hardware móvel e matriz cross-browser devem ser verificados antes de adotar o perfil em produção.

Esta página é uma referência visual/educacional. Não é um sistema de design completo nem uma autorização para aplicar os efeitos sem avaliar a função e o conteúdo de cada área.