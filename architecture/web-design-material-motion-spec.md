# Especificação normativa — materialidade visual, vidro e movimento

**Status:** complemento normativo obrigatório de `architecture/web-design-standard.md` e `architecture/web-design-reference-spec.md`.  
**Fonte primária:** `references/web-design/exemplo.html`.  
**Commit da referência inspecionado nesta revisão:** `ed6c488fd698144414cdbe3991c6e550dba23774`.  
**Escopo:** reconstrução independente das propriedades visuais observadas: superfícies translúcidas, desfoque, textura ambiental, profundidade, luz, transições e animações.

> Não copiar CSS minificado, classes, keyframes nomeados, bundles, scripts ou identidade do site de origem. Os valores e comportamentos abaixo são evidências da captura e orientação para implementação própria, não uma autorização de reutilização dos ativos ou do código do terceiro.

## 1. Auditoria objetiva do artefato

A inspeção direta do HTML/CSS versionado encontrou evidências concretas que não podem ser reduzidas a “minimalismo com cards”:

| Evidência no arquivo | Observação direta | Consequência para a reconstrução |
|---|---|---|
| Barra flutuante | `backdrop-filter: saturate(180%) blur(16px)`, borda transparente, raio alto e transição de 0,3 s | Cabeçalho/elementos flutuantes devem ter vidro real, não apenas fundo sólido |
| Painel adjacente | painel com `backdrop-filter: blur(16px)` | Painéis devem separar conteúdo e fundo por transparência e blur |
| Camada ambiental superior | camadas fixas de blur de 1 px e 2 px, com máscaras lineares graduais | A iluminação/frost pode ser construída em camadas com máscara, evitando uma faixa dura |
| Superfície de seção | linha horizontal em gradiente e radial-gradient dourado com opacidade 0,05 | Divisores e brilho ambiental devem ser sutis, localizados e sem competir com conteúdo |
| Navegação/links | sublinhado luminoso em gradiente, ativado por hover, com transição de 0,2 s | Hover deve ter resposta material e localizada, não apenas trocar cor |
| Entrada de hero/painel | keyframes com perspectiva de 2400 px, rotação Y de -28° para -11°, rotação X e deslocamento vertical de 40 px, partindo de opacidade 0 | Entradas podem usar profundidade 3D discreta e opacidade, sem exagero |
| Entrada alternativa de painel | perspectiva de 2000 px, rotação X de 22° para 5°, deslocamento vertical de 40 px e escala 0,96 | A referência usa mais de uma composição de entrada; não assumir que tudo desliza do mesmo jeito |
| Entrada de conteúdo | deslocamentos horizontais de ±12 px; outros movimentos de 10–16 px; fades e escala | Usar entradas curtas e direcionais em grupos de conteúdo |
| Estado flutuante | movimento vertical de 3–6 px em ciclos de animação | Elementos ambientais podem flutuar discretamente |
| Realce de foco/ênfase | pulso de borda interna violeta e glow de até 24 px | Realce deve ser temporal, curto e reservado a estados importantes |
| Indicadores | opacidade pulsante, pequenos deslocamentos e escala | Feedback de progresso pode ter movimento próprio |
| Transições | transições locais de aproximadamente 0,2–0,3 s | Preferir propriedades específicas e curvas suaves; evitar movimento brusco |

A captura contém 42 nomes de keyframes distintos e 28 ocorrências de `backdrop-filter` (14 ocorrências adicionais de prefixo WebKit). Esses números são contagens do documento capturado, não exigência de reproduzir cada animação ou camada em todo projeto. O requisito é identificar e aplicar as famílias relevantes.

## 2. Modelo de materialidade

Uma superfície de vidro não é somente transparência. Ela resulta da combinação controlada de:

1. **Base translúcida:** mistura entre a cor da superfície e o fundo, com alfa adequado ao contraste.
2. **Backdrop blur:** desfoque do conteúdo que passa atrás da superfície.
3. **Saturação:** leve intensificação ou preservação de cor atrás do vidro, quando a composição pedir.
4. **Borda de reflexão:** linha fina clara ou escura que delimita a superfície.
5. **Highlight interno:** reflexo discreto no topo ou em uma lateral.
6. **Sombra externa:** separação da superfície em relação às camadas inferiores.
7. **Textura de luz:** radial/linear gradients de baixa opacidade, com posição e escala controladas.
8. **Máscara de transição:** fade da textura para evitar bordas artificiais.

