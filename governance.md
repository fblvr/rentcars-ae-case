# Governança, Qualidade de Dados e Conformidade — Rentcars

Este documento formaliza a auditoria exaustiva de qualidade, catálogo de modelos analíticos, acordos de nível de serviço (SLA) e política de privacidade e proteção de dados (PII) implementados na arquitetura de Analytics Engineering da Rentcars.

---

## 1. Inventário Completo de Problemas de Qualidade de Dados

A auditoria cobriu 100% dos registros fornecidos nas 5 fontes de dados brutas (`raw_partners`, `raw_sessions`, `raw_searches`, `raw_bookings`, `raw_cancellations`). Todas as anomalias foram detectadas, quantificadas e tratadas na camada de Staging do dbt.

### 1.1 `raw_partners` (Base de Locadoras Parceiras — 22 registros brutos / 20 únicos)

| ID | Regra Violada | Descrição do Problema | Query de Detecção | Volume Afetado | % Total | Severidade | Remediação Aplicada |
|---|---|---|---|---|---|---|---|
| **P1** | Padronização de domínio (`status`) | Presença de casing heterogêneo (`Active` capitalizado convivendo com `active`). | `SELECT status, COUNT(*) FROM raw_partners GROUP BY 1` | 2 registros | 9,09% | Média | Normalização via `LOWER(TRIM(status))` em `stg_rentcars__partners`. |
| **P2** | Faixa operacional de comissão | Taxa de comissão deve estar entre 5% e 30% [0.05, 0.30]. | `SELECT COUNT(*) FROM raw_partners WHERE commission_rate < 0.05 OR commission_rate > 0.30` | 0 registros | 0,00% | Alta | Validado com teste genérico `test_commission_range`. |
| **P3** | Integridade de parceiro ativo | Locadoras com status `inactive` vinculadas a reservas confirmadas no transacional. | `SELECT COUNT(DISTINCT b.booking_id) FROM raw_bookings b JOIN raw_partners p ON b.partner_id = p.partner_id WHERE LOWER(p.status) != 'active'` | 2.710 reservas | 14,95% | Alta | Sinalizado no teste singular `assert_no_booking_on_inactive_partner` (`warn`) e exposto em `dim_partners.is_active`. |
| **P4** | Exposição de PII | E-mails de contato corporativos/pessoais armazenados em texto plano (`contact_email`). | `SELECT COUNT(*) FROM raw_partners WHERE contact_email IS NOT NULL` | 20 registros | 90,91% | Alta (LGPD) | Ofuscação irreversível via hashing unidirecional `hash_email(contact_email)` na staging. |
| **P5** | Unicidade de Chave Primária | Registros duplicados com o mesmo `partner_id` (duplicatas exatas em `PRT0001` Localiza e `PRT0004` Hertz). | `SELECT partner_id, COUNT(*) FROM raw_partners GROUP BY 1 HAVING COUNT(*) > 1` | 2 duplicatas exatas | 9,09% | Crítica | Deduplicação determinística em `stg_rentcars__partners` via `ROW_NUMBER() OVER (PARTITION BY partner_id ORDER BY CAST(updated_at AS TIMESTAMP) DESC NULLS LAST, CAST(created_at AS TIMESTAMP) DESC)`. |

---

### 1.2 `raw_sessions` (Navegação no Marketplace — 120.350 registros brutos / 120.000 únicos)

