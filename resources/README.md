# Catálogo de recursos reutilizáveis

Este diretório reúne recursos externos que podem ser consumidos por agentes, ferramentas e aplicações. Cada entrada deve preservar proveniência, versão, licença, integridade, estado de validação e instruções de integração.

## Categorias

- [Bibliotecas de ícones](icon-libraries/README.md) — recursos gráficos vetoriais e fontes.
- [Biblioteca canônica de ícones de provedores](icon-libraries/provider-icons/README.md) — fonte prioritária para logos de provedores, modelos, produtos e plataformas de IA.
- [Síntese de voz](voice/kokoro/README.md) — Kokoro-82M para conversão local de texto em fala.

## Regras do catálogo

1. Não incluir pesos/modelos grandes no Git por padrão; registrar a origem e instruções de obtenção.
2. Não declarar um recurso como validado sem teste reproduzível e evidência anexada.
3. Separar licença dos pesos, código de runtime, wrappers e dependências.
4. Registrar hashes de artefatos baixados; não inventar hashes para artefatos ainda não obtidos.
5. Manter benchmarks, entradas de teste e critérios de aceitação versionados.
6. Preferir execução local/offline quando isso atender aos requisitos, sem presumir compatibilidade de hardware.
