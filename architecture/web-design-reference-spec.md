# Especificação de referência visual e funcional — exemplo.html

**Status:** norma complementar obrigatória de architecture/web-design-standard.md.  
**Artefato primário:** references/web-design/exemplo.html.  
**Objetivo:** converter a inspeção da referência em contrato verificável de estrutura, aparência, comportamento e validação.

> Esta especificação descreve padrões observados e contratos para reconstrução independente. Não autoriza copiar código, classes internas, bundles, marcas, textos editoriais, imagens ou ativos de terceiros. A captura HTML não prova, por si só, o comportamento executável da página.

## 1. Classificação obrigatória das decisões

Toda afirmação deve ser classificada como:
- **E — Evidência direta:** elemento, atributo, texto, valor inline ou regra presente no HTML/CSS.
- **V — Evidência visual:** alinhamento, densidade, proporção ou relação espacial identificável na captura.
- **F — Contrato funcional:** comportamento necessário ao controle equivalente; precisa ser implementado e testado, mas não pode ser atribuído à origem sem evidência.
- **A — Adaptação:** mudança necessária ao produto que reutiliza o padrão.
- **L — Lacuna:** informação não comprovada. Nunca apresentar hipótese como fato.

Cada desvio relevante deve apontar a seção desta especificação e sua justificativa. Classes minificadas e nomes internos do framework de origem não são contratos de implementação.

## 2. Mapa da página e hierarquia

Preservar esta ordem vertical e a relação entre regiões:
1. **Cabeçalho global:** marca, grupos de navegação, menus e ações principais.
2. **Hero:** rótulo contextual, título, descrição, ações de apoio e painel lateral de instruções para agente em telas largas.
3. **Barra de ferramentas:** pesquisa, modo colorido/monocromático e tema claro/escuro.
4. **Catálogo:** grade de cartões agrupados em seções por provedor/marca.
5. **Ação flutuante:** CTA persistente sobre o conteúdo, sem substituir a navegação principal.
6. **Avisos e rodapé:** informação legal/contato, divisor e grupos de links.

**E/V:** regiões e ordem aparecem no HTML; a captura confirma hero/painel lado a lado e controles antes da grade.  
**A:** substituir conteúdo e função para o novo produto sem reorganizar arbitrariamente. Remover ou transformar uma região exige justificativa explícita.

## 3. Especificação dos componentes

### 3.1 Cabeçalho global
**Anatomia:** container central; marca; navegação primária em grupos; indicadores de submenu; ações de comunidade/conta e CTA.  
**E:** HTML contém links, imagens de marca, grupos e ícones de expansão.  
**F:** links navegam; submenus abrem/fecham por clique e teclado, expõem estado acessível, fecham com Escape e preservam foco. Não simular submenu sem conteúdo/destino.  
**Estados:** padrão, hover, foco visível, submenu aberto, item atual e viewport compacto.  
**Responsivo:** menu compacto deve oferecer controle explícito para abrir/fechar; nenhuma rota pode ficar inacessível.  
**Teste:** teclado, Escape, foco, clique fora quando aplicável e overflow.

### 3.2 Hero
**Anatomia:** rótulo contextual; título principal de alta hierarquia; descrição; ações agrupadas; painel adjacente em desktop.  
**E:** a página contém contexto, título, descrição, ação de contribuição, selo externo e painel de instrução.  
**F:** textos representam o produto real; links têm destino válido e indicam abertura em nova aba quando aplicável. Não criar selo, contagem ou ação fictícia.  
**A:** selo de terceiro só pode ser usado com integração legítima e autorização.  
**Teste:** hierarquia semântica, contraste, quebra do título em 320–1440 px e ausência de colisão com o painel.