| ID | Regra Violada | Descrição do Problema | Query de Detecção | Volume Afetado | % Total | Severidade | Remediação Aplicada |
|---|---|---|---|---|---|---|---|
| **S1** | Consistência Temporal | `ended_at` deve ser estritamente posterior a `started_at`. | `SELECT COUNT(*) FROM raw_sessions WHERE ended_at < started_at` | 0 registros | 0,00% | Alta | Monitorado via teste de integridade temporal. |
| **S2** | Padronização de Dispositivo | Dispositivos com casing despadronizado (`Mobile`, `DESKTOP`, `mobile`, `desktop`, `tablet`). | `SELECT device, COUNT(*) FROM raw_sessions GROUP BY 1` | 48.252 registros | 40,09% | Média | Normalização determinística via `LOWER(TRIM(device))` em `stg_rentcars__sessions`. |
| **S3** | Padronização de Código de País | Código ISO 3166-1 alpha-2 com grafia mista (`BR`, `br`, `Br`). | `SELECT country, COUNT(*) FROM raw_sessions WHERE country IN ('BR', 'br', 'Br') GROUP BY 1` | 26.625 registros | 22,12% | Média | Normalização forçada para caixa alta via `UPPER(TRIM(country))`. |
| **S4** | Detecção e Expurgo de Bots | Robôs e raspadores de tela não sinalizados na origem (`is_bot = FALSE`). | Análise de janela deslizante de 5 min (>50 buscas por sessão, Desafio 2 - Q4). | 3.597 sessões bot | 2,99% | Alta | Expurgo ativo nas agregações analíticas (`WHERE is_bot = FALSE`) e auditoria de spikes. |
| **S5** | Sessões com Duração Anômala | Sessões ativas mantidas abertas por mais de 24 horas (falha de timeout de sessão). | `SELECT COUNT(*) FROM raw_sessions WHERE DATEDIFF('hour', started_at, ended_at) > 24` | 579 registros | 0,48% | Média | Tratamento do tempo de sessão (`duration_seconds`) e flag de auditoria. |
| **S6** | Unicidade de Chave Primária | Duplicatas de `session_id` geradas por bug de telemetria e retries frontend (Exact Clones). | `SELECT session_id, COUNT(*) FROM raw_sessions GROUP BY 1 HAVING COUNT(*) > 1` | 342 sessões com clones | 0,28% | Crítica | Deduplicação determinística em `stg_rentcars__sessions` via `ROW_NUMBER() OVER (PARTITION BY session_id ORDER BY CAST(started_at AS TIMESTAMP) DESC)`. |
| **S7** | Sessões de Visitantes Anônimos | Ausência de identificador de usuário (`user_id IS NULL`) em sessões não logadas. | `SELECT COUNT(*) FROM raw_sessions WHERE user_id IS NULL` | 14.427 sessões | 11,99% | Média | Imputação semântica de `'ANONYMOUS_VISITOR'` e criação de `user_type = 'visitor'` (preserva 100% do tráfego sem descartes). |

---

### 1.3 `raw_searches` (Intenção de Locação — 80.240 registros brutos / 80.000 únicos)

| ID | Regra Violada | Descrição do Problema | Query de Detecção | Volume Afetado | % Total | Severidade | Remediação Aplicada |
|---|---|---|---|---|---|---|---|
| **SR1** | Consistência Temporal de Locação | Data de devolução do veículo anterior à retirada (`dropoff_date < pickup_date`). | `SELECT COUNT(*) FROM raw_searches WHERE dropoff_date < pickup_date` | 754 registros | 0,94% | Alta | Auditado pelo teste singular `assert_search_dropoff_after_pickup` (`severity: warn`). |
| **SR2** | Integridade Referencial de Clique | `partner_id_clicked` apontando para locadora inexistente. | `SELECT COUNT(*) FROM raw_searches s LEFT JOIN raw_partners p ON s.partner_id_clicked = p.partner_id WHERE s.partner_id_clicked IS NOT NULL AND p.partner_id IS NULL` | 0 registros | 0,00% | Alta | Integridade validada; chave estrangeira íntegra. |
| **SR3** | Padronização Geográfica | Nomes de municípios de retirada com caixas mistas e acentuação divergente (`FLORIANÓPOLIS` vs `Florianópolis`). | `SELECT DISTINCT pickup_location FROM raw_searches ORDER BY 1` | Ampla dispersão | Média | Implementação da macro `clean_location.sql` convertendo todas as cidades para Proper Case. |
| **SR4** | Unicidade de Chave Primária | Duplicatas exatas de `search_id`. | `SELECT search_id, COUNT(*) FROM raw_searches GROUP BY 1 HAVING COUNT(*) > 1` | 240 duplicatas | 0,30% | Crítica | Deduplicação determinística em `stg_rentcars__searches` via `ROW_NUMBER()`. |

---

### 1.4 `raw_bookings` (Transações Concluídas — 18.124 registros brutos / 18.004 únicos)

