# Local Studio — painel de IA local

Exemplo de dashboard para um produto de gerenciamento de modelos locais. Foi criado como aplicação do padrão de engenharia web do IA Roadmap a um painel técnico, com foco em navegação minimalista, separação por tarefas e informação progressiva.

## Abrir

Abra [`index.html`](index.html) em um navegador moderno. O arquivo é autocontido, sem CDN, bibliotecas remotas ou etapa de build.

## Áreas da interface

- **Visão geral:** resumo e atalhos.
- **Modelos:** catálogo demonstrativo, pesquisa, seleção e estados de carregamento.
- **Hardware:** perfil de hardware, CPU, RAM, VRAM e runtime.
- **Playground:** prompt e saída ilustrativa.
- **Atividade:** histórico das ações locais da demonstração.

A navegação lateral compacta expande por hover em dispositivos com ponteiro, e por foco de teclado. Os detalhes técnicos começam recolhidos e usam elementos expansíveis acessíveis por teclado e toque.

## Regras demonstradas

- Paleta neutra em preto, branco e cinzas; cores semânticas reservadas a atenção (amarelo), risco (vermelho) e sucesso/benefício (verde).
- Baixa densidade inicial, com informações secundárias e avançadas sob demanda.
- Separação por áreas conforme as tarefas, sem concentrar todo o produto em uma única tela.
- Transições curtas e discretas; respeito a `prefers-reduced-motion`.
- Hover como aprimoramento, nunca como único meio de interação.
- Estados e dados demonstrativos identificados explicitamente.
- Sem dependências externas; ícones SVG incorporados no próprio HTML.

Consulte também o [padrão-base de design para sites](../../architecture/web-design-standard.md), seção “Exemplo de produto — painel de IA local (Local Studio)”.

## Limites do protótipo

Este é um protótipo de frontend. Não se conecta ao Ollama, não executa modelos, não lê sensores reais de hardware, não instala dependências e não persiste dados. O endereço `127.0.0.1:11434`, os modelos, métricas e operações exibidos são referências demonstrativas, não prova de conexão ou detecção. O perfil de hardware é ilustrativo/manual.

Não declarar esta demonstração como produto integrado, telemetria real ou ambiente de produção.

## Validação e maturidade

O HTML deve passar pelo validador estático do repositório. A inclusão deste exemplo, por si só, não constitui auditoria WCAG, teste cross-browser ou certificação de desempenho. Testes de navegador, contraste medido, zoom de 200% e leitor de tela devem ser executados antes de promover o exemplo a referência de conformidade.

**Nível de validação antes da execução da CI: V0. Após aprovação do validador estático e dos testes específicos, a entrega poderá ser declarada V1. V2/V3 não são declarados nesta documentação.**