### 3.3 Painel de instruções Agent/Humano
**Anatomia:** superfície delimitada; seletor segmentado Agent/Humano; ícones; texto central; snippet de instrução; botão de copiar.  
**E:** HTML contém grupo segmentado com aria-pressed, conteúdo de instrução, snippet e botão de cópia. O texto visível orienta o agente a ler uma skill e seguir suas instruções.  
**F:** cada opção exibe instrução adequada; seleção é anunciada; copiar copia exatamente o texto visível e confirma o resultado; falha do clipboard oferece alternativa selecionável.  
**Estados:** Agent ativo, Humano ativo, foco, hover, cópia concluída e falha.  
**L:** HTML estático não comprova os handlers nem todo o conteúdo alternativo. Não atribuir comportamento à origem sem teste na página viva.  
**Teste:** alternância, texto resultante, copiar/colar, teclado e leitor de tela.

### 3.4 Barra de pesquisa
**Anatomia:** campo horizontal com ícone de busca, placeholder e largura flexível na faixa dos controles.  
**E:** input com placeholder “Pesquisar por nome da marca ou modelo...” e ícone de pesquisa.  
**F:** filtrar pelo escopo declarado; aceitar busca parcial; tratar acentos e caixa; oferecer limpeza; exibir estado sem resultados; possuir rótulo acessível independente do placeholder.  
**Estados:** vazio, digitando, resultados, nenhum resultado, foco e erro de carregamento se remoto.  
**Teste:** busca parcial, acentos, limpeza, teclado e vazio.

### 3.5 Modo colorido/monocromático
**Anatomia:** seletor segmentado de duas opções, com estado ativo claro, ao lado da pesquisa e do tema.  
**E:** opções Colorido e Monocromático estão no HTML com estado de seleção acessível.  
**F:** alternar apenas a representação dos símbolos, sem mudar nomes, ordem, links ou dados. Monocromático não pode destruir contraste nem identidade.  
**L:** a captura estática não prova o mecanismo de transformação. Definir por ativo/variante ou técnica testada; não presumir que filtro CSS seja adequado a todos os logos.  
**Teste:** SVG/PNG, fundos claros/escuros, marcas com variantes próprias e legibilidade.

### 3.6 Tema claro/escuro
**Anatomia:** controle compacto com ícones de lua/sol e duas opções.  
**E:** grupo segmentado e opções Dark/Light; metadados do HTML indicam cores de tema.  
**F:** permitir escolha explícita, sincronizar color-scheme, preservar busca/filtros, persistir preferência quando aplicável e respeitar preferência do sistema antes de escolha explícita.  
**Estados:** claro, escuro, foco, hover e preferência do sistema.  
**Teste:** todas as regiões, SVGs, bordas, inputs, menus e overlays nos dois temas; recarga para persistência.

### 3.7 Cartão de catálogo/marca
**Anatomia observada:** superfície com contorno/raio; área superior centralizada para símbolo; área de identificação; faixa inferior com HEX e ação associada. Alguns cartões têm variantes de imagem para claro/escuro.  
**E:** HTML contém links de detalhe, imagens com alt/título, nome em heading, faixa de cor e área inferior separada. Em exemplos, a área do símbolo tem 96 px de altura e a faixa de cor 32 px. Esses valores são evidências locais, não regras universais.  
**F:** nome/cartão navega para detalhe; download é ação independente e nomeada; copiar HEX copia o valor completo e confirma; ação inferior não dispara link do cartão.  
**Dados mínimos:** ID estável, nome, texto alternativo, ativos/variantes, HEX comprovado, formatos, URL de detalhe e licença/proveniência.  
**Estados:** padrão, hover, foco, pressionado, download, sucesso, falha, ativo ausente e cor indisponível.  
**Integridade:** preservar proporção/viewBox; não inventar HEX; não recolorir ativo contra sua licença/identidade.  
**Teste:** alinhamento, corte, nomes longos, HEX, links, download e separação de ações.

### 3.8 Agrupamento e grade
**E:** múltiplos cartões em grade, organizados em seções.  
**F:** títulos de seção semânticos; grid fluido; ordem estável; contagens coerentes; estados carregando, preenchido, parcial, vazio e erro.  
**Teste:** uma ou mais colunas, conteúdo heterogêneo, overflow e navegação por teclado.

