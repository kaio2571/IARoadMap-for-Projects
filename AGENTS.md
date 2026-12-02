# Instruções para agentes que trabalham neste repositório

## Biblioteca visual oficial do projeto

Sempre que uma tarefa envolver logos, ícones, marcas de provedores/modelos, símbolos de interface, cards, navegação ou componentes visuais, consulte primeiro:

- [Icon Library — instruções para agentes](resources/icon-libraries/AGENTS.md)
- [Icon Explorer](resources/icon-libraries/index.html)
- [Catálogo consultável](resources/icon-libraries/catalog.json)

A coleção foi organizada deliberadamente para reutilização por agentes. Pesquise nela antes de buscar ativos externos ou gerar substitutos. Use o arquivo original que corresponda à entidade exata e mantenha as regras de proveniência, licença e identidade descritas no arquivo de instruções da biblioteca.


## Engenharia e criação de sites

Antes de criar ou alterar HTML, CSS, JavaScript, landing pages, catálogos ou painéis, siga o contrato canônico:

- [Padrão-base de design e engenharia web](architecture/web-design-standard.md) — regras universais, perfis de tarefa e níveis de validação.
- [Especificação detalhada da referência visual](architecture/web-design-reference-spec.md) — obrigatória quando a tarefa reproduzir/adaptar `references/web-design/exemplo.html`; não é um wireframe universal.
- [Roadmap de engenharia web](roadmap/web-engineering.md) — etapas implementadas e gates ainda pendentes.
- [Validador HTML/CSS estático](experiments/prototypes/web_site_validator.py) — executar sobre as páginas first-party tocadas pela mudança.

Não duplicar regras normativas neste arquivo. Em caso de conflito, seguir `web-design-standard.md`; registrar exceções funcionais e preservar evidências. A validação estática não autoriza alegações de fidelidade visual, conformidade WCAG ou funcionamento em navegador.


## Diretrizes de composição

As regras de navegação minimalista, detalhes avançados sob demanda com o rótulo **“Mostrar detalhes”**, hierarquia editorial em três níveis, separação visual entre áreas, composição adequada à função de cada área e uniformidade entre blocos equivalentes estão consolidadas em `architecture/web-design-standard.md`. Aplicá-las sem transformar a regra dos terços em quota de palavras nem a consistência visual em repetição mecânica de layouts.
