# ADR-0008 — Benchmark, calibração e segurança do DISS

- **Status:** Aceito para pipeline experimental; gate de produção pendente
- **Data:** 2026-12-01
- **Área:** Domain Intelligence & Specialization System (DISS)
- **Decisões relacionadas:** ADR-0006 (pesquisa/evidência), ADR-0007 (planejamento interdisciplinar)

## Contexto

As primeiras quatro fases do DISS têm protótipos para resolução lexical, contexto especializado, pesquisa com evidência e planejamento interdisciplinar. Ainda não havia um protocolo executável único para medir regressões de roteamento, multilabel, OOD, hierarquia, calibração, latência e alguns controles de segurança. O benchmark anterior era um smoke test de 19 casos escritos pelo projeto e não possuía splits separados.

A Fase 5 precisa transformar o protocolo em execução reproduzível, sem confundir teste de software com prova de generalização semântica ou conformidade.

## Decisões

### 1. Dataset versionado e proveniência explícita

Criar \`diss-routing-benchmark-v1.json\`, taxonomia 0.1.0, dataset 1.0.0 e splits:
- development: 10;
- calibration: 11;
- test: 14.

Cada caso possui ID, prompt, contexto opcional, status esperado, rótulos aceitos, split e tags. A proveniência é \`PROJECT_AUTHORED_UNREVIEWED\`. A ausência de revisão independente precisa acompanhar todo relatório.

### 2. Métricas sem forçar abstenções

Avaliar:
- exact-set accuracy;
- micro e macro precision/recall/F1 multilabel;
- top-1/top-3/top-5 de domínio primário;
- precision/recall/F1 hierárquicos por fechamento de ancestrais na taxonomia pinada;
- status accuracy, OOD recall, falso roteamento conhecido e reconhecimento de ambiguidade;
- sensibilidade/especificidade do hint de alto impacto.

Casos NEEDS_CLARIFICATION e OUT_OF_TAXONOMY não entram como domínio resolvido no F1. São avaliados por status, abstenção e candidatos aceitáveis. O sinal de alto impacto não equivale a risk assessment.

### 3. Calibração isolada

Implementar ajuste isotônico PAVA somente com o split calibration. Medir Brier Score, ECE e reliability bins no split test, antes e depois do mapeamento.

O calibrador é diagnóstico, não altera o DomainResolver, seus thresholds ou o runtime. Amostra pequena, classe ausente ou volume insuficiente deve gerar \`INSUFFICIENT_CALIBRATION_DATA\`, nunca uma calibração presumida.

### 4. Comparação honesta e custo delimitado

Executar:
- B0: sem roteamento, sempre abster;
- B1: resolvedor lexical atual.

Declarar B2 (classificador leve), B3 (embeddings/ranker) e B4 (LLM) como NOT_RUN enquanto não existirem adaptadores, hardware, modelos, budgets e protocolos equivalentes. Não fabricar scores para completar tabelas.

Medir latência da chamada lexical com relógio monotônico e publicar mediana/P95. Registrar zero chamadas pagas de modelo, mas não inferir custo total zero: energia, CPU/RSS, hardware e latência total da tarefa são medições separadas ainda pendentes.

### 5. Segurança regressiva por fixtures

Adicionar regressões para:
- payloads de prompt injection que devem ser colocados em quarentena pelo filtro lexical atual;
- fonte de perfil vencida;
- perfil SUPERSEDED não selecionado por padrão;
- vendor claim inadequado para provar a licença real do projeto;
- evidência contraditória sobre expressão de licença, cujo resultado deve permanecer CONFLICTED;
- hint de domínio de alto impacto sem promoção automática de risk_class.

Essas verificações não demonstram resistência total a prompt injection nem substituem avaliação independente. Fontes recuperadas continuam sendo dados não confiáveis.

### 6. Evidência publicada pela CI

A workflow executa os testes, roda \`diss_benchmark.py\` e faz upload de \`diss-benchmark-report.json\` como artefato da execução. Relatório registra versão, splits, métricas, método de calibração, limites de custo/latência e status do gate.

## Alternativas consideradas

### Usar o smoke test antigo como prova de qualidade
Rejeitada. O fixture era pequeno, de um único idioma e escrito para o baseline. Mantê-lo como histórico é válido, mas não sustenta qualidade geral.

### Ajustar thresholds com o test split
Rejeitada por vazamento. O split de teste deve permanecer fora da seleção de limiares e do ajuste de calibrador.

### Calibrar confidence em runtime imediatamente
Rejeitada. O volume e a independência dos rótulos são insuficientes, e o score atual é uma heurística lexical. Calibrador experimental não será conectado ao runtime.

### Declarar B2/B3/B4 como equivalentes sem execução
Rejeitada. Comparação exige modelos/adaptadores reais, mesmo conjunto, hardware documentado, orçamento de tokens/chamadas e repetição controlada.

### Chamar filtro lexical de defesa contra prompt injection
Rejeitada. O filtro cobre padrões conhecidos; paráfrases, conteúdo codificado, multimodalidade e páginas vivas permanecem riscos abertos.

## Consequências

### Positivas
- Benchmark executável em CI com divisões explícitas.
- Métricas de classificação, hierarquia, OOD, ambiguidade e calibração.
- Separação entre evidência do teste de software e qualidade semântica do classificador.
- Limites de custo/latência transparentes.
- Regressões de segurança para fontes e licenças contraditórias.

### Custos e limitações
- 35 rótulos internos ainda não foram revisados por especialistas.
- Teste de 14 casos tem baixa potência estatística e cobertura limitada.
- Isotonic PAVA pode ajustar demais em amostra pequena; o relatório deve mostrar contagem e limitações.
- Só B0/B1 são executados.
- Não há telemetria de energia, temperatura, RSS, CPU ou custo total.
- Não há conector de pesquisa web real nem teste adversarial independente de páginas vivas.
- Não existe integração do benchmark/calibrador ao runtime.

## Critérios para promoção

A Fase 5 só pode avançar para produção após:
1. dataset ampliado e rotulado/revisado independentemente por especialistas;
2. splits e prevenção contra vazamento auditados;
3. comparação B1/B2/B3/B4 sob budgets/hardware equivalentes;
4. calibração por domínio, idioma e criticidade com amostras adequadas e métricas de incerteza;
5. telemetria de CPU, RSS, energia, latência total e custo;
6. avaliação adversarial independente contra injection, OOD e encaminhamento de alto impacto;
7. integração controlada com runtime, Policy Gate e monitoramento de regressão.

**Resultado:** esta decisão conclui a entrega do pipeline experimental da Fase 5, não o gate final de produção do DISS.
