# Norma do Ciclo de Engenharia de Mudanças e Gates de Merge

**Identificador:** `software-change-lifecycle`  
**Versão:** 1.0.0  
**Status:** norma operacional transversal obrigatória para tarefas abrangidas pelo IA Roadmap.  
**Data:** 2026-12-16  
**Escopo:** mudanças de código, testes, documentação, configuração, schemas, dados, infraestrutura, integrações e artefatos de software.

## 1. Objetivo e autoridade

Esta norma transforma a experiência acumulada em mudanças de software — incluindo falhas de integração causadas por auditoria incompleta, contratos de teste desatualizados e validações executadas em revisões diferentes — em um ciclo de engenharia verificável.

Toda mudança deve seguir sete etapas: **Auditoria → Arquitetura → Testes → Implementação → Integração → CI → Merge**. A sequência é um conjunto de gates de saída, não um ritual de documentação. O esforço deve ser proporcional ao risco, impacto e complexidade; etapas não aplicáveis devem ser justificadas e registradas, nunca ignoradas silenciosamente.

Esta norma complementa e não substitui:
- [Contrato operacional mestre para agentes](../AGENTS.md);
- [AIVP — Artifact Intelligence & Verification Protocol](artifact-intelligence-verification-protocol.md);
- [Norma de Manipulação Inteligente de Código](intelligent-code-manipulation.md);
- [Norma de Execução Autônoma, Evidência e Comunicação](autonomous-execution-and-communication-standard.md);
- [Garantia de qualidade e validação independente](../.agents/skills/quality-assurance-validation/SKILL.md);
- [Estratégia de testes](../.agents/skills/test-strategy-design/SKILL.md);
- contratos especializados do domínio afetado.

Quando houver requisito mais específico, aplicar ambos. Esta norma não concede permissões, não substitui aprovação humana e não autoriza publicação ou merge por si só.

## 2. Ciclo obrigatório de sete etapas

| Etapa | Critério de saída obrigatório |
|---|---|
| **Auditoria** | Mapear arquivos, responsabilidades existentes, dependências, consumidores, contratos, testes, configuração, workflows e baseline da revisão exata. |
| **Arquitetura** | Identificar responsabilidades, interfaces, estados, invariantes, fluxos, compatibilidade, alternativas e impactos antes do patch. |
| **Testes** | Definir critérios e verificações antes de modificar; preparar testes de regressão e integração proporcionais ao comportamento e ao risco. |
| **Implementação** | Aplicar alterações pequenas, isoladas, reversíveis e rastreáveis aos critérios; preservar comportamento aceito e não tocar no que não pertence ao escopo. |
| **Integração** | Exercitar os fluxos completos entre componentes e consumidores reais; verificar estados, falhas, recuperação, fallback e cleanup aplicáveis. |
| **CI** | Aprovar os gates obrigatórios em todos os ambientes suportados relevantes, vinculados ao SHA exato que será integrado. |
| **Merge** | Integrar somente após todos os gates obrigatórios aprovados, revisão final do diff, ausência de bloqueios e autorização compatível com a operação. |

### 2.1 Auditoria — conhecer o estado real antes de propor

Antes de editar:
1. Confirmar repositório, branch, HEAD, snapshot, working tree e alterações preexistentes.
2. Ler os contratos, ADRs, instruções locais, documentação e fontes relevantes na revisão atual. Nome, snippet, memória ou histórico não substituem inspeção do conteúdo necessário (AIVP).
3. Mapear arquivos e responsabilidades, dependências diretas e indiretas, imports, chamadores, consumidores, APIs, eventos, schemas, armazenamento, configuração, migrações, testes, documentação e workflows afetados.
4. Registrar comportamento aceito (baseline), comportamento defeituoso ou requisito novo, critérios de aceitação e efeitos colaterais possíveis.
5. Separar fatos observados, inferências, hipóteses e desconhecidos. Ampliar a inspeção quando uma lacuna puder alterar a solução ou o risco.

**Gate de saída:** existe um mapa de impacto suficiente para justificar o escopo; não há dependência crítica desconhecida tratada como se estivesse compreendida.

### 2.2 Arquitetura — definir contratos antes de editar

Antes do patch:
1. Identificar a responsabilidade de cada componente afetado e o que deve permanecer fora dele.
2. Mapear interfaces de entrada/saída, formatos, eventos, erros, estados, ciclo de vida, cancelamento, timeout, fallback, cleanup e invariantes relevantes.
3. Verificar consumidores e compatibilidade: chamadas, eventos, persistência, configurações, versões, migrações e testes que dependem do contrato.
4. Relacionar requisito → componente responsável → mudança proposta → verificação prevista.
5. Comparar alternativas proporcionais, incluindo a menor alteração coerente, seus trade-offs, riscos e plano de rollback.
6. Atualizar o plano se a auditoria demonstrar que a abordagem inicial é inadequada; não mudar escopo ou arquitetura material silenciosamente.