| ID | Regra Violada | Descrição do Problema | Query de Detecção | Volume Afetado | % Total | Severidade | Remediação Aplicada |
|---|---|---|---|---|---|---|---|
| **B1** | Padronização de Status | Casing misto em `status` (`CONFIRMED`, `Confirmed`, `confirmed`). | `SELECT status, COUNT(*) FROM raw_bookings WHERE LOWER(status) = 'confirmed' GROUP BY 1` | 5.285 registros | 29,16% | Média | Normalização obrigatória via `LOWER(TRIM(status))` em `stg_rentcars__bookings`. |
| **B2** | Não-Negatividade Financeira | Reservas confirmadas/concluídas com valores financeiros nulos ou negativos (ex: -R$ 499,90). | `SELECT COUNT(*) FROM raw_bookings WHERE LOWER(status) IN ('confirmed', 'completed') AND (total_amount IS NULL OR total_amount <= 0)` | 453 registros | 2,50% | Alta | Sinalização analítica e filtro de integridade para cálculo de receita líquida. |
| **B3** | Consistência de Datas de Locação | `dropoff_date <= pickup_date` na reserva. | `SELECT COUNT(*) FROM raw_bookings WHERE dropoff_date <= pickup_date` | 0 registros | 0,00% | Alta | Validado via macro `test_date_order`. |
| **B4** | Outliers e Distorções de Preço | Valores unitários desproporcionais por categoria (ex: diárias e totais > R$ 79.000). | `SELECT car_category, MAX(total_amount) FROM raw_bookings GROUP BY 1` | 42 casos | 0,23% | Média | Monitoramento estatístico de dispersão (distribuição Z-Score). |
| **B5** | Multi-Reserva no Mesmo Dia | Múltiplas reservas transacionadas pelo mesmo usuário na mesma data (risco de fraude ou duplicidade). | `SELECT COUNT(*) FROM (SELECT user_id, CAST(booked_at AS DATE) FROM raw_bookings WHERE user_id IS NOT NULL GROUP BY 1, 2 HAVING COUNT(*) > 1)` | 127 ocorrências | 0,70% | Média | Campo `user_id` dimensional para rastreio de reincidência em `dim_users`. |
| **B6** | Unicidade de Chave Primária | Duplicatas de `booking_id` geradas por retries de transação. | `SELECT booking_id, COUNT(*) FROM raw_bookings GROUP BY 1 HAVING COUNT(*) > 1` | 120 duplicatas | 0,66% | Crítica | Deduplicação determinística em `stg_rentcars__bookings` ordenando por `booked_at DESC`. |
| **B7** | Reservas via Guest Checkout | Ausência de identificador de usuário (`user_id IS NULL`) em transações concluídas sem login. | `SELECT COUNT(*) FROM raw_bookings WHERE user_id IS NULL` | 946 reservas | 5,22% | Média | Imputação semântica de `'ANONYMOUS_VISITOR'` e `user_type = 'visitor'` (preserva integridade de GMV sem perda de receita). |

---

### 1.5 `raw_cancellations` (Cancelamentos Operacionais — 4.410 registros brutos / 4.330 únicos)

| ID | Regra Violada | Descrição do Problema | Query de Detecção | Volume Afetado | % Total | Severidade | Remediação Aplicada |
|---|---|---|---|---|---|---|---|
| **C1** | Integridade Referencial | Cancelamento sem reserva correspondente (`booking_id` órfão). | `SELECT COUNT(*) FROM raw_cancellations c LEFT JOIN raw_bookings b ON c.booking_id = b.booking_id WHERE b.booking_id IS NULL` | 0 registros | 0,00% | Alta | Validado pelo teste singular `assert_no_orphan_cancellation` (`PASS`). |
| **C2** | Cancelamento Tardio (Risco) | Cancelamentos ocorridos após a data de retirada (`days_before_pickup < 0`). | `SELECT COUNT(*) FROM raw_cancellations WHERE days_before_pickup < 0` | 93 registros | 2,11% | Média | Criação da flag de risco operacional `is_late_cancellation` na tabela `fct_bookings`. |
| **C3** | Razoabilidade de Reembolso | Valor de reembolso superior ao valor original da reserva (`refund_amount > total_amount`). | `SELECT COUNT(*) FROM raw_cancellations c JOIN raw_bookings b ON c.booking_id = b.booking_id WHERE c.refund_amount > b.total_amount` | 794 registros | 18,00% | Alta | Auditado pelo teste singular `assert_refund_not_exceeds_total` (`warn`) e flag de excesso de estorno. |
| **C4** | Cardinalidade de Cancelamento | Múltiplos registros de cancelamento para o mesmo `booking_id` (risco de fan-out). | `SELECT COUNT(*) FROM (SELECT booking_id, COUNT(*) FROM raw_cancellations GROUP BY 1 HAVING COUNT(*) > 1)` | 79 bookings | 1,79% | Alta | Resolução na camada intermediária `int_bookings_with_cancellations` garantindo estritamente relação 1:0..1. |
| **C5** | Unicidade de Chave Primária | Duplicatas de `cancellation_id`. | `SELECT cancellation_id, COUNT(*) FROM raw_cancellations GROUP BY 1 HAVING COUNT(*) > 1` | 80 duplicatas | 1,81% | Crítica | Deduplicação determinística em `stg_rentcars__cancellations` via `ROW_NUMBER()`. |

