# Ativos de interface e marca — Sign in with ChatGPT

**Estado:** 11 SVGs integrados; licenciamento de marca separado da licença do DevKit.  
**Origem:** [openai/sign-in-with-chatgpt-devkit](https://github.com/openai/sign-in-with-chatgpt-devkit)  
**Commit de origem:** `0a36fefeb913055c8c7a1a29b63d82b96b2e841a`

## Conteúdo integrado

- `assets/brand/` — seis variantes SVG do ChatGPT para botões, callouts, cartões, diálogos e indicadores de uso.
- `assets/icons/` — três variantes SVG de link externo.
- `assets/readme/` — dois SVGs de botão Sign in with ChatGPT usados na documentação original.
- `DEVKIT-LICENSE.txt` — cópia da licença do DevKit para preservar a proveniência.
- `ASSET-GUIDELINES.md` — instruções originais do diretório de ativos.
- `manifest.json` — inventário, commit de origem, hash do ZIP recebido e estado de validação.

Todos os 11 SVGs foram analisados como XML e passaram pelo parse. O SDK, componentes React, exemplos executáveis, imagens de demonstração e fontes binárias não foram copiados.

## Licenciamento e marcas — obrigatório

A licença **Sign in with ChatGPT DevKit Noncommercial License v1.0** não concede direitos sobre nomes, marcas, logos ou ativos visuais proprietários da OpenAI. A Seção 5 exclui esses elementos e os submete a termos separados.

Portanto:
1. Não tratar os SVGs ChatGPT/OpenAI como ativos open-source nem atribuir a eles ISC, MIT, GPL ou a licença não comercial do DevKit.
2. Utilizar marcas e botões somente em conformidade com as [diretrizes oficiais de marca da OpenAI](https://openai.com/brand/) e termos aplicáveis.
3. Não sugerir endosso ou parceria com OpenAI.
4. Preservar os arquivos originais e sua proveniência.
5. Não utilizar um logo ChatGPT para representar um provedor, modelo ou produto diferente.

O arquivo `DEVKIT-LICENSE.txt` é mantido para documentar a origem do DevKit; **ele não licencia os SVGs de marca**. Consulte também [ASSET-GUIDELINES.md](ASSET-GUIDELINES.md).

## Separação das bibliotecas

- Para símbolos funcionais genéricos da interface, utilizar primeiro a coleção [Lucide](../lucide/).
- Para logos de provedores e famílias de modelos de IA, consultar a [biblioteca canônica Provider Icons](../provider-icons/).
- Usar esta coleção somente para os componentes e a identidade visual específicos do ChatGPT.
