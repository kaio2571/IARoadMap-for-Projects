# Instruções obrigatórias para agentes — Icon Library

## Esta biblioteca existe para ser utilizada

Agentes de programação, design e documentação estão explicitamente autorizados e incentivados a consultar, pré-visualizar, baixar e reutilizar os ícones desta coleção quando produzirem interfaces, protótipos, documentação, cards, seletores de modelos e componentes do IARoadMap ou de projetos relacionados.

**Regra padrão:** antes de procurar um logo externamente, desenhar um símbolo ou gerar uma substituição, pesquise nesta biblioteca. Se existir um ativo que corresponda à entidade exata, use o arquivo original.

## Descoberta

- Explorer visual: index.html
- Catálogo JSON: catalog.json
- Manifesto dos 1.001 Provider Icons: provider-icons/manifest-1001.json
- Subconjunto curado IAlocal: provider-icons/ialocal-curated/manifest.json
- Índice Lucide 1.85.0: lucide-index.json
- Ativos ChatGPT/OpenAI: openai-chatgpt/manifest.json
- CLI de pesquisa e download: catalog_cli.py

O catálogo indexa 3.199 ativos: 1.019 Provider Icons, 2.169 Lucide e 11 ativos ChatGPT/OpenAI. O Explorer mostra resultados paginados; os manifestos contêm o inventário completo.

## Fluxo recomendado para um agente

1. Pesquise a entidade, o nome do modelo/provedor ou o tipo de ícone no Explorer ou pela CLI.
2. Confirme que o arquivo corresponde exatamente à marca/entidade que será representada.
3. Use o arquivo local do clone quando disponível; caso contrário, baixe pelo raw_url devolvido pela CLI ou pelo manifesto.
4. Preserve o SVG/PNG/WebP original sempre que possível. Não redesenhe, não estilize para imitar outra marca e não converta formatos sem necessidade.
5. Registre a origem e observe as condições de licença e marca antes de redistribuir.

## Comandos da CLI

Pesquisar por nome, marca ou arquivo:

    python resources/icon-libraries/catalog_cli.py search qwen --collection provider-icons --json
    python resources/icon-libraries/catalog_cli.py search adobe --collection provider-icons --json
    python resources/icon-libraries/catalog_cli.py search brain --collection lucide --json

Resolver um ID estável e obter o link direto:

    python resources/icon-libraries/catalog_cli.py get provider-icons:bulk-adobe --json

Baixar um único ativo, resultados de pesquisa ou uma coleção completa:

    python resources/icon-libraries/catalog_cli.py download --asset-id provider-icons:bulk-adobe --output ./icons
    python resources/icon-libraries/catalog_cli.py download --query adobe --collection provider-icons --output ./icons
    python resources/icon-libraries/catalog_cli.py download --all --collection provider-icons --output ./icons
    python resources/icon-libraries/catalog_cli.py download --all --collection lucide --output ./icons
    python resources/icon-libraries/catalog_cli.py download --all --collection openai-chatgpt --output ./icons

O download usa URLs Raw públicas, não exige token e verifica SHA-1 Git ou SHA-256 quando o manifesto fornece hash. O caminho relativo da coleção é preservado dentro do diretório de saída. O padrão usa quatro transferências concorrentes.

## Acesso HTTP direto

Todos os ativos versionados no IARoadMap possuem URL Raw individual. Exemplo:

    https://raw.githubusercontent.com/kaio2571/IARoadMap-for-Projects/main/resources/icon-libraries/provider-icons/icons/adobe.svg

Para Lucide, use o Raw upstream fixado no commit a05d1700c9aad259b076faa696107d303823bec5, indicado em lucide-index.json. Não use uma branch flutuante de upstream quando a referência fixada estiver disponível.

Os manifestos JSON são públicos e podem ser recuperados sem autenticação. Prefira ler o manifesto uma vez e resolver vários arquivos por seus caminhos/URLs; não consulte a API REST do GitHub individualmente para cada ícone.

## Regras de identidade

- Nunca associe um logo pela semelhança visual, por uma empresa controladora ou por parentesco entre famílias de modelos.
- Não use o logo Meta como logo genérico de qualquer modelo; respeite o uso documentado para Llama.
- O ativo Qwen TTS é distinto do ativo Qwen geral.
- Não use ativos ChatGPT/OpenAI para representar outro provedor ou modelo.
- Se não houver correspondência exata, registre a ausência e só então procure uma fonte oficial.

## Licenças e marcas

A biblioteca autoriza agentes a consultar e selecionar ativos para os projetos, mas não cria uma licença coletiva nem concede direitos irrestritos de marca ou redistribuição. Lucide segue ISC, com avisos MIT específicos para derivados do Feather. Os SVGs ChatGPT/OpenAI são excluídos da licença do DevKit e seguem termos de marca separados. Para os demais logos de terceiros, verifique a proveniência e os termos do titular antes de redistribuir, comercializar ou sugerir endosso.

A licença de código do IARoadMap não deve ser presumida como licença dos logos e marcas presentes nesta pasta.
