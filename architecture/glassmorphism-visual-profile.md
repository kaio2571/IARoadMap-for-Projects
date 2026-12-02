# Perfil visual opcional — Glassmorphism cinematográfico

**Estado:** perfil visual experimental/documentado, disponível para adoção seletiva.  
**Escopo:** interfaces web novas ou mantidas que tenham requisito explícito de vidro/transparência.  
**Precedência:** subordinado ao [padrão-base de engenharia web](web-design-standard.md) e ao contrato universal de HTML/CSS/JavaScript.

## 1. Objetivo e ativação

Este perfil define uma linguagem de glassmorphism mais intensa, baseada em superfícies translúcidas, blur pronunciado, reflexos limitados pela geometria dos cards e movimento ambiental controlado.

É um **perfil opcional**, não uma mudança automática na identidade visual de todos os produtos. Só deve ser ativado quando solicitado pelo usuário ou quando o requisito de produto justificar esse tratamento. A função do componente, a legibilidade e a acessibilidade têm precedência sobre a intensidade do efeito.

O exemplo executável é [Glass UI](../examples/glassmorphism/index.html), acompanhado de [documentação e limites](../examples/glassmorphism/README.md).

## 2. Regras normativas

### G-01 — Base neutra

Fundos, superfícies, tipografia, navegação e divisórias devem começar em uma paleta neutra. O vidro cria profundidade e separação de planos; não substitui hierarquia, contraste ou composição.

### G-02 — Semântica de estados invariável

A semântica não muda entre temas:

- **Amarelo — atenção:** aviso, cautela, pendência acionável ou condição que merece observação. Não significa necessariamente falha.
- **Vermelho — risco:** perigo, falha crítica, possibilidade de dano ou ação destrutiva. Explicar impacto e próximo passo.
- **Verde — benefício:** sucesso ou resultado positivo realizado/verificado. Não usar para promessas, estimativas ou intenções ainda não confirmadas.

Os tokens são adaptados ao tema claro/escuro, mas seus significados permanecem estáveis. Não usar cores semânticas como decoração ou como cor geral de marca.

### G-03 — Profundidade em níveis

Adotar até três níveis visuais, sem confundir elevação com prioridade ou gravidade:

| Nível | Uso | Blur inicial de referência |
|---|---|---:|
| 1 — Ambiente | agrupamentos, áreas auxiliares e superfícies de apoio | 10–24 px |
| 2 — Principal | cards, painéis de trabalho e formulários | 24–36 px |
| 3 — Elevado | menus, diálogos e superfícies temporárias | 36–46 px |

Os valores são pontos iniciais, não metas obrigatórias. Ajustar alpha, blur, contraste e número de camadas à composição e ao hardware-alvo. Não aplicar blur diretamente ao texto.

### G-04 — Estado nunca depende apenas de cor

Todo estado amarelo/vermelho/verde deve usar um conjunto coerente de ícone, rótulo textual e explicação. O significado precisa continuar compreensível em escala de cinza, com CSS de cor desativado e por tecnologia assistiva. Ícones decorativos devem ser ocultados de leitores de tela quando o texto adjacente já comunica o mesmo estado.

### G-05 — Contraste no contexto real

Verificar texto, ícones, foco, bordas e controles nos dois temas e sobre os fundos reais que atravessam as superfícies translúcidas. Um token isolado não prova contraste: a mistura final depende do conteúdo por trás do vidro. Não declarar WCAG AA sem medição e avaliação correspondentes.

### G-06 — Saturação semântica restrita

Não preencher grandes áreas com amarelo, vermelho ou verde sem motivo operacional. Prefira fundo neutro, um ícone semântico, rótulo curto e explicação. A cor não deve competir com o conteúdo principal.

### G-07 — Vidro com parcimônia funcional

Não aplicar blur a todos os elementos por padrão. Não reduzir opacidade do texto, borrar a área de leitura, encobrir controles ou usar reflexos para distinguir ações. Use superfície sólida para conteúdo denso, tabelas, código, formulários críticos e quando o fundo variável comprometer contraste.

### G-08 — Intensidade visual controlada

A versão cinematográfica pode usar:

- alpha baixo nas superfícies (ponto inicial aproximado de 0,05–0,18 em tema escuro);
- bordas finas com brilho especular discreto;
- backdrop-filter com blur/saturação por nível;
- sombras externas e reflexos internos;
- luzes ambientais neutras, em camadas e atrás do conteúdo.

Não usar neon amarelo/vermelho/verde como decoração. A luz ambiental nunca deve parecer um alerta ou sucesso.

### G-09 — Movimento não essencial

Animações de entrada, shimmer, flutuação, cursor-light e tilt são decorativas. Nenhuma informação ou tarefa pode depender delas. Animar propriedades específicas; não usar transition: all. Preferir transform/opacity para evitar reflow. Com prefers-reduced-motion: reduce, remover movimento ambiental, shimmer, tilt, reveal e progressos animados; manter todo o conteúdo imediatamente visível.

### G-10 — Tema persistente e resiliente