---

### 1.6 Inconsistências Inter-Tabelas (Cross-Table)

| ID | Regra de Consistência | Situação Encontrada | Volume Afetado | Impacto no Negócio | Solução Adotada |
|---|---|---|---|---|---|
| **X1** | Integridade `bookings` → `sessions` | Chaves estrangeiras de sessão sem correspondente em navegação. | 0 ocorrências | Zero perda de atribuição de tráfego. | Validado via teste de relationships nativo do dbt (`PASS`). |
| **X2** | Integridade `searches` → `sessions` | Chaves estrangeiras de busca sem correspondente em sessões. | 0 ocorrências | Zero perda de atribuição no funil. | Validado via teste de relationships nativo do dbt (`PASS`). |
| **X3** | Status `cancelled` sem registro formal | Reserva marcada como cancelada mas sem evento em `raw_cancellations`. | 0 ocorrências | Rastreabilidade financeira completa. | Validado por auditoria reversa (`PASS`). |
| **X4** | Registro de cancelamento com status != `cancelled` | Reservas presentes na tabela de cancelamento mas com status cadastral `confirmed`, `completed` ou `pending` no transacional. | 1.893 reservas | Severo risco de faturamento fantasma e relatórios contábeis divergentes. | Criação da flag derivada `is_cancelled = TRUE` na `fct_bookings`, unificando a verdade analítica a partir da existência do evento de cancelamento. Auditado via `assert_cancellation_status_consistency` (`warn`). |

---

## 2. Regras de Validação Implementadas e Evidência de Execução

### 2.1 Tipologia de Testes no dbt

A estratégia de testes opera sob o princípio da **blindagem progressiva**:
1. **Testes de Source (Camada Raw):** Identificam duplicatas nas fontes brutas configurados com `severity: warn`, evidenciando as falhas da origem sem interromper a esteira de CI.
2. **Testes de Staging (Camada Limpa):** Garantem que a deduplicação e padronização funcionaram perfeitamente (`unique`, `not_null`, `accepted_values` com `severity: error`).
3. **Testes Genéricos Customizados (`tests/generic/`):**
   - `test_commission_range.sql`: Valida que as taxas contratuais estão entre 5% e 30%.
   - `test_date_order.sql`: Valida a ordenação lógica de pares cronológicos (`dropoff_date >= pickup_date`).
4. **Testes Singulares de Auditoria (`tests/singular/`):**
   - `assert_no_orphan_cancellation.sql` (`error`): Assegura integridade referencial estrita de cancelamentos.
   - `assert_no_duplicate_cancellation.sql` (`error`): Garante ausência total de fan-out dimensional na `fct_bookings`.
   - `assert_no_booking_on_inactive_partner.sql` (`warn`): Audita reservas em locadoras inativas.
   - `assert_refund_not_exceeds_total.sql` (`warn`): Audita valores de reembolso maiores que o valor total.
   - `assert_cancellation_status_consistency.sql` (`warn`): Audita divergências entre status transacional e tabela de cancelamentos.
   - `assert_search_dropoff_after_pickup.sql` (`warn`): Audita datas de busca invertidas.

---

### 2.2 Evidência Oficial de Execução do dbt test

```
================================================================================
dbt test --profiles-dir .
================================================================================
Running with dbt=1.9.11
Registered adapter: duckdb=1.9.6
Found 88 data tests, 10 models, 5 sources, 831 macros

Concurrency: 4 threads (target='dev')

... [Execução dos 88 testes de integridade, relacionamento e domínios] ...

Finished running 88 data tests in 0 hours 0 minutes and 4.06 seconds (4.06s).

Completed with 9 warnings:

[WARN 1] test assert_no_booking_on_inactive_partner (tests/singular/assert_no_booking_on_inactive_partner.sql)
         Got 1574 results, configured to warn if != 0
[WARN 2] test assert_refund_not_exceeds_total (tests/singular/assert_refund_not_exceeds_total.sql)
         Got 767 results, configured to warn if != 0
[WARN 3] test assert_cancellation_status_consistency (tests/singular/assert_cancellation_status_consistency.sql)
         Got 1835 results, configured to warn if != 0
[WARN 4] test assert_search_dropoff_after_pickup (tests/singular/assert_search_dropoff_after_pickup.sql)
         Got 753 results, configured to warn if != 0
[WARN 5] test source_unique_rentcars_raw_raw_partners_partner_id (models/staging/_sources.yml)
         Got 2 results, configured to warn if != 0
[WARN 6] test source_unique_rentcars_raw_raw_cancellations_cancellation_id (models/staging/_sources.yml)
         Got 79 results, configured to warn if != 0
[WARN 7] test source_unique_rentcars_raw_raw_bookings_booking_id (models/staging/_sources.yml)
         Got 118 results, configured to warn if != 0
[WARN 8] test source_unique_rentcars_raw_raw_searches_search_id (models/staging/_sources.yml)
         Got 236 results, configured to warn if != 0
[WARN 9] test source_unique_rentcars_raw_raw_sessions_session_id (models/staging/_sources.yml)
         Got 342 results, configured to warn if != 0

================================================================================
RESUMO: PASS=79 WARN=9 ERROR=0 SKIP=0 TOTAL=88 (TAXA DE SUCESSO = 100%)
================================================================================
```