Não aplicar todos os ingredientes indiscriminadamente. O agente deve identificar quais aparecem na região equivalente do exemplo e adaptar sua intensidade à função e ao tema.

### 2.1 Variantes de superfície

| Variante | Tratamento | Uso |
|---|---|---|
| Glass / frosted | fundo translúcido + blur + saturação + borda fina + highlight | header flutuante, painéis, menus e diálogos |
| Glass elevated | vidro mais opaco + sombra maior + borda mais definida | painel de destaque e modal |
| Surface solid | superfície opaca e neutra | áreas densas, tabelas e fallback |
| Ambient layer | radial/linear gradient com baixa opacidade, sem capturar eventos | halo de fundo e luz atrás de hero |
| Divider light | linha de 1 px com fade nas extremidades | separar seções sem criar caixas pesadas |

### 2.2 Tokens mínimos

Criar tokens semânticos, ajustados por tema, nunca espalhar valores arbitrários nos componentes:

- `--glass-bg`: base translúcida.
- `--glass-bg-strong`: vidro mais opaco.
- `--glass-border`: contorno do vidro.
- `--glass-highlight`: reflexo interno.
- `--glass-blur`: intensidade de blur.
- `--ambient-primary`: brilho principal de baixa opacidade.
- `--ambient-secondary`: luz complementar.
- `--shadow-glass`: sombra de elevação.
- `--motion-ease`: curva de movimento do sistema.
- `--motion-fast`, `--motion-base`, `--motion-enter`: durações semânticas.

Valores iniciais podem ser calibrados entre blur de 12–18 px e transições de 0,2–0,3 s, pois a captura contém blur de 16 px e transições de 0,2/0,3 s. Não apresentar valores iniciais como tokens universais do site de origem.

## 3. Textura e luz

### 3.1 Camadas ambientais
- Preferir uma ou duas fontes de luz radial em grandes áreas, com opacidade baixa.
- Posicionar a luz para reforçar a hierarquia do hero ou do início de uma seção.
- Usar gradientes lineares para reflexos, divisores e bordas luminosas.
- Máscaras devem fazer a luz desaparecer progressivamente; evitar retângulos ou círculos com limite visível.
- Texturas não podem reduzir contraste, interferir na leitura ou competir com a capa/conteúdo principal.
- Elementos decorativos devem usar `pointer-events:none` e não criar novos alvos de acessibilidade.

### 3.2 Profundidade
A hierarquia de profundidade deve ser legível: fundo ambiental → superfície base → painel/cartão → controle/ação → feedback transitório. Não simular profundidade empilhando sombras fortes em todos os elementos.

### 3.3 Tema
O tema claro precisa preservar a sensação de vidro sem virar uma superfície branca opaca; o escuro precisa preservar contorno e highlight sem desaparecer no fundo. Testar o contraste real sobre o conteúdo que aparece por trás do vidro. Se o blur não estiver disponível, usar fallback sólido/translúcido com contraste suficiente.

## 4. Sistema de movimento

As animações observadas devem ser classificadas e reutilizadas como famílias independentes:

| Família | Padrão de referência | Aplicação indicada | Limite |
|---|---|---|---|
| Entrance 3D | perspectiva, rotação X/Y, translateY e fade | hero/painel principal | uma vez na entrada; amplitude reduzida |
| Entrance directional | translateX ±12 px + fade | grupos laterais ou conteúdo em sequência | não deslocar layout |
| Entrance vertical | translateY 10–16 px + fade | cartões e seções | stagger curto e limitado |
| Soft float | translateY de 3–6 px | elementos flutuantes selecionados | poucos elementos; ciclo lento |
| Ambient shimmer | gradiente que muda background-position | luz de fundo/linha | baixa intensidade; não usar em texto |
| Focus pulse | borda interna e glow violeta temporário | seleção ou chamada importante | evento curto, não loop permanente |
| Indicator pulse | opacidade/translate/scale | loading e progresso | deve representar estado real |
| Hover response | sublinhado/realce e transformação pequena | links e cards | resposta curta e reversível |
| Modal transition | fade + blur + scale/translate | diálogo e overlay | respeitar redução de movimento |