### 3.9 Ação flutuante
**E/V:** a captura mostra CTA flutuante no canto inferior direito; o HTML contém link com texto e imagem/ícone.  
**F:** destino real, nome acessível, alvo de toque adequado e nenhuma obstrução de conteúdo, controles ou foco. Em mobile pode reposicionar/reduzir, mas deve manter alternativa equivalente.  
**Estados:** padrão, hover, foco e pressionado.  
**Teste:** rolagem, zoom 200%, viewport estreito, teclado e rodapé.

### 3.10 Avisos e rodapé
**Anatomia:** aviso informativo com ícone; contato se aplicável; divisor; grupos de links por categoria.  
**E:** HTML contém aviso de direitos/remoção, contato, divisor e grupos de links.  
**F/A:** usar apenas avisos e contatos próprios e pertinentes aos ativos reais; não copiar texto legal, endereço ou links da origem.  
**Teste:** leitura linear, foco, responsividade e links válidos.

## 4. Tokens e composição

Distinguir valores efetivamente observados de propostas para novas implementações.

| Propriedade | Evidência disponível | Regra de implementação |
|---|---|---|
| Fundo | claro próximo de #f8f8f8 e escuro próximo de #000 nos metadados | tokens semânticos e teste nos dois temas |
| Container | rodapé com max-width inline de 1200 px | container consistente, aferido por screenshot |
| Cartão | borda discreta, superfície neutra e raio médio | tokens de borda/raio; sem decoração inventada |
| Símbolo | centralizado; dimensões declaradas nos ativos | preservar proporção |
| Área de símbolo | 96 px em exemplo de cartão | referência observada, não valor universal |
| Faixa HEX | 32 px em exemplo | referência observada, não valor universal |
| Tipografia | heading, descrição e metadados hierarquizados | escala semântica responsiva |
| Espaçamento | grupos com ritmo consistente | tokens calibrados visualmente |

Regras geométricas:
- manter container e alinhamento coerentes entre header, hero, controles, catálogo e footer;
- manter barra de ferramentas conectada visualmente ao catálogo;
- controles em linha quando couberem, com quebra ordenada em telas estreitas;
- evitar que o painel comprima excessivamente o título;
- preservar densidade do grid sem largura fixa causadora de overflow;
- não cortar nomes sem acesso ao conteúdo integral;
- validar em viewports equivalentes à referência.

Tipografia:
- sans-serif legível com fallbacks locais;
- título principal com maior peso/escala;
- descrição com contraste secundário;
- nome dos cartões legível;
- valores técnicos/HEX com números tabulares ou fonte monoespaçada quando útil;
- evitar truncamento inacessível.

## 5. Contrato geral de interação e estados

Todo controle deve declarar propósito, nome acessível, papel semântico, estado/valor, evento, feedback, persistência, teclado, toque e erro.

| Estado | Requisito mínimo |
|---|---|
| Default | aparência neutra e affordance reconhecível |
| Hover | realce discreto; nunca único indicador |
| Focus-visible | contorno visível e não encoberto |
| Active/pressed | resposta coerente |
| Selected | estado visual e programático |
| Disabled | motivo compreensível e semântica adequada |
| Loading | progresso anunciado; evitar duplo acionamento |
| Success | confirmação textual/anunciada |
| Empty | explicar ausência e próximo passo |
| Error | informar falha e recuperação |

Semântica e teclado:
- links são links; ações são botões;
- preferir controles HTML nativos;
- grupos segmentados expõem seleção programaticamente;
- menus/diálogos seguem padrões de teclado;
- Escape fecha popovers/menus/diálogos quando aplicável;
- foco visível e ordem lógica;
- atualizações assíncronas anunciadas sem roubar foco;
- ícones funcionais têm nome acessível; decorativos são ignorados por tecnologia assistiva.

Toque e movimento:
- buscar alvos de toque de pelo menos 44 × 44 CSS px em mobile;
- não desabilitar zoom;
- não depender de hover;
- respeitar prefers-reduced-motion;
- animações curtas, interrompíveis e sem transition: all.

Persistência:
- persistir somente preferências úteis, como tema e modo de apresentação;
- não persistir dados sensíveis sem necessidade;
- considerar URL para filtros/abas/busca que precisem ser compartilháveis;
- oferecer fallback se armazenamento local não estiver disponível.

