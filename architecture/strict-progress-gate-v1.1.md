# Strict Progress Gate v1.1

**Status:** refinamento normativo experimental; integração parcial no protótipo Execution Control, sem enforcement de produção.
**Origem:** consolidação da PR #2, branch `spec/strict-progress-gate-2026-11-28`.

## 12. Refinamento normativo — gate estrito de andamento (v1.1)

Este refinamento torna explícita a distinção entre **marco observado**, **etapa concluída** e **tarefa concluída**. Os três estados não são intercambiáveis.

### 12.1 Regra de emissão

Uma mensagem [ANDAMENTO] só pode ser emitida quando uma etapa delimitada do plano tiver alcançado seu estado de conclusão e houver evidência verificável vinculada a seus critérios de aceitação. Um evento interessante, uma descoberta parcial, uma ferramenta executada ou um teste isolado aprovado não constituem, por si só, etapa concluída.

Se a etapa ainda não satisfizer seus critérios, o agente deve continuar executando as próximas ações seguras e autorizadas sem enviar a mensagem. Se não houver próxima ação segura, deve registrar o bloqueio e avaliar se a dependência é realmente humana; somente nesse caso pode emitir [INTERVENÇÃO HUMANA].

A conclusão de uma etapa não significa conclusão da tarefa. [CONCLUSÃO FINAL] continua condicionada ao Completion Gate global.

### 12.2 Contrato obrigatório de mensagem

Toda mensagem externa deve possuir:
- **Título:** exatamente uma classe permitida, coerente com o estado do runtime.
- **Descrição:** informação objetiva sobre o que foi realizado, sem omitir falhas ou limitações relevantes.
- **Estado da etapa:** identificador e declaração explícita de etapa concluída, quando a classe for [ANDAMENTO].
- **Evidências:** referências verificáveis para artefatos, testes, fontes ou observações que sustentam o relato.
- **Próxima ação:** o que será executado em seguida, quando ainda houver trabalho no escopo.

Para [ANDAMENTO], a ausência de qualquer um dos elementos obrigatórios — etapa concluída, critérios satisfeitos, evidências vinculadas ou próxima ação — bloqueia a emissão. O validador não deve tentar corrigir a mensagem por reescrita cosmética: deve devolver o controle ao ciclo de execução.

Para [INTERVENÇÃO HUMANA], a mensagem deve identificar a dependência humana específica e o trabalho suspenso. Para [CONCLUSÃO FINAL], deve existir um manifesto de entrega e aprovação do Completion Gate.

### 12.3 Semântica de conclusão

- **Marco observado:** fato local que pode ser registrado internamente; não autoriza mensagem por si só.
- **Etapa concluída:** todos os critérios de aceitação da etapa foram verificados; pode autorizar [ANDAMENTO] se a comunicação for útil.
- **Tarefa concluída:** todos os critérios globais, auditoria, integração e verificação foram aprovados; pode autorizar [CONCLUSÃO FINAL].
- **Bloqueio humano:** próxima ação depende exclusivamente de decisão, acesso, credencial ou ação do usuário; pode autorizar [INTERVENÇÃO HUMANA].

A proibição de conclusão em mensagens não finais é semântica, não apenas lexical. A lista de palavras proibidas serve como filtro inicial; a validação deve também verificar se o texto implica encerramento, sucesso global ou entrega terminada. Fatos locais estritos ("o teste unitário X passou") são permitidos apenas quando não sugerem conclusão da tarefa.

### 12.4 Pipeline de pesquisa e engenharia orientado a evidências

O pipeline da seção 6 deve ser aplicado com esta sequência e com justificativas registradas para etapas não aplicáveis:

1. inspecionar o estado real e recuperar decisões relevantes;
2. decompor o objetivo em questões e inventariar separadamente as fontes necessárias;
3. pesquisar cada questão nas fontes pertinentes, priorizando versões atuais e fontes primárias;
4. separar fatos, evidências, inferências, hipóteses e decisões;
5. esquematizar arquitetura, teoria, exemplos, contratos e alternativas;
6. construir o menor protótipo capaz de testar as hipóteses centrais;
7. auditar cada componente e registrar evidência, severidade e impacto;
8. realizar autocrítica deliberada e procurar alternativas melhores por componente;
9. comparar modificações candidatas e selecionar as justificadas por evidência;
10. integrar as melhorias em incrementos, preservando contratos e executando regressões;
11. revisar o conjunto produzido, os critérios e a correspondência entre entrega e objetivo;
12. somente então solicitar ao Completion Gate autorização para [CONCLUSÃO FINAL].

A pesquisa deve ser feita por partes e com atualização temporal, mas não deve virar coleta indiscriminada. A seleção das fontes é guiada pela pergunta técnica, impacto, risco e incerteza. Fontes recentes não substituem fontes primárias, e fontes antigas continuam válidas quando a especificação permanece vigente.

### 12.5 Requisito de implementação determinística

O contrato de mensagem deve ser representado em schema tipado, no mínimo com:
- `message_class`;
- `title`;
- `body`;
- `stage_id` e `stage_complete` para andamento;
- `acceptance_criteria` e seus estados;
- `evidence_refs`;
- recibos assinados vinculados ao `expected_snapshot_id`, verificados pela Evidence Authority;
- `next_action`;
- `human_dependency` para intervenção;
- `delivery_manifest_ref` para conclusão final.

O Communication Gate deve rejeitar [ANDAMENTO] sem etapa concluída, critérios satisfeitos, evidências e próxima ação. O Completion Gate deve continuar independente e validar os critérios globais. Quando configurado com ledger, o Communication Gate registra decisões e falha fechado se não puder auditá-las. A integração do retorno automático ao ciclo e a reconstrução/retomada de estado continuam pendentes; o modelo não pode alterar diretamente o estado terminal.

**Estado:** contrato estruturado, verificação de recibos assinados vinculados ao snapshot e auditoria opcional de decisões implementados no protótipo; 117 testes aprovados na CI do PR #2. Permanecem pendentes a separação de privilégios da chave HMAC, a integração do ledger e da Evidence Authority ao runtime, a retomada automática após rejeição, a integração ao emissor e a avaliação semântica/adversarial. Isto ainda não é enforcement de produção.
