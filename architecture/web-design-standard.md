# Padrão-base de design para sites

**Status:** padrão visual de referência para novos sites e interfaces web dos projetos do ecossistema.  
**Referência visual:** LobeHub, página de coleção de ícones fornecida em `exemplo.html`.  
**Natureza:** adaptação de linguagem visual; não reproduzir marca, logotipo, conteúdo proprietário ou identidade do LobeHub.

## Objetivo

Estabelecer uma linguagem visual consistente, moderna, legível e responsiva para sites do ecossistema, reduzindo decisões visuais ad hoc e facilitando a manutenção. Este padrão é a base inicial; cada produto pode acrescentar identidade própria sem quebrar os princípios estruturais.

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
10. **Identidade independente:** usar o padrão como fundação, não copiar logotipos, textos, ilustrações ou elementos distintivos do LobeHub.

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

- Transições curtas e discretas (aproximadamente 150–250 ms).
- Elevação/transformação pequena em hover; não mover conteúdo de forma brusca.
- Blur e transparência devem ter fallback sólido e não prejudicar legibilidade.
- Animações decorativas são opcionais e devem ser reduzidas com `prefers-reduced-motion`.
- Foco de teclado deve ser tão visível quanto hover.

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

## Critérios de aceitação

- [ ] Temas claro e escuro funcionam em todas as páginas principais.
- [ ] Tokens semânticos centralizados; sem cores duplicadas sem justificativa.
- [ ] Layout responsivo em mobile, tablet e desktop.
- [ ] Contraste de texto e controles validado.
- [ ] Navegação por teclado e foco visível.
- [ ] Estados hover, active, disabled, loading e erro definidos.
- [ ] Movimento reduzido respeitado.
- [ ] Componentes consistentes entre páginas.
- [ ] Marca, ícones e conteúdo permanecem próprios do produto.

## Aplicação

Este padrão deve ser consultado ao iniciar novos sites, landing pages, painéis e interfaces web do ecossistema. Em projetos existentes, aplicar gradualmente por componente ou área, preservando comportamento e acessibilidade; não fazer uma reformulação visual ampla sem escopo e validação próprios.

## Proveniência

A referência analisada foi o HTML fornecido pelo usuário para a página de ícones do LobeHub (`https://lobehub.com/pt-BR/icons`). Foram considerados composição, temas claro/escuro, tipografia, cards, divisores, efeitos de superfície e acentos cromáticos visíveis. Este documento registra uma adaptação de design, não uma cópia dos assets ou do código proprietário do site.
