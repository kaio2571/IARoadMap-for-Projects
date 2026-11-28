# Benchmarks e metodologia de avaliação

## Por que benchmarks convencionais são insuficientes

### Long-Horizon Software Engineering Agents (survey, 2026)
https://longhorizonswe.github.io/

O survey destaca que tarefas isoladas não avaliam adequadamente projetos que acumulam alterações. Em sua síntese, o desempenho cai quando agentes trabalham sobre patches que eles próprios produziram anteriormente; preservar o diálogo não elimina essa queda. O trabalho propõe medir retenção de funcionalidade e conformidade com requisitos ativos.

Valores reportados na página do survey para a comparação ChainSWE:
- 69,1% com correções de referência;
- 49,0% ao continuar sobre patches produzidos pelo agente;
- 47,4% quando o diálogo anterior também é mantido.

Esses números pertencem ao protocolo e configuração reportados pelo estudo; não são uma previsão universal de desempenho.

### RoadmapBench
https://arxiv.org/abs/2605.15846

115 tarefas longas de atualização de versões, em 17 repositórios e cinco linguagens. A mediana reportada é de 3.700 linhas modificadas em 51 arquivos por tarefa. Melhor resultado reportado no estudo: 39,1%.

Uso recomendado: referência para planejamento de longo horizonte e alterações distribuídas.

### ABC-Bench
https://github.com/OpenMOSS/ABC-Bench  
https://aclanthology.org/2026.findings-acl.1142/

224 tarefas, oito linguagens e 19 frameworks. Avalia exploração do repositório, edição, configuração de ambiente, implantação de serviços e testes externos de API.

Uso recomendado: referência para ciclo completo de backend.

### LongCLI-Bench
https://github.com/finyorko/longcli-bench  
https://arxiv.org/abs/2602.14337

Benchmark preliminar para programação de longo horizonte em CLI. O estudo descreve tarefas extensas, múltiplas categorias de engenharia e avaliação de requisitos novos e regressões.

Uso recomendado: estudar avaliação por etapas e tarefas extensas; auditar protocolo e disponibilidade do dataset.

### CompactionBench / APEC
https://www.microsoft.com/en-us/research/wp-content/uploads/2026/10/CompactionBench_preprint.pdf

Estuda compactação de contexto em sessões longas. O trabalho apresenta compactação progressiva assíncrona e um benchmark para avaliar sessões persistentes.

Uso recomendado: medir qualidade da memória após compactação, custo, latência, preservação de prefix cache e retomada.

## Métricas próprias

| Métrica | Definição operacional |
|---|---|
| Requirement Conformance | Requisitos ativos satisfeitos / requisitos testáveis ativos |
| Retained Functionality | Testes anteriormente aprovados que continuam aprovados |
| Regression Rate | Funcionalidades previamente aprovadas que quebraram após a mudança |
| Task Completion | Tarefas aceitas pelo verificador independente / tarefas iniciadas |
| No-Progress Rate | Ciclos sem mudança relevante no estado ou na evidência |
| Repeated Failure Rate | Repetição de uma mesma assinatura de falha sem estratégia nova |
| Recovery Success | Tarefas retomadas corretamente após interrupção / tarefas interrompidas |
| Context Precision | Itens recuperados relevantes / itens recuperados |
| Context Recall | Itens relevantes recuperados / itens relevantes conhecidos |
| Compaction Fidelity | Requisitos e decisões preservados após compactação |
| Cost per Accepted Task | Tokens, tempo e recursos por tarefa aprovada |
| Handoff Completeness | Handoffs com estado, evidência, riscos e próxima ação corretos |

## Protocolo experimental mínimo

1. Fixar versão do modelo, prompt, harness, ferramentas, ambiente e orçamento.
2. Usar o mesmo snapshot de repositório para cada condição.
3. Executar várias repetições por tarefa para medir variância.
4. Registrar trajetória, chamadas, tokens, tempo, diffs, testes e falhas.
5. Avaliar com testes externos e critérios definidos antes da execução.
6. Comparar baseline e intervenção por ablação.
7. Testar tarefas novas e regressões em funcionalidades antigas.
8. Publicar falhas e resultados negativos, não apenas sucessos.

## Benchmark próprio proposto

Criar um conjunto progressivo:
- Nível 1: geração de módulo pequeno com testes.
- Nível 2: feature multi-arquivo.
- Nível 3: bugfix com regressões.
- Nível 4: projeto com dependências e build.
- Nível 5: serviço com configuração e E2E.
- Nível 6: continuação sobre patch anterior do agente.
- Nível 7: mudança de requisito com preservação de comportamento.
- Nível 8: retomada após interrupção e compactação.
- Nível 9: tarefa com informação redundante e contraditória controlada.
- Nível 10: tarefa longa com orçamento limitado e bloqueios reais.

A conclusão só pode ser declarada após critérios de aceitação e verificações independentes.
