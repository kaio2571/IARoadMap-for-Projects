# Arcade — matriz de implementação e evidências

**Repositório de referência:** `kaio2571/IARoadMap-for-Projects`  
**Branch:** `feature/games-site-evidence-based`  
**Referência visual:** `references/web-design/exemplo.html`  
**Commit-base inspecionado:** `ed6c488fd698144414cdbe3991c6e550dba23774`  
**Normas aplicadas:** `architecture/web-design-standard.md` e `architecture/web-design-reference-spec.md`  
**Entrega:** `games/index.html` (site estático autocontido).

## 1. Mapeamento de evidências para o produto

| Referência observada | Implementação Arcade | Classe | Justificativa |
|---|---|---|---|
| Cabeçalho com marca, navegação e CTA | Marca Arcade, links Jogos/Sobre/Informações e CTA | E + A | Preserva a hierarquia; nomes e destinos pertencem ao produto |
| Hero com título, descrição, ações e painel lateral | Hero Arcade e painel “Como jogar” | E + A | Mantém a composição; conteúdo é instrução real do catálogo |
| Painel com seletor segmentado e snippet copiável | Alternância Jogador/Desenvolvedor e botão copiar | E + F + A | A função é implementada localmente; não se atribui comportamento à referência |
| Barra de ferramentas antes do catálogo | Busca, modo Colorido/Mono e tema | E + F + A | Pesquisa filtra títulos/categorias; modo mono afeta capas; tema altera tokens |
| Catálogo em seções e cartões | Grade de jogos com capa, título, categoria, resumo e ação | E + A | Estrutura de cartões adaptada de ícones para jogos |
| Ação flutuante | “Ver jogos” com âncora para o catálogo | E + A | CTA útil sem inventar integração externa |
| Avisos e rodapé | Nota sobre funcionamento local e rodapé informativo | E + A | Conteúdo legal/operacional próprio; sem copiar textos ou contatos da origem |

## 2. Evidência versus adaptação versus lacuna

- **E — Evidência direta/visual:** o padrão de referência apresenta header, hero, painel lateral, controles segmentados, busca, grade de cartões, CTA flutuante e rodapé nessa ordem.
- **A — Adaptação:** ícones de provedores foram substituídos por capas abstratas próprias para jogos; os grupos por marca foram adaptados para um catálogo único de jogos; os controles de tema e apresentação foram mantidos.
- **F — Contrato funcional implementado:** busca parcial sem diferenciar caixa, filtro Colorido/Mono, tema claro/escuro persistente, alternância de instruções e cópia, modal de jogo, Jogo da Velha e Jogo da Memória.
- **L — Lacuna:** não foi feita comparação de screenshots renderizados em navegador nesta execução. A semelhança de composição foi mapeada pelo HTML e pela especificação; fidelidade pixel a pixel não é declarada. Testes em leitores de tela e dispositivos físicos também não foram executados.

## 3. Contratos funcionais

| Controle | Evento e resultado | Estados/recuperação |
|---|---|---|
| Links de navegação | Navegam por âncoras internas | foco nativo; destinos existentes |
| Busca | Filtra nome e categoria enquanto digita | vazio e estado sem resultados |
| Colorido/Mono | Alterna saturação das capas | seleção exposta por `aria-pressed` |
| Tema | Alterna claro/escuro e tenta persistir preferência | fallback se localStorage indisponível |
| Jogador/Desenvolvedor | Troca texto de instrução | seleção exposta por `aria-pressed` |
| Copiar dica | Copia o texto atual | fallback selecionável quando Clipboard API falha |
| Jogar agora | Abre diálogo com jogo local | foco no fechar; Escape e clique no backdrop fecham |
| Reiniciar | Reinicia a partida ativa | estado inicial reconstruído |

## 4. Jogos incluídos

1. **Jogo da Velha:** dois símbolos, alternância de turno, detecção de vitória/empate e reinício.
2. **Jogo da Memória:** oito pares, embaralhamento, bloqueio temporário durante comparação, contagem de movimentos e detecção de conclusão.