Suportar claro e escuro com tokens semânticos estáveis. Persistir a preferência é opcional; falha de localStorage não pode impedir a alternância em memória. A preferência explícita do usuário prevalece; na ausência dela, pode-se respeitar a preferência do sistema.

### G-11 — Revelação progressiva com fallback

Se usar IntersectionObserver, somente adicionar estados de ocultação após confirmar suporte e movimento permitido. Sem API, falha de inicialização ou movimento reduzido, o conteúdo deve permanecer visível e na ordem do documento.

### G-12 — Tilt limitado e somente para ponteiro fino

Inclinação de cards deve ser pequena (referência máxima aproximada de 2,5 graus), não alterar dimensões nem deslocar vizinhos e operar apenas em dispositivos com ponteiro fino. Desativar para ponteiro coarse/toque, teclado e movimento reduzido. Restaurar transform ao sair do card ou perder foco.

### G-13 — Header fixo sem encobrir conteúdo

Quando o header fixo fizer parte da composição, ele deve:

- ter position: fixed, camada de empilhamento definida e largura limitada pelo container;
- manter contraste e opacidade suficientes em ambos os temas;
- reservar espaço equivalente no conteúdo principal;
- configurar scroll-padding-top/scroll-margin-top para destinos de âncora;
- não criar uma segunda navegação desnecessária em telas pequenas.

O header fixo é escolha de composição, não requisito universal para todo site.

### G-14 — Brilho contido pela geometria do card

O reflexo especular deve respeitar a forma do card. Padrão recomendado: pseudo-elemento absoluto com inset: 0, border-radius: inherit e pointer-events: none. O conteúdo permanece acima do brilho por empilhamento explícito. Não permitir que o brilho se projete para além da borda arredondada.

Não aplicar overflow: hidden de forma global ou indiscriminada: isso pode cortar outline de foco, menus, tooltips e conteúdo que precise transbordar. Se clipping adicional for necessário, separar a camada visual do container interativo e testar foco.

### G-15 — Transparência reduzida

Quando o navegador oferecer suporte a prefers-reduced-transparency: reduce, remover blur/transparência forte e substituir por superfícies sólidas com borda/sombra neutras. A interface precisa continuar funcional e legível sem glass.

### G-16 — Reflow responsivo

O perfil deve reflow em 320 CSS px e em telas maiores. Reduzir intensidade, quantidade de camadas e luzes em mobile quando necessário. Header, controles, estados e explicações permanecem disponíveis; não usar hover como único modo de interação.

### G-17 — Fallback e custo

Se backdrop-filter não existir ou estiver desabilitado, usar uma superfície opaca ou quase opaca. O conteúdo não pode desaparecer. Limitar a quantidade de regiões com blur alto, evitar filtros enormes em elementos de tela inteira e medir frame time/GPU em hardware-alvo antes de produção. Não inferir desempenho apenas por inspeção de código.

## 3. Tokens de referência

Tokens são semânticos; nomes permanecem iguais entre temas e os valores podem mudar:

| Token | Papel |
|---|---|
| --bg, --bg-raised | fundo neutro e fundo elevado |
| --glass-1, --glass-2, --glass-3 | alpha por nível de superfície |
| --glass-border, --line, --line-strong | contorno e separação |
| --blur | blur base do perfil |
| --attention, --attention-bg, --attention-line | estado de atenção amarelo |
| --risk, --risk-bg, --risk-line | estado de risco vermelho |
| --benefit, --benefit-bg, --benefit-line | estado de benefício verde |

Componentes devem consumir os tokens. Valores hard-coded são permitidos apenas em demonstrações de swatches ou efeitos decorativos claramente não semânticos.

## 4. Critérios de adoção

- [ ] Perfil explicitamente selecionado para o produto; não aplicado automaticamente.
- [ ] Base neutra e tokens claros/escuros definidos.
- [ ] Estados com ícone, rótulo e explicação; significados não dependem de cor.
- [ ] Contraste real medido em superfícies translúcidas nos dois temas.
- [ ] Três níveis de vidro usados de modo consistente e justificado.
- [ ] Fallback opaco sem backdrop-filter.
- [ ] Header fixo, caso usado, não encobre conteúdo nem âncoras.
- [ ] Reflexo especular contido pela geometria e não cobre foco.
- [ ] Tilt/hover desativados para toque e movimento reduzido.
- [ ] Movimento reduzido e transparência reduzida respeitados quando suportados.
- [ ] Sem overflow horizontal em 320 CSS px e com zoom de 200%.
- [ ] Uso de GPU/frame time medido em hardware-alvo.
- [ ] Teclado, foco, leitor de tela e estados dos controles avaliados.
- [ ] Limitações e nível de validação declarados sem extrapolar evidências.

## 5. Relação com o padrão universal

Este perfil complementa — não substitui — o [padrão-base de engenharia web](web-design-standard.md). Segurança, semântica, HTML acessível, responsividade, desempenho, resiliência e validação V0–V3 continuam obrigatórios. A demonstração [Glass UI](../examples/glassmorphism/index.html) é um exemplo de implementação e não uma certificação de conformidade para outras páginas.
