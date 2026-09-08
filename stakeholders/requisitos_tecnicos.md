# Especificação de Requisitos Técnicos e Resolução de Conflitos — Revenue & Pricing

Este documento traduz os achados estratégicos obtidos durante o Stakeholder Discovery da área de **Revenue & Pricing** em especificações técnicas de Engenharia de Analytics, arquitetura de dados To-Be e gestão de conflitos de métricas corporativas.

---

## 1. Mapeamento de Arquitetura: As-Is (Estado Atual) vs. To-Be (Estado Proposto)

### 1.1 Fluxo As-Is (Fragmentado, Manual e de Alto Risco Operacional)

```
┌─────────────────┐      ┌─────────────────────────┐      ┌───────────────────────┐      ┌───────────────────────┐
│ Banco de Dados  │      │ Scripts SQL Manuais     │      │ Planilhas Excel       │      │ Decisão Executiva     │
│ Operacional     │─────▶│ Extração de CSVs na     │─────▶│ VLOOKUPs, PROCVs e    │─────▶│ Decisões tomadas com  │
│ (OLTP Produção) │      │ segunda-feira de manhã  │      │ deduplicações locais  │      │ atraso de 2 a 5 dias  │
└─────────────────┘      └─────────────────────────┘      └───────────────────────┘      └───────────────────────┘
                                                               │                                      │
                                                               ▼                                      ▼
                                                  ┌─────────────────────────┐            ┌─────────────────────────┐
                                                  │ Versões Conflitantes    │            │ Risco de Negócio:       │
                                                  │ • Finance: R$ 23,8M Líq │            │ • Margens infladas      │
                                                  │ • Revenue: R$ 26,5M Bruto│           │ • Parceiro fantasma     │
                                                  │ • Produto: R$ 28,1M GMV │            │ • Perda de comissão     │
                                                  └─────────────────────────┘            └─────────────────────────┘
```

**Dores do Modelo As-Is:**
1. **Desperdício de Capacidade Analítica:** ~7 horas semanais dedicadas à limpeza manual de CSVs e cruzamentos em planilhas Excel.
2. **Latência Inaceitável:** O fechamento semanal só é concluído na terça-feira à tarde (D-2 a D-5).
3. **Múltiplas Versões da Verdade:** Cada departamento (Revenue, Finanças e Produto) possui sua própria fórmula de cálculo para receita e cancelamento.
4. **Poluição por Bots:** Tráfego de scrapers/crawlers não filtrado distorce as taxas de conversão de buscas e sessões.
5. **Multi-moeda sem Governança:** Conversões cambiais calculadas manualmente por taxas médias estáticas no Excel.

---

### 1.2 Fluxo To-Be (Automatizado, Centralizado e Contratualizado)

```
┌─────────────────────────────────┐
│ Fontes Transacionais Brutas     │
│ (CSV / Postgres / CDC)          │
└────────────────┬────────────────┘
                 │
                 ▼
┌────────────────────────────────────────────────────────────────────────┐
│ Camada de Staging (dbt)                                                │
│ • Deduplicação determinística via ROW_NUMBER()                         │
│ • Hashing criptográfico de PII: hash_email(contact_email)              │
│ • Padronização de domínios (casing, trimming, Proper Case em cidades)  │
└────────────────┬───────────────────────────────────────────────────────┘
                 │
                 ▼
┌────────────────────────────────────────────────────────────────────────┐
│ Camada Intermediária (dbt)                                             │
│ • int_bookings_with_cancellations: resolução 1:0..1 de cancelamentos    │
│ • Eliminação de fan-outs e cálculo de days_before_pickup               │
└────────────────┬───────────────────────────────────────────────────────┘
                 │
                 ▼
┌────────────────────────────────────────────────────────────────────────┐
│ Camada de Marts Core (Star Schema / DuckDB)                            │
│ • dim_partners (com tier e commission_rate)                            │
│ • dim_users (jornada consolidada de acessos)                           │
│ • fct_sessions (expurgo ativo de bots: is_bot = FALSE)                 │
│ • fct_bookings (fato enriquecida com receita e flags de cancelamento)  │
└────────────────┬───────────────────────────────────────────────────────┘
                 │
                 ├───────────────────────────────┐
                 ▼                               ▼
┌─────────────────────────────────┐   ┌─────────────────────────────────┐
│ Marts Analíticos Especializados │   │ Contrato de Dados Formal        │
│ • mart_partner_profitability    │   │ (data_contract.yaml)            │
│ • mart_partner_risk             │   │ • SLAs de D-1 (08:00 AM)        │
│ • mart_cohort_channel           │   │ • 88 Testes Automatizados no CI │
│ • mart_currency_summary         │   │ • Semântica Única de Métricas   │
└────────────────┬────────────────┘   └────────────────┬────────────────┘
                 │                                     │
                 └──────────────────┬──────────────────┘
                                    │
                                    ▼
┌────────────────────────────────────────────────────────────────────────┐
│ Camada de Entrega e Decisão                                            │
│ • Dashboard Executivo Interativo (Streamlit / BI Corporativo)          │
│ • Self-Service SQL Confiável para Analistas de Revenue                 │
│ • Fechamento Financeiro Automatizado sem Conflito de Números           │
└────────────────────────────────────────────────────────────────────────┘
```

