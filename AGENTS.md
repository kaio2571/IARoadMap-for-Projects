# Instruções para agentes que trabalham neste repositório

## Biblioteca visual oficial do projeto

Sempre que uma tarefa envolver logos, ícones, marcas de provedores/modelos, símbolos de interface, cards, navegação ou componentes visuais, consulte primeiro:

- [Icon Library — instruções para agentes](resources/icon-libraries/AGENTS.md)
- [Icon Explorer](resources/icon-libraries/index.html)
- [Catálogo consultável](resources/icon-libraries/catalog.json)

A coleção foi organizada deliberadamente para reutilização por agentes. Pesquise nela antes de buscar ativos externos ou gerar substitutos. Use o arquivo original que corresponda à entidade exata e mantenha as regras de proveniência, licença e identidade descritas no arquivo de instruções da biblioteca.


## Padrão obrigatório de interação e microinterações web

Antes de criar ou alterar qualquer site, landing page, catálogo ou painel, consulte:
- [Padrão-base de design para sites](architecture/web-design-standard.md)
- [Especificação detalhada de referência visual e funcional](architecture/web-design-reference-spec.md)

Os requisitos abaixo são explícitos e obrigatórios, não sugestões opcionais:

1. Interfaces laterais contextuais (menus expansíveis, painéis auxiliares e flyouts) devem ter abertura animada por hover em dispositivos com ponteiro, sem depender exclusivamente dele. Também devem funcionar por foco de teclado e clique/toque, fechar por Escape quando aplicável e preservar o foco.
2. Em grades com vários cards, o card sob hover ou foco deve ganhar destaque perceptível — elevação curta, contorno/sombra e prioridade visual — enquanto os vizinhos podem ser atenuados discretamente, sem desaparecer, perder legibilidade ou provocar reflow.
3. Tratar a seleção textual do navegador: remover seleção acidental em controles e elementos decorativos, personalizar `::selection` com a paleta do produto e manter texto, código e campos selecionáveis.
4. Nunca remover `:focus-visible` ou substituir foco de teclado por hover. Hover, foco, toque e movimento reduzido devem ter comportamento coerente.
5. Não usar `transition: all`; animar somente propriedades necessárias e respeitar `prefers-reduced-motion`.

A especificação detalhada contém os padrões CSS de referência e a matriz mínima de validação. Qualquer desvio deve ser justificado e documentado.
