# dbt Snapshots — Histórico de Parceiros (SCD Tipo 2)

## 1. Contexto e Motivação
No ambiente corporativo do marketplace da Rentcars, atributos comerciais de parceiros (como `tier`, `commission_rate` e `status`) sofrem mutações ao longo do tempo em decorrência de renegociações contratuais, promoções sazonais ou rebaixamento por nível de serviço (SLA).

Na base de dados atual deste case técnico, os dados em `raw_partners.csv` representam uma extração pontual estática (snapshot único D0). Portanto, executar um snapshot dbt geraria apenas um único registro por parceiro sem mutações históricas reais.

## 2. Blueprint de Implementação (Produção Corporativa)

Quando fontes com mutação periódica (CDC / logs diários) estiverem conectadas, o pipeline adota a seguinte arquitetura SCD Tipo 2:

### 2.1 Modelo de Snapshot (`snp_rentcars__partners.sql`)
```sql
{% snapshot snp_rentcars__partners %}

{{
    config(
        target_schema='snapshots',
        unique_key='partner_id',
        strategy='check',
        check_cols=['tier', 'commission_rate', 'status', 'is_active']
    )
}}

SELECT
    partner_id,
    partner_name,
    country,
    tier,
    status,
    commission_rate,
    is_active,
    updated_at
FROM {{ ref('stg_rentcars__partners') }}

{% endsnapshot %}
```

### 2.2 Dimensão de Parceiros SCD Tipo 2 (`dim_partners_scd2.sql`)
```sql
WITH snapshot_data AS (
    SELECT * FROM {{ ref('snp_rentcars__partners') }}
)
SELECT
    {{ dbt_utils.generate_surrogate_key(['partner_id', 'dbt_valid_from']) }} AS partner_sk,
    partner_id,
    partner_name,
    country,
    tier,
    status,
    commission_rate,
    is_active,
    dbt_valid_from AS valid_from,
    dbt_valid_to AS valid_to,
    CASE WHEN dbt_valid_to IS NULL THEN TRUE ELSE FALSE END AS is_current
FROM snapshot_data
```

### 2.3 Junção Histórica (As-Of-Date Join na `fct_bookings`)
Para garantir que a apuração contábil e a receita de comissão reflitam a taxa vigente na data exata da reserva:
```sql
SELECT
    b.booking_id,
    b.booked_at,
    p.partner_sk,
    p.partner_id,
    p.tier AS partner_tier_at_booking,
    p.commission_rate AS commission_rate_at_booking,
    ROUND(b.total_amount * p.commission_rate, 2) AS commission_revenue
FROM {{ ref('fct_bookings') }} b
LEFT JOIN {{ ref('dim_partners_scd2') }} p
    ON b.partner_id = p.partner_id
   AND b.booked_at >= p.valid_from
   AND (b.booked_at < p.valid_to OR p.valid_to IS NULL)
```

## 3. Benefícios de Negócio
- **Auditoria Contábil Fidedigna:** Elimina distorções de recálculo retrospectivo de receita quando um parceiro sobe de tier.
- **Transparência Jurídica:** Preserva o snapshot exato da comissão contratual na data do checkout.
- **Rastreabilidade:** Permite correlacionar mudanças de SLA/tier com flutuações de conversão e cancelamento ao longo do tempo.