### 4.1 Durações e ritmo

- Microinterações: aproximadamente 150–250 ms.
- Transições de superfície e hover: aproximadamente 200–300 ms.
- Entradas de regiões principais: aproximadamente 500–900 ms, uma única vez.
- Flutuação ambiental: ciclos lentos, aproximadamente 6–10 s, e apenas quando não distrair.
- Stagger entre cartões: curto (por exemplo 60–120 ms) e limitado; não animar centenas de elementos.
- Usar curvas de aceleração/desaceleração consistentes. Não usar `transition: all`; declarar propriedades específicas.
- Não animar continuamente blur, backdrop-filter, sombras pesadas ou grandes áreas de pixels sem necessidade.

Os intervalos são diretrizes de implementação para preservar o ritmo observado, não valores extraídos para todos os elementos.

### 4.2 Estados de interação
Hover, focus-visible, active, selected, loading, success, error e disabled precisam de estados visuais definidos. Animação nunca substitui semântica, texto de feedback, foco ou estado acessível. A interação deve continuar clara quando movimento estiver desativado.

## 5. Acessibilidade, desempenho e fallback

- Respeitar `prefers-reduced-motion: reduce`: remover entradas 3D, loops, shimmer e transformações não essenciais; manter feedback instantâneo e estado legível.
- Não usar animação que pisque rapidamente ou produza flashes.
- Não mover o foco nem alterar a ordem de leitura durante transições.
- Garantir contraste em cada tema e em diferentes fundos atrás de superfícies translúcidas.
- `backdrop-filter` deve ter fallback sem blur.
- Evitar camadas fixas cobrindo conteúdo, scroll ou controles.
- Preferir `transform` e `opacity` para animações; limitar filtros e sombras animadas.
- Testar consumo de GPU, fluidez e bateria em hardware modesto; reduzir camadas e animações em dispositivos limitados.
- Não forçar animações em todos os cartões se o volume de itens puder gerar trabalho excessivo.

## 6. Matriz obrigatória de validação visual

Cada site derivado deve produzir uma matriz com evidência, implementação, screenshot e status:

| Item | Verificação |
|---|---|
| Header glass | transparência, blur, saturação, borda, sticky/scroll e fallback |
| Painel/hero | reflexo, textura, hierarquia, entrada e ausência de clipping |
| Cards | superfície, borda, sombra, hover, foco e estado ativo |
| Ambient light | posição, opacidade, máscara e contraste |
| Divisores | gradiente/fade e espessura |
| CTA flutuante | vidro/elevação, foco, toque e ausência de obstrução |
| Modal/overlay | blur do fundo, fade, escala, Escape e foco |
| Tema claro/escuro | legibilidade e integridade de todos os materiais |
| Movimento reduzido | ausência de loops e transições não essenciais |
| Desempenho | scroll, entrada, GPU e fallback em hardware modesto |

Capturar desktop e mobile nos mesmos viewports usados pela especificação de referência. Registrar diferenças funcionais intencionais. Um checklist marcado sem screenshot ou teste correspondente não é evidência de validação.

## 7. Regras para agentes de implementação

1. Inspecionar o HTML/CSS real antes de escrever CSS.
2. Localizar e registrar blur, transparências, gradientes, máscaras, bordas, sombras, keyframes, transições e breakpoints observados.
3. Mapear cada efeito observado à região equivalente no novo produto.
4. Separar evidência direta, evidência visual, contrato funcional, adaptação e lacuna.
5. Implementar tokens por tema e variantes de superfície antes de estilizar os componentes.
6. Aplicar animações por família e propósito; não copiar os nomes dos keyframes.
7. Não omitir glass/texture/motion por preferência minimalista do agente.
8. Não inventar brilho, gradiente ou animação que não tenha evidência ou justificativa funcional.
9. Comparar screenshots nos mesmos viewports; registrar cada desvio.
10. Não afirmar que “segue o exemplo” se só preservou layout e paleta. Materialidade e movimento fazem parte da referência.

