# Provider Icons — biblioteca canônica de identidades visuais

**Diretório canônico:** \x60resources/icon-libraries/provider-icons/\x60  
**Índice geral:** \x60../catalog.json\x60  
**Consulta:** \x60python resources/icon-libraries/catalog_cli.py search "qwen" --collection provider-icons --json\x60

## Ativos efetivamente versionados

O subdiretório \x60ialocal-curated/assets/\x60 contém **18 arquivos locais** copiados byte a byte de \x60kaio2571/IAlocal/assets/model-brands/\x60 no commit \x60e024f404b3045895d336776373e8066194f57bcb\x60. Estão incluídos os ativos de Azure AI, Black Forest Labs, DeepSeek, F5-TTS, Gemma, Google, Kokoro, Luma, Meta/Llama, Piper TTS, PixArt, Playground, Qwen, Qwen TTS e Stability AI.

- Manifesto: [ialocal-curated/manifest.json](ialocal-curated/manifest.json)
- Atribuição: [ialocal-curated/ATTRIBUTION.md](ialocal-curated/ATTRIBUTION.md)
- Proveniência e regras: [ialocal-curated/AI-LOCAL-ICONS-v4.md](ialocal-curated/AI-LOCAL-ICONS-v4.md)

Os 18 Git blob SHAs foram preservados; o teste do catálogo verifica tamanho e identidade do blob para cada arquivo.

## Pacote canônico de 1.001 SVGs — importação pendente

O pacote \x60icons.tar.gz\x60 foi recebido e catalogado anteriormente:

- Inventário esperado: 1.001 SVGs.
- SHA-256 do arquivo: \x60d5de20a547b91c705ec90a4b5102c55861f6551e516efaa27618543d30fbbb9f\x60.
- Validação anterior registrada: 1.001/1.001 documentos XML analisados; sem caminhos inseguros ou nomes duplicados.

**Estado físico atual:** esses 1.001 SVGs ainda não estão no Git. O arquivo original não está disponível nesta sessão, portanto não será substituído por imagens encontradas aleatoriamente nem por logos de outra coleção.

Quando o arquivo original estiver disponível novamente, importar com:

\`\`\`bash
python resources/icon-libraries/import_provider_icons.py /caminho/icons.tar.gz
\`\`\`

O importador confere o SHA-256 conhecido, exige exatamente 1.001 SVGs, analisa XML, bloqueia symlinks e caminhos inseguros e cria \x60manifest-1001.json\x60 com hash por arquivo.

## Regras para agentes e contribuidores

1. Pesquisar neste diretório antes de buscar logos externamente ou criar alternativas.
2. Associar cada logo à entidade exata; não inferir equivalência por nome parecido, empresa controladora ou parentesco entre modelos.
3. Preferir os arquivos originais versionados localmente.
4. Preservar nome, bytes, atribuição, hash e proveniência.
5. Se não houver ativo correspondente, registrar a ausência antes de buscar uma fonte oficial.
6. Não atribuir uma licença coletiva a marcas de terceiros.
7. Não declarar um ativo como local apenas porque seu manifesto ou URL está no catálogo.

Os logos continuam sujeitos aos direitos dos respectivos titulares. Nenhuma licença GPL-3.0, MIT ou ISC é presumida para os arquivos de marca.
