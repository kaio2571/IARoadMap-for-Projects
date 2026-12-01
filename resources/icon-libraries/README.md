# Catálogo de ícones e ativos gráficos

Este diretório mantém bibliotecas de interface, logos de provedores/modelos e ativos de marca com proveniência e condições de uso separadas. O índice consultável é catalog.json.

## Estado real das coleções

| Coleção | Disponibilidade no IARoadMap | Conteúdo |
|---|---|---:|
| Provider Icons — pacote principal | Arquivos versionados localmente | 1.001 SVGs |
| Provider Icons — subconjunto IAlocal | Arquivos versionados localmente | 18 ativos |
| ChatGPT/OpenAI DevKit design assets | Arquivos versionados localmente | 11 SVGs |
| Lucide 1.85.0 | Submódulo Git fixado; requer checkout do submódulo | 2.169 SVGs + 2.169 JSON |
| Font Awesome 4.7.0 | Inventário legado; ZIP não versionado | 675 SVGs catalogados |

Os 1.001 SVGs estão armazenados em provider-icons/icons/ e indexados individualmente em provider-icons/manifest-1001.json. Os outros 29 ativos locais também possuem seus próprios manifestos. O catálogo mantém Lucide como submódulo fixado e Font Awesome como pacote pendente, sem declarar essas referências como cópias locais.

## Consulta para agentes e ferramentas

```bash
python resources/icon-libraries/catalog_cli.py search adobe --collection provider-icons --json
python resources/icon-libraries/catalog_cli.py search qwen --collection provider-icons --json
python resources/icon-libraries/catalog_cli.py list --collection provider-icons --limit 1200 --json
python resources/icon-libraries/catalog_cli.py get provider-icons:bulk-adobe --json
```

O resultado de cada ativo inclui ID estável, nome do arquivo, formato, caminho local, tamanho, Git blob SHA-1 e URL Raw individual. A CLI reúne os manifestos locais e enumera os SVGs Lucide quando o submódulo estiver inicializado.

## Acesso direto a arquivos

Exemplo: resources/icon-libraries/provider-icons/icons/adobe.svg

URL individual:
https://raw.githubusercontent.com/kaio2571/IARoadMap-for-Projects/main/resources/icon-libraries/provider-icons/icons/adobe.svg

Os ativos IAlocal e OpenAI seguem o mesmo padrão de URL individual, respeitando suas condições específicas de marca.

## Lucide

A versão 1.85.0 está fixada no commit a05d1700c9aad259b076faa696107d303823bec5 como submódulo.

```bash
git clone --recurse-submodules https://github.com/kaio2571/IARoadMap-for-Projects.git
# ou, em um clone existente:
git submodule update --init --recursive resources/icon-libraries/lucide
```

Os arquivos Lucide são obtidos do repositório upstream pelo checkout do submódulo; não fazem parte fisicamente do histórico do repositório pai.

## Importação Provider Icons — 1.001 SVGs

O pacote icons.tar.gz foi importado para provider-icons/icons/. O SHA-256 da origem é d5de20a547b91c705ec90a4b5102c55861f6551e516efaa27618543d30fbbb9f. O lote contém 1.001 nomes únicos, totaliza 2.526.950 bytes descompactados e havia sido validado em XML antes do envio. O manifesto versionado registra caminho, tamanho e Git blob SHA-1 de cada arquivo. O teste de catálogo valida novamente todos os 1.001 SVGs no checkout.

## Licenças e marcas

Não existe licença coletiva para todas as coleções. Lucide segue ISC, com avisos MIT específicos para derivados do Feather. Os SVGs ChatGPT/OpenAI não são cobertos pela licença não comercial do DevKit; os direitos de marca são separados. Os logos de provedores/modelos pertencem aos respectivos titulares. Não atribuir GPL, MIT ou ISC a marcas de terceiros sem evidência específica. O pacote de terceiros ainda requer conferência das licenças por ativo antes de redistribuição.
