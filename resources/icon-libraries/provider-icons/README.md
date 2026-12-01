# Provider Icons — biblioteca canônica de identidades visuais

**Diretório canônico:** `resources/icon-libraries/provider-icons/`  
**Formato esperado:** SVG  
**Pacote de origem recebido:** `icons.tar.gz`  
**Inventário inicial:** 1.001 arquivos SVG (2.526.950 bytes descompactados)  
**Estado:** diretório reservado e política de uso documentada; os ativos ainda aguardam inclusão individual no Git.

## Regra de prioridade

Esta é a fonte prioritária de ícones para:

- provedores e empresas de IA;
- modelos e famílias de modelos;
- produtos, plataformas e ferramentas de IA;
- integrações e serviços relacionados.

Em qualquer implementação de interface, catálogo, loja, seletor de modelos, documentação visual ou material de produto, consultar este diretório primeiro. Havendo um ativo correspondente, reutilizar o arquivo original.

## Convenção de organização

Manter os SVGs diretamente neste diretório, preservando os nomes originais do pacote sempre que possível. Não renomear em massa nem misturar coleções com licenças diferentes.

Exemplo de referência em aplicações web:

```html
<img src="/resources/icon-libraries/provider-icons/openai.svg"
     alt="OpenAI" width="24" height="24">
```

O nome acima é apenas ilustrativo; verificar o nome real do arquivo antes de referenciá-lo.

## Regras para agentes e contribuidores

1. Pesquisar aqui antes de buscar ícones externos ou criar novos.
2. Associar cada ícone à entidade exata; não inferir equivalência apenas pela semelhança do nome.
3. Preservar o SVG original e sua identidade visual.
4. Se não houver correspondência, registrar a ausência e buscar uma fonte oficial, respeitando marca e licença.
5. Não substituir um logo disponível por um ícone genérico.
6. Não inventar nomes de arquivos, URLs, marcas ou licenças.
7. Verificar XML/SVG, dimensões, referências externas e renderização antes de integrar em produção.
8. Preservar créditos, metadados e avisos de direitos autorais.

## Proveniência e validação pendentes

O pacote fornecido nesta tarefa contém 1.001 arquivos SVG. A inspeção realizada até agora confirmou contagem e extensão, não a validade de cada SVG, a correspondência de cada marca ou os direitos de redistribuição. A licença não foi identificada no inventário inicial.

A inclusão física dos SVGs no repositório e a auditoria de licenças permanecem pendentes. Não declarar que os ativos já estão disponíveis no Git até que os arquivos sejam efetivamente versionados.