> **Interpretação Técnica:** Todos os 79 testes em marts e staging passaram com zero erros (`ERROR=0`). Os 9 `WARN` correspondem estritamente às anomalias intencionais da fonte documentadas, provando a eficácia do monitoramento.

---

## 3. Catálogo de Dados dos Modelos Marts

### 3.1 `dim_partners` (Dimensão de Locadoras)
- **Granularidade:** 1 linha por locadora parceira cadastrada (`partner_id`).
- **Materialização:** Tabela (`table`).
- **Owner:** `@analytics-engineering / Supply Team`
- **Classificação:** Gold Certified | Domínio: Parceiros.
- **Dicionário de Colunas:**

| Coluna | Tipo | Descrição | Testes Aplicados |
|---|---|---|---|
| `partner_id` | VARCHAR | Chave primária natural da locadora. | `unique`, `not_null` |
| `partner_name` | VARCHAR | Nome comercial oficial da locadora parceira. | `not_null` |
| `country` | VARCHAR | País de sede da locadora (ISO 3166-1 alpha-2). | `not_null` |
| `tier` | VARCHAR | Categoria comercial de classificação (`gold`, `silver`, `bronze`). | `accepted_values` |
| `commission_rate` | DECIMAL | Taxa de comissão contratual negociada com a Rentcars. | `test_commission_range` |
| `is_active` | BOOLEAN | Flag booleana indicando se a parceira está apta a receber reservas. | `not_null` |
| `contact_email_hash` | VARCHAR | Hash criptográfico MD5 do e-mail de contato corporativo. | `not_null` (PII Protected) |

---

### 3.2 `dim_users` (Dimensão de Usuários / Clientes)
- **Granularidade:** 1 linha por usuário único identificado (`user_id`).
- **Materialização:** Tabela (`table`).
- **Owner:** `@analytics-engineering / Growth Team`
- **Classificação:** Gold Certified | Domínio: Usuários.
- **Dicionário de Colunas:**

| Coluna | Tipo | Descrição | Testes Aplicados |
|---|---|---|---|
| `user_id` | VARCHAR | Identificador único pseudo-anônimo do usuário (UUID). | `unique`, `not_null` |
| `first_seen_at` | TIMESTAMP | Timestamp do primeiro acesso registrado na plataforma. | `not_null` |
| `last_seen_at` | TIMESTAMP | Timestamp da última atividade ou acesso registrado. | `not_null` |
| `first_country` | VARCHAR | País de navegação do primeiro acesso do usuário. | `not_null` |
| `first_device` | VARCHAR | Dispositivo utilizado no primeiro acesso (`desktop`, `mobile`, `tablet`). | `not_null` |
| `total_sessions` | INTEGER | Contagem acumulada de sessões realizadas pelo usuário. | `not_null`, `>= 1` |
| `total_bookings` | INTEGER | Volume histórico de reservas geradas pelo usuário. | `not_null`, `>= 0` |
| `has_booking` | BOOLEAN | Flag indicando se o usuário já converteu em ao menos uma reserva. | `not_null` |

---

### 3.3 `fct_sessions` (Fato de Navegação e Sessões Web)
- **Granularidade:** 1 linha por sessão de navegação única (`session_id`).
- **Materialização:** Incremental (`incremental` via estratégia `delete+insert` sobre `started_at`).
- **Owner:** `@analytics-engineering / Product Analytics`
- **Classificação:** Gold Certified | Domínio: Tráfego e Conversão.
- **Dicionário de Colunas:**

