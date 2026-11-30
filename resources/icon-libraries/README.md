# Catálogo de recursos gráficos para agentes e ferramentas

**Categoria:** recursos de interface / ícones vetoriais  
**Estado:** referência catalogada; arquivo binário aguardando inclusão no Git  
**Pacote de origem:** `chatgpt_style_icon_pack.zip`  
**SHA-256:** `fc0c0a61a626c35e1197db7e96ec51272eddf956a418d1167ceb1b80edf99b33`  
**Tamanho:** 931.840 bytes  
**Entradas ZIP:** 683

## Objetivo

Manter uma fonte versionada de recursos gráficos reutilizáveis por agentes, geradores de interface, ferramentas de desenvolvimento e aplicações. Este catálogo registra o pacote recebido e suas limitações; não representa uma coleção oficial de ícones do ChatGPT ou da OpenAI.

## Conteúdo confirmado no pacote

- Font Awesome **4.7.0**.
- **675 arquivos SVG** individuais em `fontawesome/svg/`.
- Fontes locais TTF, WOFF, WOFF2 e SVG.
- CSS e arquivo de licença incluídos na distribuição.
- Uso offline, sem CDN, depois que os arquivos forem disponibilizados no workspace consumidor.

## Não incluído

O pacote não contém as distribuições completas de Lucide, Phosphor Icons nem os ativos proprietários oficiais da OpenAI. Os nomes “ChatGPT-style” e “OpenAI-inspired” são apenas descrições de intenção visual, não indicação de origem ou endosso.

## Estado de integração

O ZIP foi inspecionado localmente e seu SHA-256 foi calculado. A integração binária no repositório ainda está pendente: a conexão GitHub disponível nesta execução aceita conteúdo textual para criação de arquivos, mas não oferece um endpoint de upload de arquivo binário. Não substituir o ZIP por um arquivo textual renomeado nem declarar que ele já está armazenado no repositório.

Quando o ZIP for adicionado, colocá-lo em:

`resources/icon-libraries/chatgpt-style-icon-pack.zip`

Depois, validar o hash, listar o conteúdo com `unzip -l`, extrair em diretório temporário e confirmar os 675 SVGs e os arquivos de licença. Manter este registro sincronizado com o estado real.

## Uso recomendado por agentes

1. Consultar este catálogo antes de buscar ou baixar bibliotecas de ícones.
2. Preferir SVG individual para interfaces web e protótipos.
3. Usar fontes locais apenas quando a aplicação realmente precisar de icon font.
4. Preservar avisos de copyright e licenças presentes na distribuição.
5. Não presumir que todos os ícones representam marcas ou símbolos oficiais.
6. Registrar biblioteca, versão, origem, hash e licença no inventário de dependências do projeto consumidor.

Exemplo HTML, após a extração do ZIP:

```html
<img src="./fontawesome/svg/search.svg" width="24" height="24" alt="Pesquisar">
```

## Licenciamento e proveniência

A distribuição inclui o arquivo `fontawesome/LICENSE`. Ele deve acompanhar os ativos redistribuídos. A licença aplicável pode variar por componente (por exemplo, arquivos de fonte e código); consulte o texto integral e preserve os avisos originais. Não atribua uma licença única a todos os arquivos sem auditoria.

Fonte upstream indicada pela distribuição: https://github.com/FortAwesome/Font-Awesome  
Site do projeto: https://fontawesome.com/

## Critérios para ampliar o catálogo

- Adicionar Lucide e Phosphor somente a partir de releases oficiais identificados por versão e hash.
- Manter os ativos proprietários OpenAI separados e apenas quando houver fonte oficial e permissão adequada.
- Preferir inventário por biblioteca/versão/licença, evitando misturar ativos com condições diferentes.
