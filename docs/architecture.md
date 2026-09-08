# Arquitetura do Data Warehouse Rentcars

## 1. Visão Geral da Topologia
Este projeto adota a Arquitetura Medalhão combinada com Modelagem Dimensional (Star Schema), orquestrada via **dbt** e executada localmente pelo motor analítico **DuckDB**.

```
[ challenges/data/*.csv ] (Raw Sources)
            │
            ▼
[ dbt: Staging (Views) ] ─── stg_rentcars__sessions, stg_rentcars__searches, stg_rentcars__partners, etc.
            │
            ▼
[ dbt: Intermediate ] ─────── int_bookings_with_cancellations (Deduplicação e integridade)
            │
            ▼
[ dbt: Marts / Core ] ─────── dim_partners, dim_users, fct_bookings, fct_sessions
            │
            ▼
[ dbt: Marts / Analytics ] ── mart_funnel_conversion, mart_partner_performance
            │
      ┌─────┴────────────────────────┐
      ▼                              ▼
[ sql/queries.sql ]          [ dashboard/app.py ]
(Desafio 2)                  (Desafio 3)
```

## 2. Camadas do Pipeline
- **Raw / Sources:** Arquivos CSV brutos em `challenges/data/` lidos via `external_location` (`read_csv_auto`).
- **Staging (`models/staging/`):** Materializados como `view`. Normalização de tipos (CAST), nomes de colunas sem ambiguidade, identificação de PII e sanitização preliminar.
- **Intermediate (`models/intermediate/`):** Materializados como `ephemeral` ou `view`. Deduplicação de entidades 1:0..1 (cancelamentos) e junções intermediárias.
- **Core (`models/marts/core/`):** Materializados como `table` (ou `incremental` para fatos de alto volume). Dimensões e fatos conformadas em modelo estrela.
- **Analytics (`models/marts/analytics/`):** Tabelas agregadas focadas no consumo analítico (funil, performance de parceiros).

## 3. Segurança e Governança de PII
- `contact_email`: Anonimização e hash SHA-256 via macro `hash_email`.
- `user_id`: Identificador UUID tratado de forma restrita, com documentação formal nos contratos de dados.