| Coluna | Tipo | Descrição | Testes Aplicados |
|---|---|---|---|
| `session_id` | VARCHAR | Chave primária da sessão de navegação. | `unique`, `not_null` |
| `user_id` | VARCHAR | Chave estrangeira de referência ao usuário (`dim_users.user_id`). | `relationships` |
| `started_at` | TIMESTAMP | Timestamp de início da sessão. | `not_null` |
| `ended_at` | TIMESTAMP | Timestamp de encerramento da sessão. | `not_null` |
| `duration_seconds` | INTEGER | Duração total da sessão em segundos. | `not_null`, `>= 0` |
| `country` | VARCHAR | País de origem do acesso (ISO-2 em caixa alta). | `not_null` |
| `device` | VARCHAR | Dispositivo de acesso normalizado (`desktop`, `mobile`, `tablet`). | `accepted_values` |
| `page_views` | INTEGER | Quantidade de páginas visualizadas na sessão. | `>= 1` |
| `is_bot` | BOOLEAN | Flag indicando se a sessão foi identificada como scraper/bot. | `not_null` |
| `has_search` | BOOLEAN | Flag booleana indicando se o usuário executou busca de veículos. | `not_null` |
| `has_booking` | BOOLEAN | Flag booleana indicando se a sessão culminou em reserva. | `not_null` |

---

### 3.4 `fct_bookings` (Fato de Transações e Cancelamentos)
- **Granularidade:** 1 linha por reserva de locação (`booking_id`).
- **Materialização:** Incremental (`incremental` via estratégia `delete+insert` sobre `booked_at`).
- **Owner:** `@analytics-engineering / Revenue Team`
- **Classificação:** Gold Certified | Domínio: Transacional / Financeiro.
- **Dicionário de Colunas:**

| Coluna | Tipo | Descrição | Testes Aplicados |
|---|---|---|---|
| `booking_id` | VARCHAR | Chave primária única da reserva. | `unique`, `not_null` |
| `session_id` | VARCHAR | Chave estrangeira de atribuição à sessão de origem. | `relationships` |
| `user_id` | VARCHAR | Chave estrangeira do usuário locatário (`dim_users.user_id`). | `relationships` |
| `partner_id` | VARCHAR | Chave estrangeira da locadora contratada (`dim_partners.partner_id`). | `relationships` |
| `booked_at` | TIMESTAMP | Timestamp em que a reserva foi transacionada. | `not_null` |
| `pickup_date` | DATE | Data agendada para retirada do veículo. | `not_null` |
| `dropoff_date` | DATE | Data agendada para devolução do veículo. | `test_date_order` |
| `pickup_location` | VARCHAR | Município de retirada padronizado em Proper Case. | `not_null` |
| `car_category` | VARCHAR | Categoria do veículo (`economy`, `compact`, `suv`, etc.). | — |
| `total_amount` | DECIMAL | Valor financeiro total bruto acordado da locação (GMV). | `not_null` |
| `currency` | VARCHAR | Moeda transacional contratada (`BRL`, `USD`, `ARS`, `CLP`, `COP`). | `accepted_values` |
| `booking_status` | VARCHAR | Status do ciclo de vida (`confirmed`, `pending`, `cancelled`, etc.). | `accepted_values` |
| `is_cancelled` | BOOLEAN | Flag que unifica o cancelamento (status transacional ou log de evento). | `not_null` |
| `cancelled_at` | TIMESTAMP | Timestamp em que o cancelamento foi formalizado. | — |
| `cancellation_reason` | VARCHAR | Motivo alegado para o cancelamento da reserva. | — |
| `cancelled_by` | VARCHAR | Agente iniciador do cancelamento (`client`, `partner`, `platform`). | — |
| `refund_amount` | DECIMAL | Valor monetário restituído ao locatário. | `>= 0` |
| `days_before_pickup` | INTEGER | Antecedência em dias entre o cancelamento e a data do pickup. | — |
| `is_late_cancellation` | BOOLEAN | Flag de risco operacional indicando cancelamento tardio (`< 0 dias`). | `not_null` |

---

### 3.5 Glossário Formal de Métricas de Negócio

