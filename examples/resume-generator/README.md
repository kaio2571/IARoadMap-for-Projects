# Gerador de Currículos — exemplo de interface web

Exemplo de produto web do IA Roadmap: um editor de currículos em etapas, com pré-visualização A4, exportação/backup local e apresentação guiada por rolagem. O exemplo aplica o contrato universal de engenharia web a um fluxo de formulário/editor, sem transformar a referência visual do Roadmap em um wireframe obrigatório.

## Abrir

Abra [index.html](index.html) em um navegador moderno. Não há etapa de build, instalação de pacotes ou backend.

O documento mantém HTML, CSS, JavaScript e símbolos SVG de interface no próprio arquivo. A animação aprimorada usa GSAP 3.15.0 e ScrollTrigger 3.15.0, carregados sob demanda do jsDelivr com versões fixadas e Subresource Integrity (SRI). Se a CDN estiver indisponível, a página usa a transição nativa com IntersectionObserver; o editor, os dados, a navegação e a prévia não dependem de GSAP para funcionar.

## Fluxo do produto

O editor organiza a criação em 11 etapas acessíveis por âncoras:

1. Apresentação do gerador.
2. Informações pessoais e contato.
3. Resumo profissional.
4. Experiência profissional (itens repetíveis).
5. Formação acadêmica (itens repetíveis).
6. Competências e ferramentas.
7. Certificações e cursos (itens repetíveis).
8. Idiomas (itens repetíveis).
9. Projetos relevantes (itens repetíveis).
10. Ações finais, privacidade e exportação/backup.
11. Pré-visualização do currículo.

A navegação direta por ícones/âncoras complementa o scroll snap: cada etapa procura ocupar a área de trabalho e encaixar no início do viewport, enquanto conteúdo longo continua acessível dentro do card. O estado ativo acompanha a rolagem. A prévia é atualizada enquanto os campos são editados.

## Funcionalidades demonstradas

- Campos pessoais, resumo e competências.
- Coleções dinâmicas para experiências, formações, certificações, idiomas e projetos, com inclusão, remoção e renumeração.
- Três modelos de apresentação: Profissional, Clássico e Compacto.
- Temas claro e escuro, com preferência persistida quando o navegador permite.
- Linguagem visual neutra em preto, branco e cinza, acento azul e superfícies glassmorphism com fallback sólido.
- Ícones SVG incorporados no documento.
- Animações de fade/blur e navegação por etapas; redução de movimento e transparência respeitadas.
- Pré-visualização com geometria A4 e folha de impressão, com regras @media print.
- Exportação por window.print() (salvar como PDF no diálogo do navegador).
- Exportação e importação de backup JSON.
- Salvamento opcional dos dados do currículo no localStorage, controlado pelo usuário.
- Limpeza dos dados do currículo.

## Privacidade e limites operacionais

O exemplo não possui backend, autenticação, sincronização ou chamada de API para transmitir dados do currículo. Os dados permanecem na página e no navegador. O localStorage para o conteúdo do currículo só é usado quando a opção **Salvar neste navegador** é ativada; a preferência de tema pode ser mantida separadamente. A exportação JSON cria um arquivo local, e a impressão usa a função nativa do navegador.

Em computador compartilhado, não ative o salvamento local e use **Limpar currículo** ao terminar. O backup JSON pode conter dados pessoais: armazene-o e compartilhe-o com o mesmo cuidado de um currículo.

O arquivo não é um serviço de recrutamento, não verifica a veracidade das informações e não promete compatibilidade perfeita com todo ATS. O resultado de impressão depende do navegador, das opções de papel/margem e da fonte disponível. A área de prévia usa as mesmas dimensões A4 e regras de impressão, mas a paginação final deve ser conferida no diálogo de impressão.

## Contratos e decisões aplicados

- [Padrão de design e engenharia web](../../architecture/web-design-standard.md): HTML semântico, hierarquia editorial, navegação objetiva, foco visível, responsividade, estados de interface e conteúdo seguro.
- [Roadmap de engenharia web](../../roadmap/web-engineering.md): níveis de validação V0–V3 e distinção entre verificações estáticas, testes em navegador e auditoria ampliada.
- [Perfil Glassmorphism](../../architecture/glassmorphism-visual-profile.md): base neutra, profundidade limitada, fallback sem blur, transparência reduzida e movimento reduzido.
- [Norma de eficiência de geração](../../architecture/generation-efficiency-standard.md): evitar trabalho/dependências desnecessárias; GSAP é melhoria progressiva, não requisito funcional.
- [AIVP](../../architecture/artifact-intelligence-verification-protocol.md): reinspeção do artefato, execução e evidências não são inferidas a partir da simples geração do HTML.

### Proveniência de bibliotecas e ativos

- **GSAP / ScrollTrigger 3.15.0:** carregados do jsDelivr apenas para animações. As URLs estão fixadas por versão e o carregamento dinâmico define SRI, crossOrigin="anonymous", política de referrer e timeout. O código do GSAP não é copiado para este repositório. A página registra a licença Standard No-Charge da GreenSock e sua referência oficial no comentário do código. Confirme os termos aplicáveis antes de redistribuir ou adaptar a biblioteca fora deste exemplo.
- **Ícones Lucide 1.85.0:** símbolos SVG incorporados a partir da coleção canônica do Roadmap, com proveniência registrada no catálogo da biblioteca. A coleção usa licença ISC e mantém avisos MIT para ícones derivados do Feather; os avisos correspondentes devem ser preservados quando os ativos forem extraídos ou redistribuídos isoladamente. Os desenhos incorporados são ativos de interface, não logos de marcas.
- Não são carregadas fontes remotas, imagens remotas, folhas CSS remotas nem frameworks de interface.

## Testes e validação

O contrato específico da página está em [test_page.py](test_page.py). O workflow Prototype tests executa esse contrato e o validador estático oficial do Roadmap para index.html.

**Estado documental inicial:** os testes específicos podem ser executados localmente com python examples/resume-generator/test_page.py. O nível V1 depende da aprovação do validador estático executado pela CI. V2 requer também execução dos fluxos críticos em navegador e evidência de renderização/console; V3 requer auditoria ampliada de acessibilidade, contraste, segurança, desempenho e regressão visual. Não declarar conformidade WCAG ou prontidão de produção apenas com a demonstração.
