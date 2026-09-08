# Relatório de Governança e Qualidade de Dados — Case Rentcars

## 1. Visão Geral
Este documento consolida a auditoria de qualidade de dados, mapeamento de anomalias intencionais e não intencionais identificadas nos dados brutos (`challenges/data/`), além das estratégias de saneamento e políticas de governança implementadas no pipeline de Analytics Engineering.

## 2. Inventário de Anomalias Mapeadas
*(A ser detalhado durante a execução do Desafio 4)*

| Tabela | Coluna | Problema Identificado | Impacto no Negócio | Tratamento Aplicado no dbt |
|---|---|---|---|---|
| `raw_sessions` | `is_bot` | Presença de sessões artificiais | Distorção da taxa de conversão (CvR) | Filtro explícito nas camadas de consumo |
| `raw_bookings` | `currency` | Transações em múltiplas moedas | Impossibilidade de soma direta de GMV | Segregação obrigatória por código de moeda |
| `raw_cancellations`| `booking_id` | Duplicidade potencial de cancelamento | Fan-out em faturamento | Deduplicação para granularidade 1:0..1 |

## 3. Políticas de Governança e LGPD
- Anonimização de PII (`contact_email`, `user_id`).
- Contratos de dados e testes contínuos no dbt.
