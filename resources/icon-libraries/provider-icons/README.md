# Provider Icons — biblioteca canônica de identidades visuais

**Explorer:** [Abrir Icon Explorer](../index.html)  
**Instruções para agentes:** [AGENTS.md](../AGENTS.md)  
**Catálogo geral:** [catalog.json](../catalog.json)  
**CLI de pesquisa e download:** [catalog_cli.py](../catalog_cli.py)

## Coleção principal — 1.001 SVGs

Os 1.001 SVGs do pacote icons.tar.gz foram publicados no Git em icons/. O lote contém 1.001 arquivos SVG, nomes únicos e 2.526.950 bytes descompactados.

- Manifesto por arquivo: [manifest-1001.json](manifest-1001.json)
- SHA-256 do pacote original: d5de20a547b91c705ec90a4b5102c55861f6551e516efaa27618543d30fbbb9f
- Commit de importação: 85264f158a48649f4074a72a726bef119d886e3b

O Explorer permite pesquisar, pré-visualizar, selecionar e baixar arquivos individualmente. Para download em lote, use a CLI descrita em AGENTS.md.

## Subconjunto IAlocal — 18 ativos

O subdiretório ialocal-curated/assets/ contém 18 arquivos locais copiados byte a byte de kaio2571/IAlocal/assets/model-brands/ no commit e024f404b3045895d336776373e8066194f57bcb.

- Manifesto: [ialocal-curated/manifest.json](ialocal-curated/manifest.json)
- Atribuição: [ialocal-curated/ATTRIBUTION.md](ialocal-curated/ATTRIBUTION.md)
- Proveniência e regras: [ialocal-curated/AI-LOCAL-ICONS-v4.md](ialocal-curated/AI-LOCAL-ICONS-v4.md)

## Regra explícita para agentes

Agentes estão autorizados e são incentivados a consultar e reutilizar os arquivos desta pasta em implementações do IARoadMap. Antes de criar ou procurar um ícone, pesquise o Explorer ou execute:

    python resources/icon-libraries/catalog_cli.py search adobe --collection provider-icons --json
    python resources/icon-libraries/catalog_cli.py get provider-icons:bulk-adobe --json
    python resources/icon-libraries/catalog_cli.py download --query adobe --collection provider-icons --output ./icons

Para baixar todos os ativos da coleção Provider Icons:

    python resources/icon-libraries/catalog_cli.py download --all --collection provider-icons --output ./icons

Cada arquivo possui URL Raw individual, caminho, identificador e hash no manifesto. Os 1.001 SVGs preservam os nomes originais.

## Regras de identidade e licença

1. Associar cada logo à entidade exata; não inferir equivalência por nome parecido, empresa controladora ou parentesco entre modelos.
2. Preservar nome, bytes, atribuição, hash e proveniência.
3. Não atribuir uma licença coletiva a marcas de terceiros.
4. Não declarar um ativo como local apenas porque seu manifesto ou URL está no catálogo.
5. Verificar as condições de uso de cada titular antes de redistribuir ou incorporar os ativos em produtos.

Os logos continuam sujeitos aos direitos dos respectivos titulares. Nenhuma licença GPL-3.0, MIT ou ISC é presumida para os arquivos de marca.
