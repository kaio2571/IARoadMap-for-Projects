# Benchmark: Full Context vs. Retrieval

Status: protocolo proposto; sem resultados experimentais.

## Pergunta

Em tarefas de engenharia sobre um mesmo snapshot, quando a ingestão integral do código oferece melhor cobertura e precisão do que recuperação seletiva, e a que custo de tokens, latência e erros?

## Configurações

- FCI-A: pacote textual integral, sem resumo, RAG ou indexação seletiva.
- FCI-B: leitura integral em lotes determinísticos, sem resumo e sem RAG.
- FCI-C: pacote integral com mapa estrutural auxiliar, sem ocultar arquivos.
- RET-A: busca lexical e leitura seletiva.
- RET-B: recuperação estrutural/AST e grafo de dependências.
- RET-C: recuperação híbrida lexical, estrutural e semântica.
- HYB: FCI quando cabe; Deep Inspection ou recuperação auxiliar quando excede o orçamento.

## Controle experimental

Manter iguais:
- snapshot do repositório;
- modelo e versão;
- prompt de tarefa;
- ferramentas disponíveis;
- orçamento total de tokens e tempo;
- permissões e ambiente;
- critérios de aceitação e testes;
- número de repetições.

Separar resultados por tamanho do repositório, densidade de dependências, linguagem, número de arquivos e dificuldade da tarefa.

## Tarefas

1. Localizar uma implementação usada indiretamente.
2. Rastrear uma chamada através de múltiplos módulos.
3. Alterar uma interface e atualizar todos os consumidores.
4. Corrigir bug cuja causa está em arquivo não óbvio.
5. Identificar testes afetados e regressões potenciais.
6. Comparar comportamento real com documentação desatualizada.
7. Detectar configuração ou dependência não declarada.
8. Fazer mudança multi-arquivo com critérios de aceitação.
9. Identificar arquivo omitido pelo empacotador ou pelo filtro.
10. Responder perguntas sobre conteúdo colocado no início, meio e fim do pacote.

## Métricas

### Cobertura e integridade
- Manifest coverage: arquivos elegíveis incluídos / total elegível.
- Read coverage: bytes efetivamente enviados / bytes elegíveis.
- Hash integrity: arquivos cujo hash confere.
- Silent omission count.
- Truncation count.
- Duplicate inclusion count.

### Qualidade
- Pass rate de critérios de aceitação.
- Arquivos relevantes identificados.
- Defeitos introduzidos.
- Regressões.
- Falsas conclusões.
- Capacidade de apontar evidências e linhas de origem.
- Recuperação de informações em diferentes posições do contexto.

### Eficiência
- Tokens de entrada e saída.
- Tempo de preparação.
- Tempo de inferência.
- Custo monetário.
- Pico de memória e armazenamento.
- Número de chamadas ao modelo.

## Teste de posição

Criar tarefas com evidências equivalentes em arquivos posicionados no início, meio e fim do pacote. Repetir com ordem fixa e aleatória. Isso testa se presença integral se converte em utilização efetiva.

## Hipóteses

- FCI pode reduzir omissões causadas por recall imperfeito do retriever.
- FCI pode elevar custo e diluir atenção em repositórios grandes.
- Deep Inspection pode alcançar cobertura total sem exigir presença simultânea de todos os arquivos.
- Mapa estrutural pode melhorar navegação sem substituir a fonte integral.
- O melhor modo pode depender do tamanho e da topologia do repositório.

Essas hipóteses não são resultados.

## Regra de decisão

Não declarar um método vencedor por uma tarefa ou por um único modelo. Exigir múltiplas tarefas, repetições, análise de custo e intervalos de incerteza. O sistema deve preservar FCI como opção mesmo que a recuperação seletiva seja mais eficiente em alguns cenários.
