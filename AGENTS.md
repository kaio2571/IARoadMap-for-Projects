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


## Critérios obrigatórios de navegação, escrita e composição de áreas

Ao criar ou modificar qualquer site, aplique também os seguintes requisitos, em conjunto com a especificação detalhada:

1. **Navegação minimalista:** priorizar os caminhos principais, rótulos curtos e hierarquia clara. Evitar menus profundos, ações redundantes e excesso de elementos concorrendo pela atenção.
2. **Detalhes avançados sob demanda:** recolher inicialmente informações técnicas, parâmetros secundários e explicações extensas em um controle discreto escrito **“Mostrar detalhes”**. Expandir sob ação explícita, com teclado e toque, e indicar o estado aberto/fechado. Não esconder informação essencial para concluir a tarefa.
3. **Regra editorial dos terços:** organizar cada unidade de conteúdo em três níveis semânticos — mensagem principal, contexto/descrição e conteúdo de apoio/ação. Não impor divisão matemática de palavras; a regra orienta hierarquia, escaneabilidade e concisão.
4. **Áreas visualmente separadas:** distinguir áreas por superfícies e tons próximos da paleta geral, com contraste suficiente e um ícone discreto que identifique o assunto.
5. **Composição própria por área:** escolher a construção do layout conforme a função de cada área, evitando repetir mecanicamente a mesma grade ou cartão em todo o site. A estrutura-base de identidade e acessibilidade permanece consistente.
6. **Uniformidade dentro da área:** blocos que pertencem à mesma área e representam o mesmo tipo de informação devem manter anatomia, espaçamento, tipografia, alinhamento e estados uniformes.

A especificação detalhada define a hierarquia, exemplos e os testes de aceitação. Não transformar variedade de layout em inconsistência visual.
