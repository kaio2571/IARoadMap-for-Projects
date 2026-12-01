# Catálogo de ícones e ativos gráficos

Este diretório mantém bibliotecas de interface, logos de provedores/modelos e ativos de marca com proveniência e condições de uso separadas. O índice consultável é \x60catalog.json\x60.

## Estado real das coleções

| Coleção | Disponibilidade no IARoadMap | Conteúdo |
|---|---|---:|
| Provider Icons — subconjunto IAlocal | Arquivos versionados localmente | 18 ativos |
| ChatGPT/OpenAI DevKit design assets | Arquivos versionados localmente | 11 SVGs |
| Lucide 1.85.0 | Submódulo Git fixado; não é cópia física no repositório pai | 2.169 SVGs + 2.169 JSON |
| Provider Icons — pacote original | Manifestado, mas ainda não versionado | 1.001 SVGs aguardando reimportação |
| Font Awesome 4.7.0 | Inventário legado; ZIP não versionado | 675 SVGs catalogados |

**Importante:** os 18 ativos IAlocal e os 11 SVGs OpenAI estão armazenados diretamente no Git do IARoadMap. Lucide continua como submódulo externo fixado. O pacote de 1.001 logos e o pacote Font Awesome ainda não foram copiados fisicamente. O índice declara esses estados sem apresentar referências externas como arquivos locais.

## Consulta para agentes e ferramentas

\`\`\`bash
# Pesquisar logos e ativos locais
python resources/icon-libraries/catalog_cli.py search "qwen" --collection provider-icons --json
python resources/icon-libraries/catalog_cli.py search "deepseek" --json

# Listar uma coleção
python resources/icon-libraries/catalog_cli.py list --collection provider-icons --json
python resources/icon-libraries/catalog_cli.py list --collection openai-chatgpt --json

# Resolver um ativo individual
python resources/icon-libraries/catalog_cli.py get provider-icons:qwen-svg --json
\`\`\`

A resposta inclui identificador estável, marca, formato, caminho no repositório, estado local e URL individual do arquivo Raw do GitHub. Quando o pacote de 1.001 SVGs for importado, o CLI também o indexará automaticamente via \x60manifest-1001.json\x60.

## Acesso direto a arquivos

Exemplo de logo versionado:

\x60resources/icon-libraries/provider-icons/ialocal-curated/assets/qwen.svg\x60

URL individual após a integração na \x60main\x60:

\x60https://raw.githubusercontent.com/kaio2571/IARoadMap-for-Projects/main/resources/icon-libraries/provider-icons/ialocal-curated/assets/qwen.svg\x60

Os ativos OpenAI seguem a mesma regra de URL individual, mas suas marcas devem obedecer aos termos oficiais da OpenAI.

## Lucide

A versão 1.85.0 está fixada no commit \x60a05d1700c9aad259b076faa696107d303823bec5\x60 como submódulo. Para materializar o checkout no clone local:

\`\`\`bash
git clone --recurse-submodules https://github.com/kaio2571/IARoadMap-for-Projects.git
# ou, em um clone existente:
git submodule update --init --recursive resources/icon-libraries/lucide
\`\`\`

Os arquivos Lucide são baixados do repositório upstream durante o checkout do submódulo; ainda não foram incorporados fisicamente ao histórico do repositório pai. O manifesto e o CLI preservam essa distinção.

## Provider Icons

O subconjunto local de 18 ativos foi copiado byte a byte de \x60kaio2571/IAlocal/assets/model-brands/\x60 no commit \x60e024f404b3045895d336776373e8066194f57bcb\x60. Os hashes Git dos 18 arquivos foram comparados durante a cópia.

O pacote adicional de 1.001 SVGs (\x60icons.tar.gz\x60, SHA-256 \x60d5de20a547b91c705ec90a4b5102c55861f6551e516efaa27618543d30fbbb9f\x60) foi previamente catalogado e validado, mas o arquivo original não está disponível nesta sessão para ser incorporado. Depois de disponibilizá-lo novamente, execute:

\`\`\`bash
python resources/icon-libraries/import_provider_icons.py /caminho/icons.tar.gz
\`\`\`

O importador exige o hash esperado e 1.001 SVGs válidos, bloqueia caminhos inseguros e nomes duplicados, preserva os nomes originais e gera manifesto individual.

## Licenças e marcas

Não existe uma licença coletiva para todas as coleções. Símbolos Lucide seguem ISC, com avisos MIT específicos para derivados do Feather. Os SVGs de marca ChatGPT/OpenAI não são cobertos pela licença não comercial do DevKit; os direitos de marca continuam separados. Os logos de provedores/modelos pertencem aos titulares respectivos. Não atribuir GPL, MIT ou ISC a marcas de terceiros sem evidência específica.
