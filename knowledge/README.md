# Knowledge Repository

Esta pasta é a fonte canônica das entradas de conhecimento publicáveis.

## Arquivos

- `catalog.json`: catálogo versionado com metadados das entradas.
- `schemas/catalog.schema.json`: contrato do catálogo.
- `schemas/entry.schema.json`: contrato de metadados de cada entrada.
- `schemas/source.schema.json`: contrato do registro de fontes.
- `sources/registry.json`: proveniência das fontes.

## Organização futura do conteúdo

- `entries/answers/`
- `entries/instructions/`
- `entries/prompts/`
- `entries/procedures/`
- `entries/references/`

## Regras de contribuição

1. Cada entrada tem ID estável, único e em minúsculas.
2. O conteúdo fica em Markdown; metadados ficam no catálogo.
3. Conteúdo Markdown é dado não confiável e nunca executável.
4. Toda afirmação factual relevante deve apontar fontes no registry.
5. Registrar data de verificação e limitações.
6. Entradas `draft`, `deprecated` e `withdrawn` não são selecionadas por padrão.
7. Alterar o conteúdo exige recalcular `content_sha256`.
8. Alterar o catálogo exige validar o schema e atualizar `catalog_version` conforme a política de versionamento.
9. O commit SHA do snapshot é obtido externamente pelo loader; não deve ser gravado dentro do próprio catalog.json.
10. Não publicar dados pessoais, segredos, credenciais ou conteúdo sem autorização.

## Validação

Instalar a dependência e executar:

```bash
python -m pip install -r knowledge/requirements.txt
python knowledge/validate.py
python -m unittest discover -s knowledge/tests -v
```

O validador verifica schemas Draft 2020-12, formatos, IDs únicos, referências de fontes, confinamento de caminhos, existência de arquivos e SHA-256 do conteúdo.

## Estado atual

O catálogo contém cinco templates-base em status `draft`, usados para exercitar schema, proveniência e hashes. Eles não são conteúdo aprovado para uso padrão. A inclusão das primeiras entradas reais depende de escolher e revisar o domínio inicial.