**Ganhos do Modelo To-Be:**
- **Zero Intervenção Manual:** Pipeline executado automaticamente via dbt com materialização incremental.
- **SLA D-1 Garantido:** Dados consolidados disponíveis diariamente às 08:00 com monitoramento de pipeline.
- **Governança de Integridade:** 88 testes automatizados garantem que duplicatas, nulos ou anomalias sejam capturados antes da publicação.
- **Fonte Única da Verdade:** O Data Contract formaliza a existência simultânea e pacificada de visões de negócio concorrentes.

---

## 2. Tradução de Necessidades de Negócio em Especificações Técnicas

### 2.1 Demanda 1: "Auditoria de Rentabilidade Real por Locadora Parceira"

| Dimensão | Especificação Técnica |
|---|---|
| **Problema de Negócio** | Revenue não sabe se locadoras de alto volume (ex: Bronze com altas comissões nominais) são rentáveis após dedução dos reembolsos de cancelamento no balcão. |
| **Modelos Fonte** | `fct_bookings` LEFT JOIN `dim_partners` |
| **Granularidade** | 1 linha por parceiro (`partner_id`), por mês de competência (`month`), por moeda (`currency`). |
| **Filtros Mandatórios** | `booking_status IN ('confirmed', 'completed')`, `is_bot = FALSE` na sessão de origem. |
| **Métricas Calculadas** | • `gross_gmv`: `SUM(total_amount)`<br>• `commission_earned`: `SUM(total_amount * commission_rate)`<br>• `total_refunded`: `SUM(COALESCE(refund_amount, 0))`<br>• `net_platform_margin`: `commission_earned - total_refunded`<br>• `effective_take_rate`: `net_platform_margin / NULLIF(gross_gmv, 0)` |
| **Modelo Proposto** | `models/marts/analytics/mart_partner_profitability.sql` (Tabela) |

---

### 2.2 Demanda 2: "Detecção Estatística e Quarentena de Locadoras com Risco de Cancelamento"

| Dimensão | Especificação Técnica |
|---|---|
| **Problema de Negócio** | Locadoras como a Hertz (PRT0004) geram atrito extremo ao cancelar 27% das reservas, gerando chamados de suporte e perda de reputação. |
| **Modelos Fonte** | `fct_bookings` INNER JOIN `dim_partners` |
| **Granularidade** | 1 linha por parceiro (`partner_id`). |
| **Cálculo Estatístico** | Cálculo de `AVG(cancellation_rate)` e `STDDEV_POP(cancellation_rate)` da população para determinação do Z-Score:<br>`z_score = (partner_cancel_rate - avg_rate) / stddev_rate`. |
| **Critério de Alerta** | Flag `outlier_status`: `CASE WHEN z_score > 2.0 THEN 'CRITICAL_OUTLIER' ELSE 'HEALTHY' END`. |
| **Ação Integrada** | Notificação via webhook para time de Supply suspender anúncios sem confirmação instantânea. |
| **Modelo Proposto** | `models/marts/analytics/mart_partner_risk.sql` (Tabela) |

---

### 2.3 Demanda 3: "Análise de LTV e Retenção por Coorte Mensal de Aquisição"

| Dimensão | Especificação Técnica |
|---|---|
| **Problema de Negócio** | Acompanhar a maturação monetária dos clientes adquiridos a cada mês e identificar recompra ao longo do tempo. |
| **Modelos Fonte** | `dim_users` + `fct_sessions` + `fct_bookings` |
| **Granularidade** | 1 linha por mês de primeiro acesso (`cohort_month`), por mês de maturação (`month_number`). |
| **Filtros Mandatórios** | `user_id IS NOT NULL`, `is_bot = FALSE`. |
| **Métricas Calculadas** | • `cohort_size`: Contagem de usuários únicos adquiridos.<br>• `cumulative_revenue`: Faturamento total gerado pela coorte até o mês N.<br>• `ltv_per_user`: `cumulative_revenue / cohort_size`.<br>• `repeat_booking_rate`: Percentual de usuários com `>= 2` reservas. |
| **Modelo Proposto** | `models/marts/analytics/mart_cohort_channel.sql` (Tabela) |

---

### 2.4 Demanda 4: "Gestão Financeira e Relatórios Multi-Moeda Consolidados"

