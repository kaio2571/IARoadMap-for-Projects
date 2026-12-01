# Catálogo de recursos reutilizáveis

Este diretório reúne recursos externos para agentes, ferramentas e aplicações. Cada entrada deve preservar proveniência, versão, licença, integridade, estado de validação e instruções de integração.

## Categorias

- [Biblioteca de ícones e Icon Explorer](icon-libraries/index.html) — busca, pré-visualização e download para agentes e desenvolvedores; [instruções para agentes](icon-libraries/AGENTS.md) e [catálogo JSON](icon-libraries/catalog.json).
- [Lucide Icons 1.85.0](icon-libraries/lucide-manifest.json) — coleção funcional com 2.169 SVGs e metadados; código-fonte versionado como submódulo Git.
- [Ativos ChatGPT/OpenAI](icon-libraries/openai-chatgpt/README.md) — 11 SVGs oficiais do DevKit; sujeitos às diretrizes de marca e termos separados.
- [Biblioteca canônica de ícones de provedores](icon-libraries/provider-icons/README.md) — fonte prioritária para logos de provedores, modelos, produtos e plataformas de IA.
- [Síntese de voz](voice/kokoro/README.md) — Kokoro-82M para conversão local de texto em fala.

## Regras do catálogo

1. Não incluir pesos/modelos grandes no Git por padrão; registrar origem e instruções de obtenção.
2. Não declarar um recurso como validado sem teste reproduzível e evidência.
3. Separar licença dos pesos, runtime, wrappers e dependências.
4. Registrar hashes; não inventar hashes para artefatos ainda não obtidos.
5. Manter benchmarks, entradas de teste e critérios de aceitação versionados.
6. Preferir execução local/offline quando isso atender aos requisitos, sem presumir compatibilidade de hardware.
7. Para submódulos, fixar commits e documentar comandos de inicialização.
8. Não presumir que logos, marcas ou ativos de identidade visual estejam cobertos pela licença do código que os distribui.
