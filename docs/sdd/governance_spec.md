# Especificação Técnica SDD — Governança e Qualidade de Dados (Desafio 4)

## 1. Visão Geral
Este documento estabelece o framework de governança, auditoria de qualidade e conformidade de dados da plataforma de marketplace Rentcars. Ele formaliza as regras de negócio esperadas, catálogo de anomalias intencionais e não-intencionais nos dados brutos, estratégias de remediação na camada staging, critérios de confiabilidade (SLA) e governança de dados pessoais (PII).

---

## 2. Dimensões de Qualidade e Mapeamento de Regras

### 2.1 Dimensões Avaliadas
- **Completude (Completeness):** Ausência indevida de valores nulos em colunas obrigatórias.
- **Unicidade (Uniqueness):** Integridade de chaves primárias e prevenção de registros duplicados.
- **Integridade Referencial (Validity/Relationships):** Existência de chaves estrangeiras correspondentes entre fontes.
- **Consistência de Domínio (Conformance):** Alinhamento de valores com vocabulários controlados e padronização tipográfica (case/trimming).
- **Consistência Temporal (Temporal Consistency):** Ordem cronológica lógica de eventos (`started_at <= ended_at`, `pickup_date <= dropoff_date`).
- **Precisão e Razoabilidade (Accuracy/Range):** Valores numéricos e financeiros contidos em limites operacionais admissíveis.

---

## 3. Catálogo de Anomalias por Fonte de Dados

### 3.1 `raw_partners`
- **P1 [Consistência]:** Variação de casing no campo `status` (`Active` vs `active`).
  - *Remediação:* `LOWER(TRIM(status))` na staging.
- **P2 [Precisão]:** Taxa de comissão fora do intervalo comercial acordado [0.05, 0.30].
  - *Remediação:* Teste de intervalo `test_value_between` e auditoria de contratos.
- **P3 [Integridade Negocial]:** Locadoras inativas ou suspensas associadas a novas reservas.
  - *Remediação:* Teste singular `assert_no_booking_on_inactive_partner` (`severity: warn`).
- **P4 [Privacidade]:** `contact_email` exposto em texto plano.
  - *Remediação:* Hashing criptográfico unidirecional via `MD5(LOWER(TRIM(contact_email)))`.
- **P5 [Completude]:** Nulos no campo `country`.
  - *Remediação:* Tratamento de nulos com valor padrão ou flag de auditoria.

### 3.2 `raw_sessions`
- **S1 [Consistência Temporal]:** Sessões com `ended_at < started_at`.
  - *Remediação:* Normalização de timestamp e cálculo protegido de `duration_seconds`.
- **S2 [Consistência]:** Casing inconsistente em `device` (`Mobile`, `DESKTOP`, `desktop`).
  - *Remediação:* `LOWER(TRIM(device))` na staging.
- **S3 [Consistência]:** Casing inconsistente em `country` (`br`, `Br`, `BR`).
  - *Remediação:* `UPPER(TRIM(country))` na staging.
- **S4 [Segurança/Qualidade]:** Scrapers e bots automatizados não sinalizados (`is_bot = FALSE`).
  - *Remediação:* Heurística de volume de buscas por janela temporal (janela deslizante de 5 min).
- **S5 [Razoabilidade]:** Sessões com duração excessiva (> 24h).
  - *Remediação:* Flag de anomalia de sessão sem encerramento formal.

### 3.3 `raw_searches`
- **SR1 [Consistência Temporal]:** Data de devolução anterior à retirada (`dropoff_date < pickup_date`).
  - *Remediação:* Teste genérico de validação de datas e flag analítica.
- **SR2 [Integridade Referencial]:** `partner_id_clicked` inexistente na tabela de parceiros (chave órfã).
  - *Remediação:* Left join protegido e teste de integridade referencial.
- **SR3 [Padronização]:** Nomes de cidades com capitalização heterogênea em `pickup_location`.
  - *Remediação:* Macro `clean_location.sql` mapeando cidades para Proper Case.
- **SR4 [Detecção de Bots]:** Volumes atípicos de busca (> 50 buscas em 5 minutos por sessão).
  - *Remediação:* Identificação analítica e quarentena de sessões maliciosas.