## 8. Critérios de aceitação

- [ ] Blur/translucidez implementados nas regiões equivalentes à referência.
- [ ] Borda, highlight e sombra de vidro calibrados nos dois temas.
- [ ] Texturas radiais/lineares e máscaras documentadas e discretas.
- [ ] Profundidade e níveis de superfície preservados.
- [ ] Entradas, hover, foco, estados e transições implementados conforme função.
- [ ] Nenhuma animação decorativa prejudica leitura ou interação.
- [ ] `prefers-reduced-motion` testado.
- [ ] Fallback de `backdrop-filter` testado.
- [ ] Contraste verificado sobre superfícies translúcidas.
- [ ] Desktop/mobile comparados com screenshots.
- [ ] Desempenho avaliado em hardware modesto.
- [ ] Limitações e itens não testados declarados sem exagerar a conformidade.

## 9. Paleta cromática e tipografia da referência

A referência não usa roxo como cor primária permanente nem uma paleta de cards saturados. A identidade estrutural é neutra, com cor reservada a estado, link, ícone ou ênfase contextual. A página consultada declara fundo claro `#f8f8f8`, fundo escuro `#000000`; o sistema Lobe UI documenta os tokens semânticos abaixo. Usar os nomes dos tokens como contrato e os valores como baseline da referência consultada.

### 9.1 Cores semânticas

| Token / papel | Tema claro | Tema escuro | Aplicação |
|---|---:|---:|---|
| Background layout | `#f8f8f8` | `#000000` | canvas geral |
| Background container | `#ffffff` | `#0d0d0d` | cards, inputs e painéis |
| Background elevated | `#ffffff` | `#1a1a1a` | menus, popovers e diálogos |
| Text primary | `#1f1f1f` | `#e6e6e6` | títulos, texto e ícones ativos |
| Text secondary | `#666666` | `#b4b4b4` | texto auxiliar e labels |
| Text tertiary | `#8a8a8a` | `#8f8f8f` | descrições e ícones inativos |
| Text quaternary | `#b0b0b0` | `#6b6b6b` | placeholders e desabilitados |
| Border | `#e3e3e3` | `#202020` | contorno de campos |
| Border secondary | `#eeeeee` | `#1a1a1a` | cards e divisores |
| Primary | `#222222` | `#eeeeee` | CTA e controles selecionados |
| Primary hover | `#333333` | `#ffffff` | hover de CTA |
| Primary active | `#111111` | `#cccccc` | estado pressionado |
| Primary background | `#f5f5f5` | `#111111` | seleção suave |
| Link / info | `#0060cc` | `#4cb3ff` | links e informação |
| Success | `#379d4a` | `#80c933` | sucesso e indicadores |
| Warning | `#ee9e0b` | `#ffbe45` | avisos |
| Error | `#ec5e41` | `#e95350` | erros |

**Regra de composição:** 85–95% da interface deve permanecer em neutros de fundo, superfície, texto e borda. Hues como gold, blue, green, purple e magenta são acentos semânticos; não devem ser transformados em gradientes decorativos dominantes de cada card. O tom primário padrão é neutro, não roxo. Não converter as cores de status em cor de marca.

### 9.2 Preenchimentos e elevação

| Token | Claro | Escuro | Função |
|---|---|---|---|
| Fill | `rgba(0,0,0,.12)` | `rgba(255,255,255,.16)` | pressionado |
| Fill secondary | `rgba(0,0,0,.06)` | `rgba(255,255,255,.10)` | hover |
| Fill tertiary | `rgba(0,0,0,.03)` | `rgba(255,255,255,.06)` | campos e trilhos |
| Fill quaternary | `rgba(0,0,0,.015)` | `rgba(255,255,255,.02)` | código e linhas alternadas |

Sombras devem seguir elevação progressiva e neutra. Não usar glow roxo como sombra padrão de botões, cards ou CTA.

### 9.3 Tipografia