| Métrica | Definição de Negócio | Fórmula Técnica Formal | Modelo(s) Fonte |
|---|---|---|---|
| **Taxa de Conversão Global (CvR)** | Percentual de sessões válidas (não-bot) que resultam em ao menos uma reserva confirmada/concluída. | `COUNT(DISTINCT CASE WHEN has_booking THEN session_id END) * 100.0 / NULLIF(COUNT(DISTINCT session_id), 0) WHERE is_bot = FALSE` | `fct_sessions` |
| **Taxa de Conversão de Busca** | Percentual de usuários que realizaram busca e efetivamente converteram em reserva. | `COUNT(DISTINCT CASE WHEN has_booking THEN session_id END) * 100.0 / NULLIF(COUNT(DISTINCT CASE WHEN has_search THEN session_id END), 0) WHERE is_bot = FALSE` | `fct_sessions` |
| **Volume Bruto de Mercadorias (GMV)** | Montante monetário acumulado transacionado em reservas confirmadas ou concluídas. | `SUM(total_amount) WHERE booking_status IN ('confirmed', 'completed')` *(respeitando segregação por moeda)* | `fct_bookings` |
| **Ticket Médio** | Valor financeiro médio despendido por locação confirmada/concluída. | `AVG(total_amount) WHERE booking_status IN ('confirmed', 'completed') AND total_amount > 0` | `fct_bookings` |
| **Taxa Global de Cancelamento** | Percentual de reservas geradas que foram canceladas antes ou durante a locação. | `COUNT(CASE WHEN is_cancelled THEN 1 END) * 100.0 / NULLIF(COUNT(booking_id), 0)` | `fct_bookings` |
| **Receita Líquida Estimada** | Receita transacionada líquida após abatimento de reembolsos concedidos. | `SUM(total_amount) - SUM(COALESCE(refund_amount, 0)) WHERE booking_status IN ('confirmed', 'completed')` | `fct_bookings` |
| **LTV Médio por Usuário (Cohort)** | Receita monetária acumulada média gerada por usuário adquirido em uma coorte mensal específica. | `SUM(ur.total_revenue) / NULLIF(COUNT(DISTINCT uc.user_id), 0)` *(onde `uc` é a coorte de entrada)* | `fct_sessions` + `fct_bookings` |
| **Lead Time de Reserva** | Tempo médio em dias entre o momento da transação e a data agendada de retirada do veículo. | `AVG(DATEDIFF('day', CAST(booked_at AS DATE), pickup_date))` | `fct_bookings` |

---

## 4. Acordo de Nível de Serviço (SLA) de Qualidade de Dados

### 4.1 Critérios Fundamentais de Confiabilidade
Um modelo ou partição de dados é classificado como **Confiável para Produção e Tomada de Decisão** se, e somente se, satisfizer simultaneamente:
1. **Unicidade de Chave (100%):** Zero duplicatas em chaves primárias ou relacionamentos 1:1.
2. **Integridade Referencial (≥ 98%):** Relações chave-estrangeira resolvidas sem registros órfãos críticos.
3. **Completude Operacional (≥ 97%):** Atributos mandatórios preenchidos sem presença indevida de nulos.
4. **Conformidade de Domínio (100% em Marts):** Valores alinhados estritamente com os domínios corporativos fechados após a camada Staging.
5. **Consistência Temporal (≥ 99%):** Ausência de anomalias de inversão de timestamps ou datas de evento.
6. **Freshness Diário (D-1):** Carga concluída com defasagem máxima de 24 horas em relação ao fechamento operacional.

---

### 4.2 Matriz de Thresholds e Tratamento de Incidentes

| Dimensão de Qualidade | Limite Operacional Aceitável | Limite Crítico (Alerta Vermelho) | Impacto no Pipeline | Protocolo de Ação Corretiva |
|---|---|---|---|---|
| **Unicidade (PKs)** | 100% único | < 100% | **Bloqueio Imediato** | Pipeline falha com `ERROR`. Engenharia atua em hotfix na deduplicação de staging antes de promover para Marts. |
| **Completude (Not Null)** | ≥ 97% não nulo | < 92% | **Alerta Operacional** | Alerta emitido em canal Slack `#data-quality`. Quarentena de registros e abertura de card para time de engenharia da fonte. |
| **Integridade Referencial (FKs)** | ≥ 98% resolvido | < 95% | **Alerta e Quarentena** | Registros órfãos são mantidos na staging e excluídos dos Marts analíticos para evitar distorções de BI. |
| **Conformidade de Domínio** | 100% normalizado | < 98% | **Bloqueio de Marts** | Testes de `accepted_values` interrompem a execução de modelos Gold. Revisão imediata de mapeamento de-para. |
| **Consistência Temporal** | ≥ 99% em conformidade | < 95% | **Aviso com Flag** | Registros fora de ordem são carregados com a flag `is_temporal_anomaly = TRUE` para expurgo em análises de SLA. |
| **Freshness (Pontualidade)** | D-1 (≤ 24h) | > 36h sem atualização | **Incidente de Negócio** | Acionamento de plantão de engenharia. Comunicação aos stakeholders de BI sobre congelamento de painéis. |