## 5.1 Microinterações obrigatórias: painéis laterais, foco de cards e seleção

Esta seção transforma três comportamentos de interface em contrato funcional obrigatório. São **F — contratos funcionais** e **A — adaptações do produto**: não afirmar que todos foram comprovados pelo HTML estático de referência. A imagem fornecida pelo usuário em 2026-12-01 também registra o realce azul-claro de uma seleção textual do navegador; ela motiva o tratamento visual, mas não comprova handlers ou comportamento de painel.

### 5.1.1 Interfaces laterais com abertura por hover

Aplicar a menus expansíveis, flyouts, painéis de contexto e interfaces auxiliares ancoradas a uma região lateral, quando existirem no produto.

**Comportamento obrigatório**
- Em dispositivos com `(hover: hover) and (pointer: fine)`, passar o ponteiro pela região acionadora deve revelar a interface lateral.
- Acionador e painel precisam pertencer à mesma região lógica de hover (ou compartilhar estado equivalente), para que o painel não feche durante o percurso do ponteiro entre os dois.
- A abertura deve combinar opacidade com deslocamento curto na direção adequada, sem saltos ou alteração do layout ao redor.
- A interface também deve abrir por teclado/foco e por clique/toque. Em dispositivos sem hover, o acionamento explícito é o caminho principal.
- O acionador deve expor `aria-expanded` e `aria-controls` quando representar expansão; o painel deve ter nome/semântica apropriados.
- Para diálogos modais laterais, aplicar gestão de foco, bloqueio de interação de fundo e retorno do foco ao acionador. Para painéis não modais, não criar armadilha de foco.
- Escape, clique fora e fechamento explícito devem ser suportados quando aplicável. Não fechar enquanto o foco estiver dentro do painel.
- Não abrir painéis grandes ou modais apenas por hover: o hover pode revelar um painel não modal/previsualização, mas ações relevantes ou conteúdo que exige contexto devem continuar acessíveis por clique.

**Parâmetros de movimento**
- Duração recomendada de abertura: 180–260 ms.
- Easing suave, sem overshoot excessivo.
- Deslocamento inicial pequeno, geralmente 8–16 CSS px.
- Animar `opacity` e `transform`; evitar animar dimensões que provoquem reflow.
- Usar `visibility`/estado de interação para impedir foco e clique em painel fechado; não deixar conteúdo invisível continuar operável.

Exemplo de estrutura e CSS independente (os nomes de classe são ilustrativos):

```html
<div class="side-interface-region">
  <button class="side-interface-trigger" type="button"
    aria-expanded="false" aria-controls="context-panel">
    Abrir painel
  </button>
  <aside class="side-interface" id="context-panel" aria-label="Painel contextual">
    ...
  </aside>
</div>
```

```css
.side-interface {
  opacity: 0;
  visibility: hidden;
  pointer-events: none;
  transform: translateX(12px);
  transition:
    opacity 180ms ease,
    transform 220ms cubic-bezier(.2, .75, .25, 1),
    visibility 0s linear 220ms;
}

@media (hover: hover) and (pointer: fine) {
  .side-interface-region:hover .side-interface {
    opacity: 1;
    visibility: visible;
    pointer-events: auto;
    transform: translateX(0);
    transition-delay: 0s;
  }
}

.side-interface-region:focus-within .side-interface,
.side-interface.is-open {
  opacity: 1;
  visibility: visible;
  pointer-events: auto;
  transform: translateX(0);
  transition-delay: 0s;
}

@media (prefers-reduced-motion: reduce) {
  .side-interface {
    transition: none;
    transform: none;
  }
}
```

O CSS acima demonstra a apresentação. O estado semântico `aria-expanded`, a alternância por clique/toque, o fechamento por Escape/clique externo e o retorno de foco precisam ser conectados no JavaScript ou framework usado. Não declarar essas funções como prontas apenas porque o CSS existe.

### 5.1.2 Destaque de um card entre cards vizinhos

