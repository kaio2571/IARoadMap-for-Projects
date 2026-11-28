# Pesquisa de memória e recuperação — fontes adicionais

Data: 2026-11-28.

## ACE — Agentic Context Engineering
https://arxiv.org/abs/2510.04618  
ICLR 2026.

A proposta trata contexto como playbook que evolui por três funções:
- Generator: produz trajetórias e estratégias candidatas.
- Reflector: compara sucessos e falhas e extrai aprendizados.
- Curator: organiza atualizações incrementais.

O trabalho discute brevity bias e context collapse: resumos excessivamente curtos ou reescritas sucessivas podem apagar detalhes úteis. Os ganhos reportados no paper são específicos dos benchmarks estudados; não devem ser generalizados automaticamente para programação.

**Uso proposto:** incorporar o padrão como processo de aprendizagem da memória, mas exigir proveniência, versionamento, testes de regressão e rollback de cada atualização.

## MemoryAgentBench
https://proceedings.iclr.cc/paper_files/paper/2026/hash/fd1eff9dd295df50a41f2521942fa31d-Abstract.html

Quatro competências:
1. recuperação precisa;
2. aprendizado em tempo de execução;
3. compreensão de longo prazo;
4. esquecimento seletivo.

**Uso proposto:** medir não só se o runtime lembra, mas se atualiza e deixa de usar o que foi invalidado.

## STALE
https://arxiv.org/abs/2605.06527

Investiga se agentes reconhecem quando memórias antigas deixam de ser válidas, inclusive quando a nova informação não contradiz explicitamente a antiga.

**Uso proposto:** criar memória com validade temporal, relações de supersessão e testes de conflito implícito. Um fato antigo deve permanecer consultável para auditoria, mas não deve ser aplicado como estado atual.

## Agent Retrieval Bench
https://arxiv.org/abs/2607.24882

Benchmark de recuperação em repositórios reais, com tarefas como code-to-test, comentário-para-contexto, trace-to-code e impacto de edição. O estudo relata que nenhuma família de recuperação domina todas as métricas e tarefas.

**Uso proposto:** combinar busca lexical, mapa estrutural, embeddings e evidências de dependência, com orçamento e avaliação por tarefa. A arquitetura deve admitir "não encontrei evidência suficiente".

## CORE-Bench
https://arxiv.org/abs/2606.11864

Avalia recuperação em níveis de entendimento de código, localização de edição e contexto amplo de repositório.

**Uso proposto:** medir recuperação contextual, não apenas similaridade de snippets.

## Decisões derivadas

- Memória é um sistema de atualização e validade, não apenas armazenamento e busca.
- Aprendizado precisa ser incremental e reversível.
- Fatos obsoletos devem ser marcados, não apagados silenciosamente.
- Recuperação precisa de avaliação por tarefa e capacidade de abstenção.
- Nenhum método de retrieval será universalmente privilegiado sem resultados locais.