| Dimensão | Especificação Técnica |
|---|---|
| **Problema de Negócio** | Distorção cambial ao somar transações em ARS, CLP, COP, USD e BRL na mesma métrica sem explicitação. |
| **Modelos Fonte** | `fct_bookings` |
| **Granularidade** | 1 linha por mês (`month`), por país de retirada (`country`), por moeda contratada (`currency`). |
| **Abordagem Adotada** | **Segregação Estrita por Moeda:** Exposição de colunas nominais em moeda local, impedindo soma aritmética imprópria.<br>**Suporte Futuro a Câmbio:** Preparação de interface para integração com tabela de taxas diárias de câmbio (FX). |
| **Modelo Proposto** | `models/marts/analytics/mart_currency_summary.sql` (View) |

---

## 3. Gestão de Conflito de Métricas Corporativas

Em marketplaces bilaterais como a Rentcars, áreas funcionais distintas utilizam naturalmente terminologias semelhantes para conceitos com objetivos negociais divergentes. A missão da Engenharia de Analytics não é arbitrar de forma arbitrária quem está "certo", mas sim **formalizar a semântica de cada métrica no DW, eliminando as discrepâncias de extração**.

---

### 3.1 Conflito 1: A Definição do Indicador de "Receita"

#### Divergência Entre Áreas:

| Stakeholder | Nome da Métrica | Fórmula de Cálculo | Justificativa do Stakeholder |
|---|---|---|---|
| **Revenue & Pricing** | **Receita Bruta Confirmada (`gross_revenue`)** | `SUM(total_amount)`<br>`WHERE booking_status IN ('confirmed', 'completed')` | Mede o volume de negócios gerado pelo esforço de precificação e atração, independentemente do pós-venda. |
| **Finanças & Controladoria** | **Receita Líquida (`net_revenue`)** | `SUM(total_amount) - SUM(COALESCE(refund_amount, 0))`<br>`WHERE booking_status IN ('confirmed', 'completed', 'cancelled')` | Reflete o caixa contábil efetivo que ingressou na companhia após a liquidação dos estornos concedidos. |
| **Produto & Growth** | **GMV Global (`gmv`)** | `SUM(total_amount)` *(sem filtro de status)* | Mede a demanda bruta total capturada pelo motor de buscas, incluindo intenções não concluídas e pendentes. |

#### Solução de Engenharia Implementada:
O modelo dimensional central `fct_bookings` e o mart `mart_revenue_metrics` fornecem as três medidas calculadas explicitamente, evitando que analistas recalculem fórmulas em suas camadas de apresentação:

```sql
-- Exemplo de implementação no mart analítico
SELECT
    DATE_TRUNC('month', booked_at) AS reference_month,
    currency,
    -- 1. Visão Revenue:
    SUM(CASE WHEN booking_status IN ('confirmed', 'completed') THEN total_amount ELSE 0 END) AS gross_revenue,
    -- 2. Visão Finanças:
    SUM(CASE WHEN booking_status IN ('confirmed', 'completed') THEN total_amount ELSE 0 END) 
        - SUM(COALESCE(refund_amount, 0)) AS net_revenue,
    -- 3. Visão Produto:
    SUM(total_amount) AS gmv_total
FROM {{ ref('fct_bookings') }}
GROUP BY 1, 2;
```

**Arbitragem e Governança:** O Data Contract (`data_contract.yaml`) documenta as 3 variantes com seus respectivos proprietários, vinculando cada relatório corporativo à métrica aprovada.

---

### 3.2 Conflito 2: A Base de Cálculo da "Taxa de Cancelamento"

#### Divergência Entre Áreas:

| Stakeholder | Denominação | Fórmula do Indicador | Impacto da Fórmula |
|---|---|---|---|
| **Revenue / Supply** | **Taxa Transacional de Cancelamento (`cancellation_rate_transactional`)** | `COUNT(cancelados) / COUNT(confirmed + completed + cancelled)` | **Taxa Realista (24,05%):** Reflete a proporção exata de reservas que o cliente tentou usufruir mas foram abortadas. |
| **Operações / CS** | **Taxa Bruta sobre Registros (`cancellation_rate_gross`)** | `COUNT(cancelados) / COUNT(todos os booking_ids do banco)` | **Taxa Diluída (23,89%):** Inclui na base reservas `pending` e `no_show`, gerando uma falsa percepção de menor atrito operacional. |

#### Solução de Engenharia Implementada:
1. A métrica oficial corporativa é fixada como **Taxa Transacional (`cancellation_rate_transactional`)**, pois cancelamentos só fazem sentido econômico em reservas que atingiram confirmação prévia.
2. Na tabela `fct_bookings`, o campo `is_cancelled` foi padronizado para representar univocamente o evento de cancelamento.
3. O Data Contract documenta formalmente o denominador aceito, impedindo que apresentações de diretoria utilizem a base diluída sem autorização da governança de dados.

---

## 4. Próximos Passos de Modelagem (Roadmap Analítico)

Os 4 modelos especializados propostos (`mart_partner_profitability`, `mart_partner_risk`, `mart_cohort_channel`, `mart_currency_summary`) estão formalizados tecnicamente para entrar na sprint de evolução analítica, expandindo a camada Gold sem alterar os modelos Star Schema core já estáveis e testados.
