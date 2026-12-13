---
name: database-design-and-query-optimization
description: "Modela dados, índices e consultas para integridade e desempenho. Ative ao projetar schemas, diagnosticar queries lentas e planejar persistência."
---

# Modelagem e otimização de bancos de dados

## When to use
Modela dados, índices e consultas para integridade e desempenho. Ative ao projetar schemas, diagnosticar queries lentas e planejar persistência.

## Inputs to establish
- Entidades, cardinalidades, invariantes e padrões de consulta.
- Volume, taxa de escrita/leitura e consistência.
- Banco, versão, explain plans e dados de amostra seguros.

## Workflow
1. Derive modelo conceitual e propriedade/ciclo de vida dos dados.
2. Escolha normalização, denormalização e tipos conforme integridade e workload.
3. Projete chaves, constraints, índices e migração reversível.
4. Analise planos de execução e meça queries com volume representativo.
5. Teste concorrência, isolamento, backup/restore, integridade e impacto dos índices.

## Deliverables
Modelo lógico/físico, migrations, consultas críticas, índices justificados e benchmark.

## Quality checks
- Constraints protegem invariantes fora da aplicação.
- Índices são justificados por workload medido.
- Migrações preservam integridade e recuperação.

## Boundaries
Não usar dados pessoais reais em fixtures sem autorização nem executar operações destrutivas em produção.

A skill provides procedural guidance only. It does not modify model weights, create an autonomous agent, grant tool permissions, approve actions, or override platform/project/user/runtime policy.