**Gate de saída:** responsabilidades e contratos são explícitos, consumidores foram considerados, e a solução não depende de pressupostos críticos sem tratamento.

### 2.3 Testes — definir o oráculo antes do patch

Antes de modificar código de produção:
1. Converter cada critério de aceitação em comportamento observável, cenário, oráculo, método e evidência esperada.
2. Criar ou atualizar primeiro o teste de regressão quando o defeito for reproduzível; sempre que viável, confirmar que o teste falha antes da correção e passa depois dela.
3. Escolher níveis adequados à arquitetura: estático, unitário, componente, contrato, integração, end-to-end, resiliência, concorrência, segurança, desempenho, visual ou hardware.
4. Cobrir, conforme o risco, sucesso, erro, vazio, limites, cancelamento, timeout, recuperação, fallback, cleanup e regressões de fluxos próximos.
5. Testar **comportamentos e contratos observáveis**, não nomes privados, estrutura incidental ou uma implementação específica. Inspeções estruturais são permitidas quando protegem uma fronteira arquitetural explícita e estável.
6. Quando a arquitetura mudar intencionalmente, atualizar no mesmo conjunto lógico de mudanças os contratos de teste, fixtures e consumidores afetados. Não remover assertions ou relaxar critérios somente para deixar a suíte verde.
7. Para mudanças puramente documentais ou não executáveis, definir antes da edição verificações adequadas: integridade, links, consistência, formato, referências e validação do conteúdo alterado.

**Gate de saída:** há um plano de testes rastreável a cada requisito e os testes necessários foram criados/atualizados antes da implementação, ou a exceção foi justificada.

### 2.4 Implementação — modificar o mínimo coerente

Durante o patch:
1. Trabalhar em branch/worktree isolada e manter checkpoint ou caminho de rollback proporcional ao risco.
2. Fazer alterações pequenas, semanticamente coesas e rastreáveis ao objetivo e aos critérios de aceitação.
3. Manter juntas as alterações que precisam funcionar como unidade (por exemplo, implementação, teste de regressão e documentação do mesmo contrato); não fragmentar artificialmente.
4. Preservar interfaces, compatibilidade, segurança, licenças, convenções e comportamento aceito fora do escopo.
5. Não introduzir dependências, subsistemas, refatorações amplas ou mudanças não solicitadas sem justificativa e autorização.
6. Não desativar checks, remover testes, suprimir erros ou reduzir cobertura para obter aprovação.
7. Reinspecionar arquivos e diff após a edição; verificar que cada alteração tem vínculo com um requisito ou controle necessário.

**Gate de saída:** o patch é mínimo e coerente, reversível, revisado contra o baseline e acompanhado pelas verificações definidas.

### 2.5 Integração — validar o fluxo completo

Antes de declarar a solução integrada:
1. Testar os componentes juntos pelas fronteiras reais: API, eventos, runtime, armazenamento, interface, voz, animação, workers ou hardware, conforme o escopo.
2. Revalidar jornadas completas, não apenas funções isoladas. O sucesso de testes unitários ou de um componente não comprova integração.
3. Cobrir transições entre estados, ordem temporal, concorrência, cancelamento, falhas parciais, recuperação, fallback e encerramento/cleanup quando aplicável.
4. Exercitar o comportamento no navegador, serviço, sistema operacional ou dispositivo real quando esse ambiente fizer parte dos critérios de aceitação.
5. Comparar o estado final com o baseline e procurar regressões em consumidores adjacentes.
6. Registrar limitações de ambiente. Se um alvo obrigatório não estiver disponível, marcar a validação como NOT_RUN/BLOCKED/INCONCLUSIVE e não declarar integração comprovada.

**Gate de saída:** os fluxos ponta a ponta exigidos pelos critérios foram exercitados; as lacunas restantes estão explícitas e não são apresentadas como sucesso.

### 2.6 CI — validar a revisão exata

Antes do merge:
1. Executar todos os workflows e checks obrigatórios definidos pelo repositório e pelo escopo da mudança.
2. Cobrir as versões, sistemas operacionais, toolchains, navegadores e plataformas suportadas que forem relevantes para os arquivos alterados.
3. Confirmar que os checks aprovados pertencem ao **mesmo HEAD SHA** que será integrado. Execução verde de commit anterior não valida commit posterior.
4. Classificar falhas como produto, teste/contrato desatualizado, ambiente, dependência ou runner; preservar logs e corrigir a causa correspondente.
5. Distinguir PASS, FAIL, BLOCKED, NOT_RUN, UNKNOWN e INCONCLUSIVE. CI verde comprova apenas os jobs e cenários que realmente foram executados.
6. Não desabilitar workflows, esconder falhas, enfraquecer asserts ou alterar thresholds sem uma decisão arquitetural justificada e aprovação apropriada.

