# Plano de Testes TDD — Pipeline dbt

## 1. Visão Geral
Este documento define o catálogo de testes automatizados para validação de esquemas, integridade referencial e regras de negócio da Rentcars.

---

## 2. Matriz de Testes por Camada

### 2.1 Sources (`rentcars_raw`)
- `raw_partners.partner_id`: `unique`, `not_null`
- `raw_sessions.session_id`: `unique`, `not_null`
- `raw_searches.search_id`: `unique`, `not_null`
- `raw_bookings.booking_id`: `unique`, `not_null`
- `raw_cancellations.cancellation_id`: `unique`, `not_null`

### 2.2 Staging (`models/staging/`)
- Testes de unicidade e nulidade em todas as PKs (`session_id`, `search_id`, `partner_id`, `booking_id`, `cancellation_id`).
- Integridade referencial:
  - `stg_rentcars__searches.session_id` → `stg_rentcars__sessions.session_id`
  - `stg_rentcars__bookings.session_id` → `stg_rentcars__sessions.session_id`
  - `stg_rentcars__bookings.partner_id` → `stg_rentcars__partners.partner_id`
  - `stg_rentcars__cancellations.booking_id` → `stg_rentcars__bookings.booking_id`

### 2.3 Core Marts (`models/marts/core/`)
- `dim_partners`:
  - `partner_id`: `unique`, `not_null`
  - `status`: `accepted_values` (`['active', 'inactive', 'suspended']`)
  - `tier`: `accepted_values` (`['gold', 'silver', 'bronze']`, nullable)
  - `commission_rate`: `value_between(0.05, 0.30)` (teste customizado)
- `dim_users`:
  - `user_id`: `unique`, `not_null`
- `fct_sessions`:
  - `session_id`: `unique`, `not_null`
- `fct_bookings`:
  - `booking_id`: `unique`, `not_null`
  - `booking_status`: `accepted_values` (`['confirmed', 'pending', 'cancelled', 'no_show', 'completed']`)
  - `currency`: `accepted_values` (`['BRL', 'USD', 'ARS', 'CLP', 'COP']`)
  - `date_order(dropoff_date, pickup_date)` (teste customizado)

---

## 3. Testes Customizados e Singulares

1. **`test_date_order` (Generic):**
   - Garante que a data final seja `>=` data inicial (`dropoff_date >= pickup_date`).
2. **`test_commission_range` (Generic):**
   - Garante que a taxa de comissão contratual permaneça no intervalo [0.05, 0.30].
3. **`assert_no_booking_on_inactive_partner` (Singular):**
   - Identifica reservas confirmadas ou concluídas vinculadas a parceiros com status inativo. Configurado com `severity: warn` para auditar anomalias intencionais da base sem interromper o pipeline.
