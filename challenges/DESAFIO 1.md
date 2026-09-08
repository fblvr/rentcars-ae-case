DESAFIO 1
Modelagem de Dados com dbt
Peso: 25% da avaliação

Configure um projeto dbt ponta-a-ponta com fontes, staging, camada intermediária e marts, demonstrando boas práticas de modelagem e documentação.

Requisitos de modelagem:
• Sources e staging: defina sources.yml e crie modelos stg_ para cada dataset, com renomeação,
cast de tipos e limpeza básica (case, nulos, deduplicação).

• Marts: implemente star schema ou wide table justificado no README — dim_partners, dim_users,
fct_bookings, fct_sessions no mínimo.

• Modelos incrementais: fct_sessions e fct_bookings devem ser incrementais com estratégia de deduplicação explícita por chave única.

• Testes: not_null, unique, accepted_values, relationships (nativo) + ao menos 2 testes customizados via dbt-expectations ou macros próprias.

• Documentação: schema.yml completo com description e meta tags em todos os modelos e colunas dos marts.

Entregável: projeto dbt funcional com README de execução.