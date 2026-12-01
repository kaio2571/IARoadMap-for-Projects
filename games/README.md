# IARoadMap Arcade

Página estática de jogos localizada em games/index.html.

## Conteúdo

- Snake: movimentação por setas/WASD, pausa, direcional para toque e recorde local.
- 2048: fusão de blocos, pontuação/recorde local, setas/WASD e controles direcionais.
- Jogo da Memória: 8 pares, contagem de tentativas e reinício.
- Jogo da Velha: duas pessoas no mesmo dispositivo, placar durante a sessão e detecção de vitória/empate.

## Execução

Não há build, servidor de aplicação, CDN, fonte remota ou API. Abra index.html diretamente no navegador ou sirva a raiz do repositório:

    python3 -m http.server 8080

Acesse http://localhost:8080/games/.

## Controles

| Jogo | Teclado | Toque |
|---|---|---|
| Snake | Setas ou WASD; Espaço pausa | Direcional sob o tabuleiro |
| 2048 | Setas ou WASD | Direcional sob o tabuleiro |
| Memória | Botões de cartas | Cartas |
| Jogo da Velha | Botões do tabuleiro | Casas do tabuleiro |

## Decisões de design

A composição segue a hierarquia documentada em architecture/web-design-reference-spec.md:
- Cabeçalho global horizontal.
- Hero com título/descrição e painel lateral de instruções.
- Barra de busca/filtros antes do catálogo.
- Cards agrupados em grade com identificação e ação.
- Painel de jogo após a seleção.
- Aviso informativo e rodapé em grupos.
- Tema claro/escuro, superfícies neutras, bordas discretas, blur comedido e acento violeta.
- Reflow responsivo com breakpoints alinhados a 576 e 992 px, além do layout estreito abaixo de 380 px.

### Adaptações funcionais

O seletor de ícones/color mode da referência foi adaptado para pesquisa/categorias de jogos. Os cartões apresentam miniaturas esquemáticas geradas por HTML/CSS, em vez de logos de provedores. O painel Agent/Human foi adaptado para instruções de controles e execução local. O CTA flutuante virou atalho de retorno ao topo. Não foram reutilizados scripts, imagens, logos ou CSS proprietário da referência.

### Proveniência da referência

- references/web-design/exemplo.html — blob SHA 59243fec4037a0233974604751031253d386ea21
- architecture/web-design-reference-spec.md — especificação de hierarquia, controles, tokens, responsividade e validação.

## Persistência e privacidade

A preferência de tema e os recordes Snake/2048 usam localStorage quando disponível. Nenhuma pontuação ou dado de jogo é enviado a servidores. Quando o armazenamento está indisponível, os jogos continuam funcionando sem recorde persistente.

## Testes

python games/test_games_page.py valida IDs HTML únicos, ausência de dependências externas, existência dos quatro jogos, tokens de tema/acento, movimento reduzido e sintaxe JavaScript quando Node.js está disponível.
