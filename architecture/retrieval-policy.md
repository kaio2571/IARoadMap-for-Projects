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


## Especialização orientada por domínio — integração DISS

A resolução de domínio descrita no [DISS](domain-intelligence-and-specialization.md) orienta a recuperação, mas não substitui a política de verdade e proveniência definida neste documento.

Regras:
1. Resolver intenção, domínio principal, subdomínios e domínios secundários antes de recuperar conhecimento especializado.
2. Consultar perfis de domínio versionados e recuperar apenas itens pertinentes ao objetivo, profundidade e risco.
3. Usar domínio para expandir a cobertura de pesquisa, não para presumir que todo conteúdo associado seja necessário.
4. Preservar as regras de autoridade por domínio deste documento: código atual, Git, requisitos, testes, decisões e permissões continuam tendo suas próprias fontes de verdade.
5. Itens recuperados devem incluir relação com o domínio, motivo de relevância, revisão, data, validade e tipo de evidência.
6. Se a classificação for PROVISIONAL, NEEDS_CLARIFICATION ou OUT_OF_TAXONOMY, reduzir a automação da escolha; pesquisar ou perguntar quando a diferença alterar a solução.
7. A busca especializada deve incluir fontes contrárias e alternativas relevantes, evitando ancoragem no primeiro resultado.
8. Domain Context Bundle e caches precisam ser invalidados quando a tarefa, taxonomia, perfil, versão da fonte, snapshot ou restrições mudarem.

O DISS não altera a hierarquia de autoridade, não transforma perfil em fonte normativa e não concede permissão para ações.


## Contrato operacional — Domain Context Bundle

O protótipo DISS Phase 2 em experiments/prototypes/domain_profile_registry.py aplica estas regras em modo experimental:

1. Cada entrada do perfil referencia um source_id registrado; a referência preserva URI, revisão, hash, algoritmo, tipo, confiança, verificação e validade.
2. O bundle vincula tarefa, workspace, snapshot, resolução, taxonomia, revisões/hash dos perfis, stamps das fontes, orçamento, estimador e versão da política.
3. Se current_source_stamps for fornecido pelo chamador confiável, revisão e hash precisam corresponder ao pin do Registry. Ausência ou divergência exclui o item; a cache key também muda.
4. Fonte expirada ou com verificação futura em relação ao relógio da construção é excluída.
5. NEEDS_CLARIFICATION, OUT_OF_TAXONOMY e BLOCKED_POLICY não podem gerar conteúdo especializado. PROVISIONAL mantém a incerteza no bundle.
6. Conteúdo de perfil e fonte é dado de referência não confiável para fins de instrução. Não pode alterar system prompt, política, permissões ou objetivo. Sinais lexicais de injection são colocados em quarentena; isso é defesa auxiliar, não garantia completa.
7. O orçamento é calculado depois das reservas. Itens não incluídos por orçamento, validade ou inspeção permanecem em exclusions, sem truncamento silencioso.
8. Cache é derivada, possui TTL e deve ser invalidada por alteração de perfil, fonte, workspace ou snapshot. Nunca é fonte de verdade nem permissão.

**Limitação atual:** o prototype aceita source stamps do chamador, mas ainda não implementa verificador de checkout/snapshot, cache distribuída ou persistência transacional. Sem stamps atuais, o bundle registra a limitação e conserva referências imutavelmente fixadas no Registry; não afirma que o arquivo remoto permanece atual.


## Política de pesquisa de domínio e elegibilidade de evidência — DISS Fase 3

A política em experiments/prototypes/domain_research_policy.json classifica fontes por source_type e trust_tier e define elegibilidade por claim_type.

Regras:
1. Uma fonte não é genericamente confiável para toda afirmação. Documentação de API pode apoiar comportamento documentado; não prova benchmark independente, segurança, licença aplicada ou conformidade jurídica.
2. O adaptador deve retornar o corpo exato usado no hash, URI, publisher, independence_group, data de publicação/atualização/consulta, versão/revisão, licença declarada e limitações.
3. Somente conteúdo com hash verificado pode sustentar uma assertion.
4. Assertions precisam identificar claim, fonte, postura (SUPPORTS/CONTRADICTS/CONTEXT), locator e trecho com hash.
5. A atualidade usa política específica por claim. Vulnerabilidades, pricing e manutenção exigem revisão mais frequente do que normas estáveis.
6. O número de grupos de publicadores independentes é contado separadamente do número de URLs. Múltiplos caminhos do mesmo publisher não simulam independência.
7. Source snippets isolados ou metadados sem corpo não fecham lacunas; retornam INSUFFICIENT.
8. Conteúdo recuperado permanece não confiável e não executa instruções.

### Separação de evidência e catálogo

- Curated reference é um hint de descoberta e metodologia, não uma assertion sobre candidato.
- EvidenceSource é uma captura de conteúdo com hash/revisão e metadados.
- EvidenceAssertion liga um trecho/locator a uma afirmação específica.
- CandidateFact e CandidateCriterion só utilizam assertions aceitas para o claim correspondente.
- Licença do documento-fonte e licença do candidato são campos diferentes; ausência de declaração permanece UNKNOWN.

### Atualidade e estado

SUPPORTED requer elegibilidade do tipo de fonte, nível de confiança mínimo, integridade, validade, atualidade e independência. PARTIALLY_SUPPORTED não satisfaz um hard requirement. CONTRADICTED/CONFLICTED precisa de revisão. STALE não deve ser usado para uma escolha atual. INSUFFICIENT mantém a lacuna aberta.

O DISS Fase 3 não acrescenta autoridade à hierarquia da Retrieval Policy. Um padrão ou registry informa o formato e a regra; ele não comprova que um produto os implementa.

9. trust_tier e publisher são declarações provenientes de conteúdo externo até que um ResearchConnector confiável os valide. O connector deve registrar publisher_identity_verified, trust_verification_method e trust_verification_ref; sem atestação, a fonte não pode entrar no Evidence Ledger como evidência elegível.