Ambos rodam no navegador, sem backend, CDN, conta, telemetria ou dependência de terceiros.

## 5. Responsividade e acessibilidade implementadas

- Breakpoints CSS em 900 px e 575 px; composição de desktop empilha em telas estreitas.
- Grid de três, duas e uma coluna conforme espaço.
- Campo de busca com rótulo acessível; navegação semântica; botões nativos; diálogo com `aria-modal`, título e estado anunciado.
- Estados de seleção com `aria-pressed`; fechamento via Escape; foco inicial no controle de fechar.
- Respeito a `prefers-reduced-motion`.
- Tema usa `color-scheme` e tokens semânticos.

**Validação pendente:** executar testes reais em 320, 375, 480, 576, 768, 992, 1200 e 1440 px, zoom 200%, navegação completa por teclado, leitores de tela e auditoria de contraste. Não declarar conformidade WCAG sem essa verificação.

## 6. Licença e ativos

O README do repositório informa que a licença ainda não foi definida. Portanto, esta entrega não declara licença GPL/MIT e não altera a licença do repositório. As capas são composições CSS próprias; não foram incorporados logos, imagens ou código do LobeHub. A referência foi usada apenas para reconstrução independente de padrões estruturais.

## 7. Execução

Abra `games/index.html` diretamente em um navegador moderno. Não há etapa de build nem instalação de dependências.

## 8. Critério de conclusão

A implementação cobre a estrutura principal e as interações descritas acima. A validação funcional estática foi revisada por inspeção do código; renderização comparativa, testes automatizados de navegador, auditoria de contraste e validação em hardware real permanecem explicitamente pendentes.


## 9. Segunda revisão — vidro, textura e movimento

A primeira versão deixou de reproduzir parte importante da materialidade visual da referência. A revisão adicionou uma camada de vidro e movimento independente, baseada nas evidências diretas agora catalogadas em `architecture/web-design-material-motion-spec.md`.

**Evidências da referência inspecionada:** barra flutuante com saturação 180% e blur de 16 px; painel com blur de 16 px; camadas superiores com blur de 1–2 px e máscaras lineares; luz radial dourada com opacidade 0,05; underline em gradiente; entradas em perspectiva 3D; entradas direcionais/verticais; movimentos flutuantes de 3–6 px; pulsos de glow e transições de 0,2–0,3 s.

**Correções visuais no Arcade:**
- header translúcido com saturação e blur;
- painel, cartões, aviso e diálogo com superfícies de vidro, bordas reflexivas e sombras internas/externas;
- luzes radiais ambientais e reflexos lineares discretos;
- cartões com entrada progressiva, realce ambiental e movimento sutil da capa;
- painel com entrada de opacidade/blur e flutuação de baixa amplitude;
- CTA flutuante com vidro e elevação;
- overlay/modal com blur e entrada suave;
- estados hover dos botões e células com transições específicas;
- suporte a `prefers-reduced-motion` para desativar animações decorativas.

**Limitações:** CSS estático e inspeção de código foram revisados, mas ainda não há screenshots comparativos renderizados nem medição de desempenho GPU em hardware real. Blur e texturas foram reconstruídos independentemente; não foram copiados CSS, classes ou keyframes do site de referência. Não declarar equivalência pixel a pixel até a comparação visual.

## 10. Terceira revisão — paleta e tipografia alinhadas à referência

A revisão anterior preservava decisões próprias que divergiam da página de referência: roxo como primária, gradientes saturados nas capas e stack Inter/system. Isso foi corrigido em `games/index.html` com tokens semânticos de tema e overrides tipográficos.