A referência utiliza uma família sans-serif de interface via token `--lobe-font-family`, com Geist e fallback nativo por plataforma. O token de código é monoespaçado. Não fixar Inter como fonte principal nem adicionar uma fonte remota sem necessidade.

| Elemento | Tamanho | Peso | Line-height | Tracking |
|---|---:|---:|---:|---:|
| Título principal de landing | 48 px desktop / 32 px mobile | 700 | 1.2 | -0.03em |
| Texto lead | 20 px desktop / 16 px mobile | 400 | 1.6 | normal |
| Heading 2 / seção | 30 px no token global; adaptar a 24 px quando a hierarquia local pedir | 600–700 | 1.2–1.35 | levemente negativo |
| Heading 3 | 24 px | 600 | 1.35 | levemente negativo |
| Heading 4 / card title | 20 px | 600 | 1.4 | normal a -0.01em |
| Body / controles | 14 px | 400–500 | 1.5714 | normal |
| Caption / metadados | 12 px | 400–500 | 1.5 | normal |
| Código | 12 px | 400 | 1.5 | monospace |

Stack de interface de referência: `"Geist", -apple-system, BlinkMacSystemFont, "Segoe UI Variable Display", "Segoe UI", Roboto, "Helvetica Neue", Arial, ui-sans-serif, system-ui, sans-serif`. Stack de código: `Hack, ui-monospace, SFMono-Regular, "SF Mono", Menlo, Consolas, monospace`.

### 9.4 Regras de escrita e hierarquia

- Títulos são fortes, compactos e com tracking negativo discreto; não aplicar uppercase em títulos por padrão.
- Texto de apoio usa peso regular, line-height generoso e cor secundária; não reduzir opacidade de todo o bloco para simular hierarquia.
- Labels e metadados são menores, com contraste secundário/terciário e sem excesso de bold.
- Botões usam peso 500–600; evitar fonte excessivamente pesada e tracking artificial.
- Não misturar famílias tipográficas entre hero, cards, navegação e botões.
- Não usar gradientes de texto, contornos ou sombras tipográficas como decoração sem evidência no elemento equivalente.
- Manter quebras de linha e largura de leitura controladas; não compensar hierarquia com tamanhos arbitrários.
- Os tokens devem controlar ambos os temas. Não criar dois sistemas tipográficos diferentes para light e dark.

### 9.5 Critérios de aceitação cromática e tipográfica

- [ ] Fundo, superfícies, texto e bordas usam a escala neutra da referência.
- [ ] CTA primário é neutro; roxo não é a cor padrão da interface.
- [ ] Gradientes saturados de cards foram removidos ou justificados por conteúdo real.
- [ ] Cores de status e links são semânticas e não decorativas.
- [ ] Tema claro e escuro foram comparados lado a lado.
- [ ] Fonte de interface segue o stack Geist / system fallback.
- [ ] Escala tipográfica, pesos, line-height e tracking estão definidos por tokens.
- [ ] Nenhum componente introduz uma família ou cor de destaque isolada.

## 10. Empacotamento local de fontes

Geist Sans e Geist Mono devem ser servidas localmente, sem Google Fonts, CDN ou dependência da instalação do sistema operacional. O site deve declarar `@font-face` com `font-display: swap`, intervalo variável de peso 100–900 e preload WOFF2 para ambas as famílias.

Arquivos versionados:
- `games/assets/fonts/Geist-Variable.woff2`
- `games/assets/fonts/GeistMono-Variable.woff2`
- `games/assets/fonts/OFL.txt`

Origem: `vercel/geist-font`, commit upstream `ef2597cfc42f4797676df105517ccc0a1cfa6569`. Os arquivos permanecem sob SIL Open Font License 1.1; a licença acompanha os binários. Não alterar nem remover o aviso de copyright/licença. O site continua autocontido em runtime e não depende de conexão externa para carregar fontes.

Critérios:
- [ ] Nenhuma requisição externa de fonte.
- [ ] `document.fonts.check()` confirma Geist e Geist Mono após `document.fonts.ready`.
- [ ] Network panel mostra os dois WOFF2 locais carregados sem erro.
- [ ] Fallback system só é usado se o navegador falhar ao carregar os arquivos locais.
