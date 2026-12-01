# Catálogo de ícones e ativos gráficos

**[Abrir Icon Explorer](index.html)** — busca, pré-visualização e download individual para pessoas e agentes.  
**[Instruções para agentes](AGENTS.md)** — a biblioteca está explicitamente disponível para ser consultada e reutilizada.  
**[Catálogo JSON](catalog.json)** — inventário de máquina com caminhos, IDs e proveniência.  
**[CLI](catalog_cli.py)** — pesquisa, resolução e download individual/em lote.

## Inventário indexado

| Coleção | Quantidade | Armazenamento |
|---|---:|---|
| Provider Icons | 1.019 | 1.001 SVGs + 18 ativos curados no Git do IARoadMap |
| Lucide 1.85.0 | 2.169 | Submódulo Git fixado e Raw no commit upstream |
| ChatGPT/OpenAI | 11 | SVGs no Git do IARoadMap |
| **Total** | **3.199** | Inventário combinado |

## Para agentes

Esta coleção existe para ser utilizada por agentes de programação, design e documentação. Pesquise primeiro aqui; quando houver correspondência exata, use e preserve o arquivo original. A biblioteca oferece busca textual, manifestos JSON, URL Raw individual, CLI com validação de hash e download em lote.

Comandos de início:

    python resources/icon-libraries/catalog_cli.py search qwen --collection provider-icons --json
    python resources/icon-libraries/catalog_cli.py get provider-icons:bulk-adobe --json
    python resources/icon-libraries/catalog_cli.py download --all --collection provider-icons --output ./icons

Para abrir o Explorer localmente, execute na raiz do clone:

    python3 -m http.server 8080

Depois acesse http://localhost:8080/resources/icon-libraries/. O Explorer lê os manifestos locais por HTTP; abrir diretamente com file:// pode bloquear a leitura por política de origem do navegador.

## Coleções e proveniência

### Provider Icons
- [Coleção e manifestos](provider-icons/README.md)
- 1.001 SVGs: provider-icons/icons/
- Manifesto: provider-icons/manifest-1001.json
- 18 ativos curados: provider-icons/ialocal-curated/

### Lucide Icons 1.85.0
- [Manifesto da coleção](lucide-manifest.json)
- [Índice pesquisável de 2.169 SVGs](lucide-index.json)
- Commit upstream fixado: a05d1700c9aad259b076faa696107d303823bec5
- Licença ISC; ícones derivados do Feather mantêm avisos MIT específicos.
- Os ícones Lucide continuam como submódulo, não como cópia física no Git pai. A busca e o download usam o Raw do commit fixado.

### ChatGPT/OpenAI
- [Documentação e termos](openai-chatgpt/README.md)
- 11 SVGs no repositório.
- Ativos de marca são excluídos da licença do DevKit e seguem os termos oficiais de marca.

### Font Awesome 4.7.0
- O inventário legado de 675 SVGs continua catalogado, mas o pacote ZIP ainda não está versionado neste repositório.

## Licenças, marcas e proveniência

A disponibilidade desta biblioteca para consulta e uso por agentes não cria licença coletiva nem concede direitos irrestritos de marca ou redistribuição. Verifique os termos de cada coleção/titular antes de distribuir arquivos em produtos. Não atribua GPL-3.0, MIT ou ISC a marcas de terceiros sem evidência específica.
