# Especificação Técnica SDD — Camada Staging (dbt)

## 1. Visão Geral
A camada Staging atua como o contrato de saneamento e tipagem direta das fontes brutas da Rentcars (`challenges/data/*.csv`). Todos os modelos são materializados como `view` e padronizados com o prefixo `stg_rentcars__<entidade>`.

---

## 2. Modelos de Staging

### 2.1 `stg_rentcars__partners`
- **Fonte:** `{{ source('rentcars_raw', 'raw_partners') }}`
- **Granularidade:** 1 linha por parceiro (`partner_id`)
- **Deduplicação:** `ROW_NUMBER() OVER (PARTITION BY partner_id ORDER BY updated_at DESC NULLS LAST)`
- **Transformações:**
  - `partner_id`: `CAST(partner_id AS VARCHAR)`
  - `partner_name`: `TRIM(partner_name)`
  - `country`: `UPPER(TRIM(country))`
  - `tier`: `LOWER(TRIM(tier))` (nulos mantidos)
  - `status`: `LOWER(TRIM(status))` (unifica `Active`/`active`)
  - `commission_rate`: `CAST(commission_rate AS DOUBLE)`
  - `created_at`: `CAST(created_at AS TIMESTAMP)`
  - `updated_at`: `CAST(updated_at AS TIMESTAMP)`
  - `contact_email_hash`: `{{ hash_email('contact_email') }}` (anonimização SHA-256 de PII)

### 2.2 `stg_rentcars__sessions`
- **Fonte:** `{{ source('rentcars_raw', 'raw_sessions') }}`
- **Granularidade:** 1 linha por sessão (`session_id`)
- **Deduplicação:** `ROW_NUMBER() OVER (PARTITION BY session_id ORDER BY started_at DESC)`
- **Transformações:**
  - `session_id`: `CAST(session_id AS VARCHAR)`
  - `user_id`: `CAST(user_id AS VARCHAR)` (nulo = anônimo)
  - `started_at`: `CAST(started_at AS TIMESTAMP)`
  - `ended_at`: `CAST(ended_at AS TIMESTAMP)`
  - `channel`: `LOWER(TRIM(channel))`
  - `device`: `LOWER(TRIM(device))` (unifica `DESKTOP`, `Mobile`, etc.)
  - `country`: `UPPER(TRIM(country))` (unifica `br`, `Br`, `BR`)
  - `page_views`: `CAST(page_views AS INTEGER)`
  - `utm_source`: `LOWER(TRIM(utm_source))`
  - `utm_campaign`: `LOWER(TRIM(utm_campaign))`
  - `is_bot`: `COALESCE(CAST(is_bot AS BOOLEAN), FALSE)`
  - `session_duration_minutes`: `DATE_DIFF('minute', started_at, ended_at)`

### 2.3 `stg_rentcars__searches`
- **Fonte:** `{{ source('rentcars_raw', 'raw_searches') }}`
- **Granularidade:** 1 linha por busca (`search_id`)
- **Deduplicação:** `ROW_NUMBER() OVER (PARTITION BY search_id ORDER BY searched_at DESC)`
- **Transformações:**
  - `search_id`: `CAST(search_id AS VARCHAR)`
  - `session_id`: `CAST(session_id AS VARCHAR)`
  - `searched_at`: `CAST(searched_at AS TIMESTAMP)`
  - `pickup_location`: `INITCAP(TRIM(pickup_location))`
  - `dropoff_location`: `INITCAP(TRIM(dropoff_location))`
  - `pickup_date`: `CAST(pickup_date AS DATE)`
  - `dropoff_date`: `CAST(dropoff_date AS DATE)`
  - `car_category`: `LOWER(TRIM(car_category))`
  - `num_results`: `CAST(num_results AS INTEGER)`
  - `partner_id_clicked`: `CAST(partner_id_clicked AS VARCHAR)`
  - `price_shown`: `CAST(price_shown AS DOUBLE)`
  - `is_one_way`: `CASE WHEN dropoff_location IS NOT NULL AND dropoff_location != pickup_location THEN TRUE ELSE FALSE END`
  - `rental_days`: `DATE_DIFF('day', pickup_date, dropoff_date)`
  - `is_invalid_date_range`: `CASE WHEN dropoff_date < pickup_date THEN TRUE ELSE FALSE END`

### 2.4 `stg_rentcars__bookings`
- **Fonte:** `{{ source('rentcars_raw', 'raw_bookings') }}`
- **Granularidade:** 1 linha por reserva (`booking_id`)
- **Deduplicação:** `ROW_NUMBER() OVER (PARTITION BY booking_id ORDER BY booked_at DESC)`
- **Transformações:**
  - `booking_id`: `CAST(booking_id AS VARCHAR)`
  - `session_id`: `CAST(session_id AS VARCHAR)`
  - `user_id`: `CAST(user_id AS VARCHAR)`
  - `partner_id`: `CAST(partner_id AS VARCHAR)`
  - `booked_at`: `CAST(booked_at AS TIMESTAMP)`
  - `pickup_date`: `CAST(pickup_date AS DATE)`
  - `dropoff_date`: `CAST(dropoff_date AS DATE)`
  - `pickup_location`: `INITCAP(TRIM(pickup_location))`
  - `car_category`: `LOWER(TRIM(car_category))`
  - `daily_rate`: `CAST(daily_rate AS DOUBLE)`
  - `total_amount`: `CAST(total_amount AS DOUBLE)`
  - `currency`: `UPPER(TRIM(currency))`
  - `booking_status`: `LOWER(TRIM(status))` (unifica `CONFIRMED`, `Confirmed`, `confirmed`)
  - `payment_method`: `LOWER(TRIM(payment_method))`
  - `rental_days`: `DATE_DIFF('day', pickup_date, dropoff_date)`
  - `is_invalid_date_range`: `CASE WHEN dropoff_date < pickup_date THEN TRUE ELSE FALSE END`

### 2.5 `stg_rentcars__cancellations`
- **Fonte:** `{{ source('rentcars_raw', 'raw_cancellations') }}`
- **Granularidade:** 1 linha por cancelamento (`cancellation_id`)
- **Deduplicação:** `ROW_NUMBER() OVER (PARTITION BY cancellation_id ORDER BY cancelled_at DESC)`
- **Transformações:**
  - `cancellation_id`: `CAST(cancellation_id AS VARCHAR)`
  - `booking_id`: `CAST(booking_id AS VARCHAR)`
  - `cancelled_at`: `CAST(cancelled_at AS TIMESTAMP)`
  - `cancellation_reason`: `LOWER(TRIM(reason))`
  - `cancelled_by`: `LOWER(TRIM(cancelled_by))`
  - `refund_amount`: `CAST(refund_amount AS DOUBLE)`
  - `refund_status`: `LOWER(TRIM(refund_status))`
  - `days_before_pickup`: `CAST(days_before_pickup AS INTEGER)`
  - `is_late_cancellation`: `CASE WHEN days_before_pickup < 0 THEN TRUE ELSE FALSE END`
