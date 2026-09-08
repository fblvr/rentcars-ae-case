# Especificação Técnica SDD — Camada Marts e Modelo Dimensional (dbt)

## 1. Topologia Dimensional (Star Schema)
O modelo dimensional estrutura fatos transacionais e comportamentais em torno de dimensões canônicas de parceiros e usuários.

```
                  ┌─────────────────┐
                  │   dim_users     │
                  └────────┬────────┘
                           │ (1:N)
        ┌──────────────────┼──────────────────┐
        │                  │                  │
        ▼                  ▼                  │
┌──────────────┐   ┌──────────────┐           │
│ fct_sessions │   │ fct_bookings │◄──────────┘
└───────┬──────┘   └───────┬──────┘
        │                  │
        │ (N:1)            │ (N:1)
        ▼                  ▼
  ┌───────────┐      ┌──────────────┐
  │ (Canal/   │      │ dim_partners │
  │  Device)  │      └──────────────┘
  └───────────┘
```

---

## 2. Camada Intermediate

### `int_bookings_with_cancellations`
- **Materialização:** `ephemeral`
- **Objetivo:** Unir reservas a cancelamentos garantindo cardinalidade estrita 1:0..1 e eliminando riscos de fan-out de faturamento.
- **Lógica:**
  - Deduplicação de cancelamentos por `booking_id` ordenado por `cancelled_at DESC`.
  - `LEFT JOIN` com `stg_rentcars__bookings`.
  - Criação de campos derivados: `is_cancelled` (booleano) e propagação de atributos de cancelamento.

---

## 3. Camada Marts (Core)

### 3.1 `dim_partners`
- **Materialização:** `table`
- **Granularidade:** 1 linha por locadora parceira (`partner_id`).
- **Campos:** `partner_id`, `partner_name`, `country`, `tier`, `status`, `commission_rate`, `is_active` (`status = 'active'`), `created_at`, `updated_at`.
- **Invariantes:** `partner_id` único e não-nulo; `status` em `['active', 'inactive', 'suspended']`.

### 3.2 `dim_users`
- **Materialização:** `table`
- **Granularidade:** 1 linha por usuário autenticado (`user_id`).
- **Origem:** Consolidação (UNION de `user_id` não-nulo) entre `stg_rentcars__sessions` e `stg_rentcars__bookings`.
- **Métricas:**
  - `first_seen_at`: `MIN(started_at)`
  - `first_booking_at`: `MIN(booked_at)`
  - `total_sessions`: `COUNT(DISTINCT session_id)`
  - `total_bookings`: `COUNT(DISTINCT booking_id)`
  - `cohort_month`: `DATE_TRUNC('month', MIN(started_at))`

### 3.3 `fct_sessions`
- **Materialização:** `incremental` (`unique_key = 'session_id'`, `incremental_strategy = 'delete+insert'`)
- **Granularidade:** 1 linha por sessão (`session_id`).
- **Enriquecimento:**
  - Agregação prévia de buscas (`COUNT(search_id) AS search_count`) via CTE separada para evitar fan-out.
  - Agregação prévia de reservas (`COUNT(booking_id) AS booking_count`, `has_booking = TRUE`) via CTE separada.
- **Invariantes:** Contém sessões bots (`is_bot = TRUE`) preservando fidelidade com staging. Filtros analíticos de bot ocorrem nas consultas de apresentação.

### 3.4 `fct_bookings`
- **Materialização:** `incremental` (`unique_key = 'booking_id'`, `incremental_strategy = 'delete+insert'`)
- **Granularidade:** 1 linha por reserva (`booking_id`).
- **Fonte:** Derivada de `int_bookings_with_cancellations`.
- **Campos Centrais:** `booking_id`, `session_id`, `user_id`, `partner_id`, `booked_at`, `pickup_date`, `dropoff_date`, `pickup_location`, `car_category`, `rental_days`, `daily_rate`, `total_amount`, `currency`, `booking_status`, `payment_method`, `is_cancelled`, `cancellation_reason`, `cancelled_by`, `refund_amount`, `refund_status`, `days_before_pickup`, `is_late_cancellation`.
- **Invariantes Multi-Moeda:** `total_amount` mantido na moeda de origem (`currency`).
