# Matriz operacional de qualidade de sites

Este documento transforma as normas de `architecture/web-design-standard.md` em uma sequência de evidências. Aplicar proporcionalmente ao escopo e risco; critérios não aplicáveis precisam de justificativa.

| Área | Verificação estática | Navegador / manual | Evidência de entrega |
|---|---|---|---|
| Baseline | commit, arquivos, dependências e referências | estado atual e fluxos existentes | snapshot, manifesto e mapa de impacto |
| HTML semântico | DOCTYPE, idioma, título, main, headings, IDs | árvore de acessibilidade e DOM final | relatório estático + browser |
| Controles | labels, nome acessível, type de button | teclado, foco, estados, clique/toque | casos por role/nome |
| Navegação | href, destinos locais, fragmentos | rotas, menus, Escape, foco e retorno | matriz de navegação |
| Imagens/ícones | alt, caminhos, metadados locais | variantes, corte, contraste e falha | origem, licença e screenshot |
| CSS | tokens/heurísticas, transition-all, reduced motion | reflow, overflow, foco, zoom | screenshots por viewport |
| JavaScript | sintaxe/lint quando configurados, URLs proibidas | fluxos, console, rede, estados e erros | logs, testes e traces |
| Acessibilidade | regras detectáveis via código/axe | leitor de tela, teclado, contraste e foco | resultados por critério aplicável |
| Responsividade | presença de breakpoints não prova layout | 320–1440 CSS px, touch, zoom 200% | screenshots e dimensões |
| Performance | tamanho/dependências como sinais | Core Web Vitals em ambiente fixo | relatório com ambiente |
| Segurança | padrões perigosos conhecidos e dependências | XSS, CSP, navegação, storage, permissão | threat review e achados |
| Fidelidade | tokens e estrutura declarada | comparação equivalente com referência | referência, viewport e diferenças |

## Níveis de evidência

- **V0 — Não avaliado:** sem execução de verificador suficiente.
- **V1 — Estrutura estática conferida:** contrato estático rodado e relatório vinculado ao snapshot.
- **V2 — Visual/funcional em navegador:** fluxos críticos, viewport, teclado/toque, console e screenshots verificados.
- **V3 — Auditoria ampliada:** V2 mais avaliação de acessibilidade automatizada e manual, performance e segurança proporcional ao risco.

## Uso do validador atual

Executar na raiz do repositório:

```bash
python experiments/prototypes/web_site_validator.py --root . \
  games/index.html resources/icon-libraries/index.html \
  --json artifacts/web-site-validation.json
```

O código de saída 0 significa ausência de erros no subconjunto estático implementado; avisos ainda exigem revisão. Código 1 significa que ao menos um erro estrutural foi encontrado.

## Limites explícitos

O validador atual não interpreta completamente HTML5, CSS ou JavaScript. Ele não executa a página, não mede contraste renderizado, não testa navegação por teclado, não inspeciona conteúdo criado por scripts e não compara screenshots. A aprovação V1 não é aprovação V2/V3.
