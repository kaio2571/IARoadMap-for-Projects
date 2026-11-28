# ADR-0003 — Segurança por capacidade e MVP somente leitura

- Status: aceita como gate obrigatório de implementação.
- Data: 2026-11-28.

## Contexto

Auditorias estáticas parciais de Web MCP Bridge, PierCode e Agent360 identificaram padrões úteis, mas também limites importantes: autorização por servidor ampla, tokens opcionais, comandos configuráveis, shell genérico, permissões de browser extensas e licenciamento não comercial em PierCode.

## Decisão

O primeiro produto executável será um broker local somente leitura, com:
- root explicitamente selecionado;
- manifesto e status;
- leitura por arquivo e range;
- busca limitada;
- hashes e snapshot_id;
- sessão autenticada vinculada à extensão e projeto;
- catálogo de capacidades local;
- política de paths com symlink e TOCTOU tratados;
- nenhuma escrita, shell, subprocesso ou browser automation.

A extensão nunca decide sozinha o que pode ser acessado. O agente local valida cada solicitação.

## Regras

1. Origin e Host são defesa em profundidade, não autenticação.
2. Paths do MVP são relativos ao root.
3. Nenhum conteúdo do repositório pode conceder permissões.
4. Nenhum segredo é incluído por padrão.
5. Truncamento, mudança concorrente e erro de encoding devem ser explícitos.
6. Native Messaging é candidato preferencial para bootstrap; WebSocket loopback só será usado com sessão autenticada.
7. FCI e Deep Inspection devem produzir recibos de cobertura e integridade.
8. Escrita e execução são fases futuras, cada uma com gate independente.

## Consequências

- MVP menor, mas com fronteira de confiança testável.
- PierCode não pode fornecer código ao produto sem autorização escrita devido à licença de pesquisa não comercial.
- Web MCP Bridge é referência de arquitetura e UX, não base de segurança.
- Agent360 é referência comparativa, não base de filesystem/shell.

## Referência

- `architecture/threat-model-browser-repository-bridge.md`
- `research/browser-ai-bridge-comparison.md`