**Gate de saída:** todos os checks obrigatórios do SHA candidato ao merge estão aprovados; nenhuma falha, execução pendente ou ambiente obrigatório ausente é convertido em PASS.

### 2.7 Merge — integrar somente após os gates

Antes de integrar:
1. Confirmar aprovação das etapas aplicáveis e dos checks obrigatórios no SHA exato da branch.
2. Reinspecionar o diff completo, arquivos incluídos, escopo, documentação, testes, versões e estado de merge/conflicts.
3. Confirmar revisões independentes e aprovações exigidas pelas regras do repositório.
4. Confirmar que a branch não avançou depois dos checks; se o HEAD mudar, executar novamente os checks aplicáveis para a nova revisão.
5. Verificar que a operação de merge/publicação está autorizada. Esta norma define o gate técnico; não concede autorização para executar a operação.
6. Registrar PR, branch, SHA de origem, SHA de integração e método utilizado.

**Gate de saída:** merge concluído somente quando a plataforma confirmar a integração. PR aberta, pronta para revisão, aprovada ou mergeável ainda não significa merged.

## 3. Retorno de etapa e tratamento de falhas

O ciclo não é linear quando surgem evidências novas:
- falha de auditoria retorna à inspeção e ao mapa de impacto;
- conflito de contrato retorna à arquitetura e ao plano de compatibilidade;
- teste que não reproduz o requisito retorna à matriz de aceitação;
- falha de implementação retorna ao patch sem alterar critérios silenciosamente;
- falha de integração exige localizar a fronteira e testar novamente o fluxo completo;
- falha de CI exige classificar a causa e validar o novo SHA;
- conflito ou mudança de HEAD antes do merge invalida a evidência vinculada à revisão anterior.

Não repetir a mesma tentativa com a mesma hipótese e o mesmo estado. Após falha idêntica, produzir diagnóstico novo, ampliar a inspeção ou mudar explicitamente a estratégia. Limites de retry e mudanças de plano seguem o AGENTS.md e o contrato de execução aplicável.

## 4. Rastreabilidade mínima da entrega

Para mudanças de software, manter uma cadeia verificável:

`Requisito → componente/responsabilidade → contrato → teste → patch → fluxo integrado → check do SHA → merge`

A entrega ou PR deve registrar, conforme a complexidade:
- branch, commit-base, SHA candidato e arquivos afetados;
- mapa de impacto e contratos alterados;
- requisitos e testes associados;
- comandos, ambientes, versões, workflows e resultados;
- falhas encontradas, causa classificada e correção;
- testes não executados, limitações e riscos residuais;
- SHA e método de merge, quando a integração ocorrer.

Usar os estados PASS, FAIL, BLOCKED, NOT_RUN, UNKNOWN e INCONCLUSIVE de forma consistente. Evidência ausente nunca equivale a aprovação.

## 5. Proporcionalidade e exceções

- Aplicar profundidade maior a mudanças que afetem contratos públicos, dados, autenticação, concorrência, ciclo de vida, múltiplos componentes, runtime, hardware ou operações persistentes.
- Uma etapa ou teste só pode ser marcado não aplicável com uma justificativa vinculada ao escopo e ao risco.
- Mudanças documentais não exigem testes de software sem comportamento executável, mas exigem verificação documental definida antes da edição.
- Exceção a um gate obrigatório deve ser explícita, justificada, aprovada pela autoridade competente e registrada. O agente não pode conceder a própria exceção.
- Segurança, autorização, branch protection e aprovação humana aplicáveis prevalecem sobre conveniência ou urgência.

## 6. Lições operacionais incorporadas

Esta norma incorpora falhas recorrentes observadas em tarefas de engenharia:
- alterar código sem mapa suficiente de consumidores e dependências;
- refatorar arquitetura sem atualizar os contratos de teste correspondentes;
- escrever testes acoplados a nomes ou detalhes internos instáveis;
- validar componentes isoladamente sem testar o fluxo integrado;
- corrigir sintomas sem instrumentar a causa da falha;
- considerar CI anterior como validação do HEAD atual;
- confundir checks verdes com validação de hardware ou produção que não foi executada.

A resposta é um processo de engenharia com gates e evidências, não mais camadas de agentes nem uma obrigação de burocracia. O objetivo é reduzir regressões e retrabalho sem aumentar o escopo ou o custo além do risco real.