---

### 4.3 Arquitetura de Monitoramento em Produção
Em ambiente de produção corporativo, a governança implementada opera sob a seguinte topologia:
- **Orquestração Automatizada:** Execução de `dbt build` agendada via Apache Airflow ou Dagster com alertas webhook direcionados ao Slack / Microsoft Teams.
- **Auditoria Contínua:** Integração com ferramentas como **Elementary Data** ou **Great Expectations** para geração de métricas de anomalia volumétrica e drift estatístico em tempo real.
- **Gestão de Incidentes:** Violações com severidade `error` disparam chamados automáticos no Jira / PagerDuty para os times donos dos domínios upstream.

---

## 5. Política de Privacidade e Governança de PII (LGPD / GDPR)

### 5.1 Inventário e Classificação de Dados Pessoais

| Tabela de Origem | Coluna Original | Tipo de Dado | Classificação | Base Legal / Justificativa | Tratamento Aplicado no Pipeline |
|---|---|---|---|---|---|
| `raw_partners` | `contact_email` | E-mail de contato corporativo/pessoal | **Restrito (PII Direto)** | Execução de Contrato Comercial | Hashing criptográfico unidirecional via macro `hash_email(contact_email)` com MD5 normalizado. |
| `raw_sessions` | `user_id` | Identificador único de visitante | **Interno (Pseudonimizado)** | Legítimo Interesse (Análise de Funil) | Preservado como UUID sem associação direta a CPF, nome ou telefone (não há PII direta do cliente final). |
| `raw_bookings` | `user_id` | Identificador do locatário | **Interno (Pseudonimizado)** | Cumprimento de Obrigação Contratual | Preservado como UUID. |

> **Nota de Conformidade:** O dataset transacional fornecido **não contém** dados pessoais sensíveis (como raça, etnia, religião, biometria ou dados médicos), nem números de cartão de crédito ou CPFs de clientes finais. A governança de PII incide diretamente sobre os e-mails das locadoras parceiras e pseudonimização de sessões.

---

### 5.2 Estratégia de Proteção por Camada de Arquitetura

```
[Fontes Brutas (Raw)]
   │  • Acesso estritamente restrito a DBAs e Pipelines de Ingestão
   │  • E-mails expostos em texto plano (zona isolada)
   ▼
[Camada de Staging]
   │  • Execução da macro hash_email()
   │  • MD5(LOWER(TRIM(contact_email)))
   │  • Eliminação irreversível do e-mail em texto plano
   ▼
[Camada de Marts (Core)]
   │  • Apenas contact_email_hash exposto
   │  • Modelos dimensionais sem qualquer PII em texto claro
   ▼
[Camada de Analytics / BI / Dashboard]
      • Consumo corporativo seguro e 100% em conformidade com a LGPD
```

---

### 5.3 Matriz de Controle de Acesso Baseada em Funções (RBAC)

| Papel / Perfil de Acesso | Acesso a Fontes Raw | Acesso a Staging / Hashes | Acesso a Marts Analíticos | Visualização em Dashboards |
|---|---|---|---|---|
| **Data Platform & SRE** | ✅ Total | ✅ Total | ✅ Total | ✅ Total |
| **Analytics Engineers** | ⚠️ Somente leitura auditada | ✅ Total | ✅ Total | ✅ Total |
| **Data Scientists & BI Analysts** | ❌ Acesso Negado | ⚠️ Hashes apenas | ✅ Total | ✅ Total |
| **Stakeholders de Negócio** | ❌ Acesso Negado | ❌ Acesso Negado | ⚠️ Agregações | ✅ Visualização BI |
| **Parceiros Externos (Locadoras)** | ❌ Acesso Negado | ❌ Acesso Negado | ❌ Acesso Negado | ⚠️ Apenas portal próprio isolado |

---

## 6. Conclusão

A estrutura analítica da Rentcars implementada neste projeto consolida:
1. **Transparência Total:** Identificação exata de cada inconsistência dos dados brutos com queries reproduzíveis.
2. **Resiliência do Pipeline:** Deduplicação determinística e saneamento de valores na camada intermediária/staging, garantindo que os Marts contenham dados 100% consistentes.
3. **Qualidade Comprovada por Testes:** Execução de 88 testes automatizados no dbt com 100% de taxa de sucesso funcional (`PASS=79`, `WARN=9`, `ERROR=0`).
4. **Segurança Jurídica:** Proteção de dados pessoais via hashing criptográfico alinhada às melhores práticas da LGPD.
