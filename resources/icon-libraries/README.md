# Catálogo de recursos gráficos para agentes e ferramentas

Este diretório separa ícones funcionais, logos de provedores e ativos de identidade visual de terceiros. Cada coleção mantém sua própria proveniência, versão e condições de uso.

## Coleções integradas

### Lucide Icons 1.85.0

- **Estado:** integrado como submódulo Git fixado na versão 1.85.0.
- **Conteúdo:** 2.169 SVGs e 2.169 arquivos JSON de metadados.
- **Validação:** 2.169/2.169 SVGs passaram pelo parse XML.
- **Licença:** ISC; ícones derivados do Feather têm aviso MIT específico. Consulte o arquivo `LICENSE` dentro do submódulo.
- **Diretório:** [lucide/](lucide/)
- **Manifesto:** [lucide-manifest.json](lucide-manifest.json)
- **ZIP oficial:** [lucide-icons-1.85.0.zip](https://github.com/lucide-icons/lucide/releases/download/1.85.0/lucide-icons-1.85.0.zip)

Para obter o conteúdo ao clonar o Roadmap, use `git clone --recurse-submodules`. Em um clone existente, execute:

```bash
git submodule update --init --recursive resources/icon-libraries/lucide
```

Use Lucide para símbolos funcionais de interface: navegação, estados, ações e controles. Não substitua logos de provedores/modelos por ícones genéricos quando houver correspondência na coleção canônica.

### Ativos de interface e marca ChatGPT/OpenAI

- **Estado:** 11 SVGs integrados diretamente.
- **Conteúdo:** seis variantes de marca ChatGPT, três ícones de link externo e dois botões SVG de documentação.
- **Validação:** 11/11 SVGs passaram pelo parse XML.
- **Direitos:** ativos de marca não recebem licença open-source presumida. A licença não comercial do DevKit não cobre os nomes, marcas, logos ou ativos visuais da OpenAI.
- **Diretório:** [openai-chatgpt/](openai-chatgpt/)
- **Manifesto:** [openai-chatgpt/manifest.json](openai-chatgpt/manifest.json)
- **Origem:** [OpenAI Sign in with ChatGPT DevKit](https://github.com/openai/sign-in-with-chatgpt-devkit)

Consulte obrigatoriamente [README da coleção](openai-chatgpt/README.md) e as [diretrizes de marca da OpenAI](https://openai.com/brand/) antes de utilizar os arquivos. O SDK, os componentes React e os exemplos do DevKit não foram incorporados.

## Biblioteca canônica de logos de provedores/modelos

- [Provider Icons](provider-icons/README.md) — primeira fonte a consultar para marcas de provedores, empresas de IA, modelos e famílias de modelos.
- Inventário catalogado: 1.001 SVGs recebidos e validados estruturalmente.
- **Estado físico:** os SVGs individuais da coleção Provider Icons ainda aguardam inclusão no Git.
- Proveniência e licença precisam ser verificadas por ativo antes de redistribuição.

## Font Awesome 4.7.0

- Inventário catalogado: 675 SVGs, CSS, fontes e licença.
- O pacote ZIP original permanece catalogado, mas ainda não está versionado neste repositório.
- Consulte o manifesto legado `manifest.json` e preserve os avisos de licença.

## Regras de integração

1. **Símbolos de interface:** consultar Lucide primeiro.
2. **Marcas de IA e modelos:** consultar `provider-icons/` antes de buscar ou desenhar alternativas.
3. **Marcas ChatGPT/OpenAI:** usar somente os arquivos específicos da coleção OpenAI e respeitar os termos de marca.
4. Não trocar identidade de marca por semelhança visual ou textual.
5. Não declarar uma licença coletiva quando a coleção mistura ativos com titulares e condições diferentes.
6. Não usar CDN/remoto quando o ativo local adequado estiver integrado e autorizado.
7. Preservar arquivos de licença, atribuições, hashes e proveniência.

## Proveniência

Os manifestos individuais registram versões, commits, hashes dos pacotes recebidos, contagens e validações. A presença de um ativo no catálogo não significa autorização irrestrita de uso comercial ou de marca.