Quando um bloco/card estiver inserido em uma grade ou conjunto com outros cards próximos, sua interação deve produzir uma hierarquia de foco perceptível.

**Card ativo (hover ou foco)**
- elevação visual discreta;
- borda/contorno com acento do tema;
- sombra de profundidade moderada;
- deslocamento vertical curto (referência: até 3–4 px);
- `z-index` local suficiente para que a sombra não seja cortada por vizinhos.

**Cards vizinhos**
- podem receber leve redução de ênfase enquanto outro card estiver ativo;
- não podem desaparecer, perder legibilidade, contraste ou interatividade;
- não devem encolher de modo a alterar a geometria do grid;
- a atenuação deve ser sutil (por exemplo, opacidade ainda acima de 0.75), e nunca ser o único indicador de qual card está ativo.

**Acessibilidade e dispositivos**
- usar o mesmo destaque visual para `:hover` e `:focus-within`;
- não depender de hover em touch e evitar hover persistente após toque;
- manter indicador `:focus-visible` distinto e inequívoco;
- se usar `:has()` para atenuar irmãos, fornecer comportamento base útil sem `:has()` ou fallback equivalente quando o navegador-alvo exigir.

Exemplo CSS:

```css
.catalog-card {
  position: relative;
  transition:
    transform 180ms ease,
    border-color 180ms ease,
    box-shadow 180ms ease,
    opacity 180ms ease;
}

.catalog-card:hover,
.catalog-card:focus-within {
  z-index: 1;
  transform: translateY(-3px);
  border-color: var(--color-accent);
  box-shadow: 0 12px 28px rgba(0, 0, 0, .12);
}

.catalog-card:focus-within :focus-visible {
  outline: 2px solid var(--color-accent);
  outline-offset: 3px;
}

@media (hover: hover) and (pointer: fine) {
  .catalog-grid:has(.catalog-card:hover) .catalog-card:not(:hover) {
    opacity: .82;
  }
}

@media (prefers-reduced-motion: reduce) {
  .catalog-card {
    transition: none;
  }

  .catalog-card:hover,
  .catalog-card:focus-within {
    transform: none;
  }
}
```

Ajustar o seletor e a intensidade à estrutura real. Não usar `transition: all`, filtros que lavem as cores dos logos ou transformações que façam o conteúdo saltar.

### 5.1.3 Remoção da seleção azul acidental e tematização de texto selecionado

O realce azul-claro mostrado na captura é compatível com o realce nativo de seleção textual do navegador. Há dois casos diferentes e ambos precisam de tratamento:

1. **Seleção acidental de interface:** arrastar o ponteiro sobre ícones, botões, barras, elementos decorativos e chrome da interface não deve deixar rótulos ou símbolos destacados.
2. **Seleção intencional de conteúdo:** o usuário deve continuar conseguindo selecionar/copiar textos, descrições, documentação, código, snippets e valores de campos. O realce dessa seleção deve usar o acento suave do tema, e não o azul padrão destoante.

Exemplo CSS:

```css
:root,
[data-theme="light"] {
  --selection-bg: rgba(124, 92, 255, .20);
}

[data-theme="dark"] {
  --selection-bg: rgba(169, 150, 255, .26);
}

/* Seleção intencional: identidade visual do produto. */
::selection {
  color: var(--color-text);
  background: var(--selection-bg);
}

::-moz-selection {
  color: var(--color-text);
  background: var(--selection-bg);
}

/* Desativar seleção somente no chrome e em elementos não textuais. */
.ui-chrome,
.ui-control-icon,
.decorative-element,
.card-actions,
.navigation-control {
  -webkit-user-select: none;
  user-select: none;
}

/* Áreas cujo conteúdo deve continuar selecionável. */
.selectable-content,
.prose,
pre,
code,
input,
textarea,
[contenteditable="true"] {
  -webkit-user-select: text;
  user-select: text;
}

/* Remove o flash de toque móvel nos controles; não substitui ::selection. */
a,
button,
[role="button"] {
  -webkit-tap-highlight-color: transparent;
}
```