### 3.4 `raw_bookings`
- **B1 [Consistência]:** Variação de casing no campo `status` (`CONFIRMED`, `Confirmed`, `confirmed`).
  - *Remediação:* `LOWER(TRIM(status))` na staging.
- **B2 [Precisão/Completude]:** Valores nulos ou não-positivos em `total_amount` para reservas confirmadas/concluídas.
  - *Remediação:* Expectation de valor positivo condicional a status ativo.
- **B3 [Consistência Temporal]:** `dropoff_date <= pickup_date`.
  - *Remediação:* Teste genérico `test_date_order`.
- **B4 [Integridade Referencial]:** Reservas atribuídas a parceiros inativos ou inexistentes.
  - *Remediação:* Teste singular de integridade comercial.
- **B5 [Padronização]:** Nomes de cidades em `pickup_location` despadronizados.
  - *Remediação:* Macro `clean_location.sql`.
- **B6 [Razoabilidade]:** Outliers de faturamento por categoria de veículo.
  - *Remediação:* Monitoramento de distribuição estatística (Z-Score).
- **B7 [Fraude/Risco]:** Múltiplas reservas por mesmo `user_id` no mesmo dia.
  - *Remediação:* Flag de auditoria de risco de duplicidade de reserva.
- **B8 [Unicidade]:** Duplicatas exatas de `booking_id`.
  - *Remediação:* Deduplicação determinística via `ROW_NUMBER() OVER (PARTITION BY booking_id ORDER BY booked_at DESC)`.

### 3.5 `raw_cancellations`
- **C1 [Integridade Referencial]:** `booking_id` sem reserva correspondente em `raw_bookings`.
  - *Remediação:* Teste singular `assert_no_orphan_cancellation`.
- **C2 [Risco Operacional]:** Cancelamentos tardios após a data de retirada (`days_before_pickup < 0`).
  - *Remediação:* Coluna analítica `is_late_cancellation` na tabela fato.
- **C3 [Precisão Financeira]:** Valor de reembolso superior ao montante total pago (`refund_amount > total_amount`).
  - *Remediação:* Teste singular `assert_refund_not_exceeds_total`.
- **C4 [Unicidade Negocial]:** Múltiplos cancelamentos para uma mesma reserva.
  - *Remediação:* Deduplicação e teste singular `assert_no_duplicate_cancellation`.

### 3.6 Relações Inter-Tabelas (Cross-Table)
- **X1 [Integridade Referencial]:** `raw_bookings.session_id` órfão em relação a `raw_sessions`.
- **X2 [Integridade Referencial]:** `raw_searches.session_id` órfão em relação a `raw_sessions`.
- **X3 [Consistência de Estado]:** Reserva com status `cancelled` sem registro de cancelamento.
- **X4 [Consistência de Estado]:** Reserva com registro em `raw_cancellations` mas status != `cancelled`.

---

## 4. Política de Privacidade e Tratamento de PII

### 4.1 Inventário de Dados Pessoais
- `raw_partners.contact_email`: Dado pessoal corporativo/individual. Classificado como **Restrito**.
- `user_id`: Identificador pseudo-anônimo (UUIDv4). Classificado como **Interno**.

### 4.2 Arquitetura de Desidentificação
- Fonte (Raw): Acesso estritamente restrito a administradores de banco de dados.
- Staging: Transformação irreversível de `contact_email` via hashing criptográfico MD5 normalizado.
- Marts / BI: Zero exposição de e-mails em texto plano. Apenas hashes analíticos permitidos para unificação de cadastros.

---

## 5. Acordo de Nível de Serviço (SLA) de Qualidade

| Métrica | Limite Tolerável | Limite de Alarme (Incidente) | Ação Requerida |
|---|---|---|---|
| Unicidade de PKs | 100% | < 100% | Pipeline bloqueado imediatamente |
| Completude em Campos Mandatórios | ≥ 97% | < 92% | Alerta para equipe de engenharia |
| Integridade Referencial (FKs) | ≥ 98% | < 95% | Quarentena de registros órfãos |
| Consistência de Domínio pós-Staging | 100% | < 99% | Falha em dbt test e revisão de de-para |
| Consistência Temporal | ≥ 99% | < 95% | Registros sinalizados para auditoria |
| Freshness dos Dados | D-1 (24h) | > 36h | Abertura de incidente operacional |
