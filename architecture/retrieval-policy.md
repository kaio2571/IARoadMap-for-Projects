# Política de verdade, contexto e recuperação

Status: proposta arquitetural para teste.

## Problema central

O runtime pode recuperar uma memória historicamente correta que já não corresponde ao repositório atual. Pode também recuperar arquivos semanticamente semelhantes, mas irrelevantes. A recuperação precisa respeitar fonte de verdade, versão, escopo e finalidade.

## Hierarquia de autoridade por domínio

A autoridade é específica ao tipo de informação:

| Domínio | Fonte primária para estado atual |
|---|---|
| Conteúdo e comportamento do código | Checkout/worktree atual e artefatos de build |
| Estado Git | HEAD, index, diff e refs efetivos |
| Dependências instaladas | Lockfiles e ambiente efetivo |
| Requisitos do produto | Especificação aprovada e alterações de escopo autorizadas |
| Resultado de testes | Logs do comando executado no snapshot identificado |
| Decisões arquiteturais | ADR vigente, com histórico de supersessão |
| Preferências de colaboração | Registro de preferência confirmado pelo usuário |
| Permissões e aprovações | Sistema de autorização externo ao mecanismo de memória |

A memória não deve sobrepor o código atual. O código também não deve sobrepor requisitos explícitos: se houver divergência entre implementação e especificação, registrar o conflito.

## Recuperação em duas fases

### Fase A — Orientação
Carregar somente:
- objetivo e critérios ativos;
- mapa compacto do projeto;
- branch/commit e estado do workspace;
- decisões aplicáveis;
- bloqueios e restrições.

### Fase B — Recuperação sob demanda
Antes de editar:
1. consultar caminhos, símbolos e dependências relevantes;
2. abrir os arquivos atuais;
3. consultar memória histórica relacionada;
4. comparar memória com o estado atual;
5. marcar divergências e obsolescência;
6. montar pacote de contexto com referências e orçamento.

## Estratégias complementares

- Busca lexical: identificadores, caminhos, erros, mensagens e nomes exatos.
- Repo map/AST: símbolos, assinaturas, imports e relações estruturais.
- Grafo: dependências, chamadas, interfaces e impacto de mudanças.
- Embeddings: conceitos e descrições sem correspondência lexical clara.
- Recuperação episódica: falhas, decisões e procedimentos anteriores.
- Abstenção: declarar evidência insuficiente quando nenhum resultado for confiável.

Nenhuma estratégia deve ser escolhida como universal. O roteador seleciona e combina métodos com base na classe da tarefa e nos resultados medidos.

## Contrato de cada item recuperado

Todo item deve vir com:
- conteúdo ou trecho;
- URI/path e intervalo;
- commit/revisão;
- tipo de fonte;
- timestamp de verificação;
- escopo;
- estado de validade;
- razão da recuperação;
- custo aproximado em tokens.

## Regra contra ancoragem em memória

Para tarefas que modificam código:
- primeiro inspecionar estado atual e arquivos relevantes;
- depois consultar memórias históricas;
- não injetar automaticamente detalhes históricos sem relevância demonstrável;
- se memória e código divergirem, usar código para descrever implementação atual e registrar conflito com requisitos/decisões.

## Atualização de memória

Fluxo sugerido:
1. propor novo registro;
2. classificar como fato, hipótese, decisão, episódio ou autoridade;
3. anexar fonte/evidência;
4. comparar com registros existentes;
5. identificar duplicata, complementaridade, contradição ou supersessão;
6. aplicar política de aprovação conforme risco;
7. versionar a alteração;
8. testar recuperação e regressão.

Registros de autoridade nunca são escritos pelo agente executor. Memória comum não pode autorizar deploy, gasto, acesso a segredo ou exclusão irreversível.

## Critérios de aceitação

- Memória obsoleta não pode ser aplicada silenciosamente.
- Requisito ativo precisa ser recuperável.
- O runtime deve conseguir mostrar por que um arquivo foi incluído no contexto.
- Recuperação sem evidência suficiente deve permitir abstenção.
- A mesma tarefa com mesmo snapshot e configuração deve produzir recuperação reproduzível, dentro da variabilidade documentada.


## Política de eficiência e orçamento de contexto

A montagem do contexto também obedece à [Norma de eficiência de geração](generation-efficiency-standard.md).

- Calcular orçamento após reservar instruções, histórico, ferramentas, saída e margem operacional.
- Registrar tokenizer, método e incerteza da estimativa.
- Não inferir janela de contexto pelo nome do modelo/plataforma.
- Preservar prefixos estáveis quando o protocolo do backend permitir; mover dados variáveis para o final sem comprometer semântica.
- Diferenciar cache de aplicação, prompt cache do provedor e KV cache de inferência.
- Invalidar bundles e caches quando snapshot, hash, modelo, template, ferramentas, permissão ou escopo mudarem.
- Medir relevância e custo do contexto; mais tokens não implicam mais compreensão.
- Se o orçamento for desconhecido, aplicar política conservadora configurada e registrar a limitação; não alegar cabimento integral.

A eficiência não autoriza omitir arquivos necessários, truncar silenciosamente ou substituir fontes por resumo sem cobertura rastreável.