**Proibições e limites**
- Não aplicar `user-select: none` no `body`, em `*` ou em todos os cards sem separar as áreas textuais.
- Não usar `::selection { background: transparent; }` como solução geral: isso torna a seleção menos perceptível e prejudica a compreensão do que será copiado.
- Não remover `:focus`/`:focus-visible` para eliminar contornos. Foco de teclado não é seleção textual.
- `-webkit-tap-highlight-color` trata o flash de toque em navegadores WebKit; não controla o realce de texto desktop.
- Interfaces de navegador, extensões e menus contextuais externos à página (por exemplo, um comando do próprio navegador) não podem ser removidos por CSS da página. O contrato cobre somente o conteúdo renderizado pelo site.

### 5.1.4 Testes obrigatórios das microinterações

- Painel abre ao passar o ponteiro e permanece aberto ao mover o ponteiro do acionador para o painel.
- Painel abre com teclado e clique/toque; funciona em viewport sem hover.
- Painel fecha pelos mecanismos aplicáveis, Escape é respeitado e o foco não se perde.
- `aria-expanded` acompanha o estado real; painel fechado não recebe foco/clique.
- Card ativo se destaca com mouse e teclado; vizinhos continuam legíveis e operáveis.
- Destaque não causa reflow, sobreposição indevida ou corte de sombra.
- Em touch não existe dependência de hover persistente.
- Arrastar sobre controles/ícones não seleciona rótulos decorativos.
- Parágrafos, descrições, snippets, código, inputs e textareas continuam selecionáveis e copiáveis.
- Seleção de texto usa o tom definido para claro/escuro.
- Foco de teclado permanece visível, independentemente de hover e seleção.
- `prefers-reduced-motion: reduce` remove/reduz deslocamentos e transições não essenciais.

## 6. Responsividade e reflow

O HTML apresenta media queries próximas de 480, 576 e 992 px. São pontos observados, não breakpoints obrigatórios para todo projeto.

| Faixa de teste | Requisitos |
|---|---|
| 320–479 px | navegação compacta; hero empilhado; controles quebram sem overflow; grid reduzido; CTA não obstrui |
| 480–575 px | transição de espaçamento/tipografia; controles usam largura disponível |
| 576–991 px | navegação e hero adaptados ao espaço; grid fluido |
| 992–1199 px | composição desktop quando não comprimir conteúdo |
| 1200 px ou mais | container estável; margens equilibradas; linhas não excessivamente longas |

Testar obrigatoriamente 320, 375, 480, 576, 768, 992, 1200 e 1440 px, além de zoom 200%. Registrar screenshots; não inferir comportamento apenas pelo nome das media queries.

## 7. Ativos, ícones e proveniência

- consultar primeiro a biblioteca local canônica para logos de provedores/modelos;
- consultar a biblioteca complementar para ícones genéricos;
- não substituir marcas por emojis;
- preservar ativo original, licença e proveniência;
- não reutilizar ativos do site de referência sem licença explícita;
- usar fallback neutro quando ativo estiver ausente;
- não inventar SVG a partir de PNG;
- documentar variantes coloridas/monocromáticas e claro/escuro;
- downloads preservam extensão, MIME type e nome adequados.

## 8. Protocolo de reconstrução para agentes

### Fase A — inspeção
1. Abrir references/web-design/exemplo.html diretamente no checkout.
2. Registrar commit, tamanho, data e origem.
3. Inspecionar estrutura, atributos, links, imagens, valores inline e CSS disponível.
4. Renderizar em navegador quando possível.
5. Capturar screenshots nos viewports da seção 6.
6. Mapear regiões/componentes pelas seções 2 e 3.
7. Classificar observações E/V/F/A/L.

### Fase B — plano
1. Mapear cada região para componente do novo produto.
2. Registrar o que será mantido, adaptado, substituído ou removido.
3. Justificar toda remoção.
4. Listar dados, ativos, licenças e destinos reais.
5. Definir tokens e estados antes de codificar.
6. Não inserir conteúdo, números, links, selos ou ações fictícias apresentados como reais.

