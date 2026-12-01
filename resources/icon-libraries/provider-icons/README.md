# Provider Icons — biblioteca canônica de identidades visuais

Diretório canônico: resources/icon-libraries/provider-icons/
Índice geral: ../catalog.json
Consulta: python resources/icon-libraries/catalog_cli.py search adobe --collection provider-icons --json

## Coleção principal — 1.001 SVGs

Os 1.001 SVGs do pacote icons.tar.gz foram publicados no Git em icons/. O lote contém 1.001 arquivos SVG, nomes únicos e 2.526.950 bytes descompactados.

- Manifesto por arquivo: manifest-1001.json
- SHA-256 do pacote original: d5de20a547b91c705ec90a4b5102c55861f6551e516efaa27618543d30fbbb9f
- Commit de importação: 85264f158a48649f4074a72a726bef119d886e3b

O manifesto registra ID estável, nome, caminho, formato, tamanho e Git blob SHA-1 para cada arquivo. O pipeline de testes reanalisa os 1.001 documentos XML, verifica a estrutura SVG, os tamanhos e os hashes Git.

## Subconjunto IAlocal — 18 ativos

O subdiretório ialocal-curated/assets/ contém 18 arquivos locais copiados byte a byte de kaio2571/IAlocal/assets/model-brands/ no commit e024f404b3045895d336776373e8066194f57bcb.

- Manifesto: ialocal-curated/manifest.json
- Atribuição: ialocal-curated/ATTRIBUTION.md
- Proveniência e regras: ialocal-curated/AI-LOCAL-ICONS-v4.md

## Consulta de ativos individuais

```bash
python resources/icon-libraries/catalog_cli.py search adobe --collection provider-icons --json
python resources/icon-libraries/catalog_cli.py get provider-icons:bulk-adobe --json
```

A resposta retorna o caminho local e o link Raw individual.

## Regras para agentes e contribuidores

1. Pesquisar neste diretório antes de buscar logos externamente ou criar alternativas.
2. Associar cada logo à entidade exata; não inferir equivalência por nome parecido, empresa controladora ou parentesco entre modelos.
3. Preservar nome, bytes, atribuição, hash e proveniência.
4. Não atribuir uma licença coletiva a marcas de terceiros.
5. Não declarar um ativo como local apenas porque seu manifesto ou URL está no catálogo.
6. Verificar as condições de uso de cada titular antes de redistribuir ou incorporar os ativos em produtos.

Os logos continuam sujeitos aos direitos dos respectivos titulares. Nenhuma licença GPL-3.0, MIT ou ISC é presumida para os arquivos de marca.