**Paleta aplicada:**
- Canvas: claro `#f8f8f8` / escuro `#000000`.
- Superfície: claro `#ffffff` / escuro `#0d0d0d`; elevado escuro `#1a1a1a`.
- Texto primário: `#1f1f1f` / `#e6e6e6`; secundário `#666666` / `#b4b4b4`.
- Bordas: `#e3e3e3` / `#202020`; borda secundária `#eeeeee` / `#1a1a1a`.
- Primária neutra: `#222222` / `#eeeeee`; hover `#333333` / `#ffffff`.
- Links/status usam cores semânticas específicas; não viram cor global da marca.
- Capas deixaram de usar gradientes saturados roxo/laranja/azul/verde como decoração padrão.

**Tipografia aplicada:**
- Stack Geist com fallback nativo de plataforma; código em stack Geist Mono/monoespaçado.
- Hero: 48 px desktop / 32 px mobile, peso 700, line-height 1.2, tracking -0.03em.
- Lead: 20 px desktop / 16 px mobile, peso 400, line-height 1.6.
- Seções: 24 px; títulos de card/painel: 20 px; body: 14 px; captions/metadados: 12 px.
- Hierarquia por peso, escala, line-height e cor semântica; sem uppercase artificial ou gradientes de texto.

**Fonte de tokens:** a página de Design Tokens do Lobe UI documenta os valores semânticos light/dark e o stack tipográfico. A especificação em `architecture/web-design-material-motion-spec.md` agora registra paleta, preenchimentos, tipografia e regras de escrita como critérios normativos.

**Limitação remanescente:** a reconstrução foi feita por inspeção de código e tokens publicados. A comparação de screenshots renderizados em navegador, nos mesmos viewports e temas, ainda é necessária antes de declarar equivalência pixel a pixel.

## 11. Quarta revisão — fontes Geist locais

As famílias tipográficas foram incorporadas ao próprio repositório, sem CDN ou dependência de fontes instaladas no sistema:
- `games/assets/fonts/Geist-Variable.woff2` — Geist Sans variável.
- `games/assets/fonts/GeistMono-Variable.woff2` — Geist Mono variável.
- `games/assets/fonts/OFL.txt` — SIL Open Font License 1.1.

A origem foi fixada no repositório oficial `vercel/geist-font`, commit `ef2597cfc42f4797676df105517ccc0a1cfa6569`. O HTML declara `@font-face`, pesos 100–900, `font-display: swap` e preload local para ambas as famílias. O fallback de sistema permanece apenas como contingência.

**Validação estática:** arquivos binários foram recuperados via GitHub, adicionados como blobs e versionados no branch. A validação em navegador, confirmação por `document.fonts.check()` e screenshots comparativos ainda serão executadas pelo workflow de Playwright; não declarar essas etapas concluídas até o CI produzir artefatos.

## 12. Validação visual automatizada e correção responsiva

O workflow `.github/workflows/arcade-visual-compare.yml` executa Chromium via Playwright, captura a referência e o Arcade em 1440×1000 e 390×844, testa temas claro/escuro e registra métricas computadas em `report.json`. Os WOFF2 são verificados com `document.fonts.check()`.

**Primeira execução concluída:** as fontes Geist e Geist Mono carregaram localmente com sucesso. O relatório confirmou no body da referência e no Arcade: família Geist, 14 px, peso 400, line-height de aproximadamente 22 px, texto #1f1f1f e fundo #f8f8f8.

**Problema encontrado pela inspeção das capturas:** o CTA fixo do Arcade sobrepunha os controles de tema no viewport móvel. Corrigido ocultando o CTA flutuante em telas até 575 px; o CTA principal continua no cabeçalho.

**Limitação da referência:** a página `references/web-design/exemplo.html` retornou o estado de erro da aplicação (“Something went wrong”) durante a captura, tanto no desktop quanto no mobile. O screenshot de referência não contém o conteúdo principal esperado. Portanto, as capturas e métricas verificam carregamento das fontes, tokens globais e responsividade do Arcade, mas não permitem atestar equivalência geométrica integral do layout. O script passou a identificar e registrar explicitamente esse estado em vez de tratá-lo como uma referência visual válida.

Artefatos Playwright: screenshots desktop/mobile, temas claro/escuro e `report.json`, publicados no GitHub Actions por 14 dias.