### Fase C — construção
1. Implementar hierarquia e composição antes de microdetalhes.
2. Implementar semântica e interação junto do componente.
3. Centralizar tokens e variantes.
4. Reutilizar ativos locais adequados.
5. Implementar estados vazio/erro/loading/sucesso quando o fluxo exigir.
6. Respeitar requisitos offline/local do produto.

### Fase D — validação
1. Validar HTML, CSS e JavaScript.
2. Testar funcionalmente cada controle.
3. Testar teclado, toque, foco e leitor de tela quando disponível.
4. Testar temas e persistência.
5. Capturar screenshots em viewports equivalentes.
6. Comparar regiões lado a lado e registrar diferenças.
7. Corrigir overflow, alinhamento, densidade, contraste e hierarquia.
8. Registrar ferramentas e testes não executados.

### Fase E — relatório obrigatório
Toda entrega deve informar:
- commit da referência inspecionada;
- componentes implementados e seções correspondentes;
- tabela referência → implementação → justificativa dos desvios;
- interações testadas e resultados;
- viewports/navegadores;
- screenshots antes/depois;
- testes de acessibilidade e pendências;
- origem/licença dos ativos;
- lacunas restantes;
- nível de validação: **não avaliado**, **estrutura conferida**, **visual comparado** ou **visual e funcional validados**.

É proibido declarar “fiel”, “idêntico”, “completo” ou “validado” sem as evidências correspondentes.

## 9. Matriz mínima de aceitação

- [ ] Header: links, menus, foco, teclado e layout compacto.
- [ ] Hero: hierarquia, quebras, ações e painel.
- [ ] Agent/Humano: troca de conteúdo e estado acessível.
- [ ] Snippet: cópia exata, confirmação e fallback.
- [ ] Busca: parcial, acentos, limpeza e vazio.
- [ ] Colorido/monocromático: todos os ativos e fundos.
- [ ] Tema: claro/escuro, persistência e estado preservado.
- [ ] Cards: símbolo, nome, cor, navegação e ação independente.
- [ ] Download: formato, nome, MIME e falha.
- [ ] Grid: ordenação, densidade, agrupamento e reflow.
- [ ] Painéis laterais: hover, teclado, clique/toque, Escape e foco.
- [ ] Cards: destaque do elemento ativo e atenuação discreta dos vizinhos sem reflow.
- [ ] Seleção: chrome não selecionável, conteúdo textual selecionável e `::selection` tematizado.
- [ ] `:focus-visible` preservado em todos os controles.
- [ ] CTA flutuante: destino, foco, toque e não obstrução.
- [ ] Avisos/footer: conteúdo próprio e links válidos.
- [ ] Acessibilidade: nomes, roles, valores, contraste, foco e anúncios.
- [ ] Responsividade: 320–1440 px e zoom 200%.
- [ ] Movimento reduzido.
- [ ] Sem ativos externos não autorizados ou dependências não declaradas.

## 10. Limitações conhecidas da fonte

A captura HTML contém markup renderizado, atributos e referências a recursos externos. Ela não garante acesso integral ao código original, backend, handlers executáveis ou estados após interação. Portanto:
- não inferir runtime apenas por aria-pressed ou presença de botão;
- não tratar classe CSS minificada como token público;
- não declarar dimensões exatas sem medição;
- não assumir validade permanente de links externos;
- não reutilizar recursos sem licença;
- registrar como lacuna o que exigir navegador, interação real ou inspeção de ativos externos.

## 11. Referências técnicas complementares

Estas fontes orientam interação e acessibilidade, mas não substituem a referência visual primária:
- WAI — WCAG 2.2: https://www.w3.org/TR/WCAG22/
- WAI-ARIA Authoring Practices Guide: https://www.w3.org/WAI/ARIA/apg/
- Web Interface Guidelines: https://github.com/vercel-labs/web-interface-guidelines/

## 12. Governança

Atualizar esta especificação quando nova inspeção revelar evidência, o usuário fornecer referência/captura, testes encontrarem divergências ou houver decisão explícita de produto. Preservar histórico, registrar a evidência e nunca converter hipótese em fato retroativamente.
