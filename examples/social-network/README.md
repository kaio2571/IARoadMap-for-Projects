# Conecta — exemplo de rede social

Exemplo independente de uma interface de rede social, criado para demonstrar a aplicação do contrato de engenharia web do IA Roadmap a um produto novo (Perfil B — novo produto).

## Abrir

Abra [`index.html`](index.html) em um navegador moderno. A página é autocontida: HTML, CSS, ícones SVG e JavaScript estão no mesmo arquivo; não exige instalação, build, CDN ou conexão com serviços externos.

## O que demonstra

- Navegação desktop e móvel, feed, stories e busca.
- Publicação local de texto e imagem (limite de 5 MB por imagem).
- Curtir, comentar, salvar, compartilhar pelo mecanismo disponível no navegador e seguir perfis demonstrativos.
- Tema claro/escuro, estados vazios, notificações ilustrativas e diálogos acessíveis por teclado.
- Layout fluido, foco visível, redução de movimento e escape de conteúdo textual fornecido pelo usuário.

## Limites do protótipo

É um exemplo de interface, não um serviço de rede social. Não há autenticação, backend, banco de dados, sincronização entre usuários, persistência após recarregar, entrega real de mensagens, moderação, nem armazenamento remoto de imagens. Perfis, contagens, stories e notificações são dados fictícios. As interações são mantidas apenas na memória da página.

## Validação registrada

- Validador estático oficial do repositório: executado pelo workflow `Prototype tests` para `index.html`.
- Sintaxe JavaScript: `node --check` aprovado.
- Testes de navegador locais com Chromium 144.0.7559.96: sem erros de execução; sem overflow horizontal nos viewports de 320, 375, 390, 480, 576, 720, 768, 992, 1200 e 1440 CSS px.
- Fluxos exercitados: alternância de tema, curtir, comentar, salvar, publicar, pesquisar, estado vazio, notificações, fechamento de modal, ciclo de foco por Tab/Shift+Tab, restauração do foco após Escape, texto malicioso tratado como texto e toque na navegação móvel.
- Capturas visuais desktop e mobile foram inspecionadas durante a implementação.

**Nível declarado: V2, no escopo testado com Chromium.** Não equivale a V3 nem a uma certificação WCAG. Não foram executados teste real de zoom 200%, auditoria de contraste, leitor de tela, teste manual com tecnologias assistivas, nem matriz de navegadores além do Chromium. Essas lacunas devem ser fechadas antes de usar este exemplo como referência de conformidade ou produção.

## Relação com as regras

A implementação segue o contrato universal em [`architecture/web-design-standard.md`](../../architecture/web-design-standard.md), incluindo semântica, nomes acessíveis, foco, estados, responsividade, movimento reduzido, segurança de conteúdo e dependências locais. Por ser um produto original, não reproduz o wireframe de `references/web-design/exemplo.html`.
