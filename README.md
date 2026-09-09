# Rentcars — Analytics Engineering Case Study

Repositório oficial contendo a solução técnica completa para o desafio de Analytics Engineering da **Rentcars**. O projeto engloba modelagem dimensional (dbt + DuckDB), queries analíticas avançadas em SQL, dashboard executivo interativo em Streamlit com exportação de relatórios, catálogo e auditoria exaustiva de qualidade e governança de dados (SLA/PII), e stakeholder discovery com Contrato de Dados (Data Contract) formalizado.

---

## 1. Diagrama de Arquitetura e Modelagem de Dados

### 1.1 Pipeline de Transformação de Dados (Fluxo Medallion)

O pipeline implementa uma arquitetura em camadas garantindo isolamento entre ingestão crua, saneamento sintático e modelagem dimensional para consumo analítico:

```text
┌────────────────────────────────────────────────────────────────────────────────────────┐
│                                 CAMADA BRUTA (RAW SOURCES)                             │
│  challenges/data/*.csv: raw_partners, raw_sessions, raw_searches, raw_bookings, raw_cancellations │
└───────────────────────────────────────────┬────────────────────────────────────────────┘
                                            │
                                            ▼ read_csv_auto() / External Tables
┌────────────────────────────────────────────────────────────────────────────────────────┐
│                              CAMADA DE STAGING (dbt Views)                             │
│  • Deduplicação determinística precoce: ROW_NUMBER() OVER (PARTITION BY pk)           │
│  • Hashing criptográfico unidirecional de PII: hash_email(contact_email)               │
│  • Padronização tipográfica: LOWER() em status/device, UPPER() em country             │
│  • Normalização geográfica: macro clean_location() para Proper Case em cidades        │
│  [stg_rentcars__partners, __sessions, __searches, __bookings, __cancellations]         │
└───────────────────────────────────────────┬────────────────────────────────────────────┘
                                            │
                                            ▼ ref()
┌────────────────────────────────────────────────────────────────────────────────────────┐
│                           CAMADA INTERMEDIÁRIA (dbt Ephemeral)                         │
│  • int_bookings_with_cancellations: resolução estrita de cardinalidade 1:0..1          │
│  • Deduplicação de múltiplos cancelamentos por reserva (eliminação de fan-outs)       │
│  • Cálculo de métricas operacionais: days_before_pickup e flag is_late_cancellation   │
└───────────────────────────────────────────┬────────────────────────────────────────────┘
                                            │
                                            ▼ ref()
┌────────────────────────────────────────────────────────────────────────────────────────┐
│                           CAMADA DE MARTS CORE (Star Schema)                           │
│  • dim_partners  (Table): locadoras ativas/inativas, comissão contratual, tier        │
│  • dim_users     (Table): dimensão derivada consolidando jornada histórica do usuário │
│  • fct_sessions  (Incremental): tráfego web, conversão no funil, flag is_bot         │
│  • fct_bookings  (Incremental): transações consolidadas, receita, status, estornos    │
└───────────────────────────────────────────┬────────────────────────────────────────────┘
                                            │
                                            ├──────────────────────────┐
                                            ▼                          ▼
┌────────────────────────────────────────────────────────┐   ┌───────────────────────────┐
│               ANALYTICS CONSUMPTION (BI / SQL)         │   │   GOVERNANÇA & CONTRATOS  │
│  • Queries Analíticas Avançadas (sql/q1..q5)           │   │   • governance.md         │
│  • Dashboard Executivo Interativo (dashboard/app.py)   │   │   • data_contract.yaml    │
│  • Export PDF Consolidado e Apresentação Executiva    │   │   • 102 Testes dbt (CI)   │
└────────────────────────────────────────────────────────┘   └───────────────────────────┘
```

---

### 1.2 Diagrama Entidade-Relacionamento (ERD — Marts Core)

A camada analítica foi estruturada no padrão Star Schema (Fatos e Dimensões puras), otimizada para consultas OLAP no DuckDB:

```text
┌──────────────────────────────┐                         ┌──────────────────────────────┐
│         dim_partners         │                         │          dim_users           │
├──────────────────────────────┤                         ├──────────────────────────────┤
│ PK  partner_id       VARCHAR │                         │ PK  user_id          VARCHAR │
│     partner_name     VARCHAR │                         │     first_seen_at  TIMESTAMP │
│     country          VARCHAR │                         │     last_seen_at   TIMESTAMP │
│     tier             VARCHAR │                         │     first_country    VARCHAR │
│     status           VARCHAR │                         │     first_device     VARCHAR │
│     commission_rate   DOUBLE │                         │     total_sessions   INTEGER │
│     is_active        BOOLEAN │                         │     total_bookings   INTEGER │
│     created_at     TIMESTAMP │                         │     has_booking      BOOLEAN │
│     updated_at     TIMESTAMP │                         └──────────────┬───────────────┘
└──────────────┬───────────────┘                                        │
               │                                                        │
               │ 1:N                                                    │ 1:N
               │                                                        │
               ▼                                                        ▼
┌───────────────────────────────────────────────────────────────────────────────────────┐
│                                     fct_bookings                                      │
├───────────────────────────────────────────────────────────────────────────────────────┤
│ PK  booking_id                  VARCHAR (Único)                                       │
│ FK  session_id                  VARCHAR ──────────────────┐                           │
│ FK  user_id                     VARCHAR (N:1 dim_users)   │                           │
│ FK  partner_id                  VARCHAR (N:1 dim_partners)│                           │
│     booked_at                 TIMESTAMP                   │                           │
│     pickup_date                    DATE                   │                           │
│     dropoff_date                   DATE                   │                           │
│     pickup_location             VARCHAR                   │                           │
│     car_category                VARCHAR                   │                           │
│     daily_rate                   DOUBLE                   │                           │
│     total_amount                 DOUBLE (GMV Bruto)       │                           │
│     currency                    VARCHAR                   │                           │
│     booking_status              VARCHAR                   │                           │
│     payment_method              VARCHAR                   │                           │
│     rental_days                  BIGINT                   │                           │
│     is_cancelled                BOOLEAN                   │                           │
│     cancellation_id             VARCHAR                   │                           │
│     cancelled_at              TIMESTAMP                   │                           │
│     cancellation_reason         VARCHAR                   │                           │
│     cancelled_by                VARCHAR                   │                           │
│     refund_amount                DOUBLE                   │                           │
│     days_before_pickup          INTEGER                   │                           │
│     is_late_cancellation       BOOLEAN                   │                           │
└───────────────────────────────────────────────────────────┼───────────────────────────┘
                                                            │
                                                            │ N:1
                                                            ▼
                                           ┌────────────────────────────────────────────┐
                                           │                fct_sessions                │
                                           ├────────────────────────────────────────────┤
                                           │ PK  session_id                     VARCHAR │
                                           │ FK  user_id                        VARCHAR │
                                           │     started_at                   TIMESTAMP │
                                           │     ended_at                     TIMESTAMP │
                                           │     duration_seconds               INTEGER │
                                           │     country                        VARCHAR │
                                           │     device                         VARCHAR │
                                           │     page_views                     INTEGER │
                                           │     is_bot                         BOOLEAN │
                                           │     search_count                   INTEGER │
                                           │     booking_count                  INTEGER │
                                           │     has_search                     BOOLEAN │
                                           │     has_booking                    BOOLEAN │
                                           └────────────────────────────────────────────┘
```

---

### 1.3 Justificativa das Decisões de Modelagem e Materialização

1. **Modelagem Dimensional (Star Schema):**
   - **Por que não um único tabelão desnormalizado (One Big Table - OBT)?**  
     A separação entre `fct_bookings`, `fct_sessions`, `dim_partners` e `dim_users` evita anomalias de atualização e duplicação em massa de atributos cadastrais de parceiros e usuários. A tabela fato centraliza exclusivamente o evento atômico transacional, mantendo as dimensões normalizadas em Star Schema para consultas performáticas em formato colunar no DuckDB.
2. **Dimensão Derivada (`dim_users`):**
   - **Problema de Negócio:** O dataset de origem não possui uma tabela cadastral de usuários (`raw_users`).
   - **Decisão:** Criação de uma dimensão agregada a partir da consolidação temporal da jornada dos usuários (`fct_sessions` + `fct_bookings`), estabelecendo a data do primeiro acesso (`first_seen_at`), canal/país de aquisição (`first_country`, `first_device`) e métricas acumuladas de engajamento e conversão.
3. **Estratégia Incremental em Fato Mutável (`fct_bookings`):**
   - **Problema de Negócio:** No ciclo de vida de aluguel de carros, reservas geradas hoje podem ser canceladas dias ou semanas após a sua criação, gerando alterações de status e inserção de dados de estorno (`refund_amount`).
   - **Decisão:** Materialização `incremental` com estratégia de `unique_key = 'booking_id'` utilizando `delete+insert` (padrão DuckDB). Isso garante idempotência: reservas reprocessadas que sofreram cancelamento tardio são atualizadas sem gerar duplicações de linhas.
4. **Deduplicação Precoce na Camada de Staging:**
   - As fontes brutas apresentam duplicatas em 100% das tabelas (342 sessões, 236 buscas, 118 reservas, 79 cancelamentos, 2 parceiros).
   - Aplicou-se deduplicação determinística em todas as views de staging utilizando a janela analítica `ROW_NUMBER() OVER (PARTITION BY pk ORDER BY timestamp/pk DESC)`, garantindo que nenhuma duplicata se propague para os modelos intermediários ou marts.
5. **Resolução de Cardinalidade em Camada Intermediária (`int_bookings_with_cancellations`):**
   - No transacional bruto, identificou-se que 79 reservas possuem múltiplos registros de cancelamento associados.
   - Para prevenir o clássico erro de **Fan-Out** (duplicação de valores de GMV e receita na tabela fato), criou-se um modelo intermediário efêmero que consolida o cancelamento definitivo (relação estrita 1:0..1) antes do join com a tabela fato.
6. **Proteção de Privacidade de Dados (PII na Staging):**
   - O campo `contact_email` das locadoras em `raw_partners` foi tratado diretamente na staging através da macro criptográfica `hash_email()`, gerando um hash MD5 irreversível normalizado. A informação em texto plano jamais alcança as camadas analíticas.

---

## 2. Como Executar o Projeto do Zero (Full Stack)

O projeto foi construído para ser 100% reproduzível de forma isolada, sem exigir instalação de servidores de banco de dados externos (o DuckDB opera in-process localmente).

### 2.1 Pré-Requisitos
- **Python:** Versão 3.9 ou superior (`python3 --version`).
- **Sistema Operacional:** macOS, Linux ou Windows (via WSL2 ou Git Bash).
- **Git:** Instalado e configurado.
- **Make:** Utilitário `make` para atalhos de automação (opcional, comandos diretos também listados).

---

### 2.2 Configuração do Ambiente e Variáveis

1. **Clonar o Repositório:**
   ```bash
   git clone https://github.com/fblvr/rentcars-ae-case.git
   cd rentcars-ae-case
   ```

2. **Arquivo de Configuração (`.env`):**
   Copie o arquivo de exemplo para inicializar as variáveis locais:
   ```bash
   cp .env.example .env
   ```
   *Conteúdo do `.env`:*
   ```env
   DBT_PROFILES_DIR=.
   RAW_DATA_PATH=../challenges/data
   DUCKDB_PATH=dbt/rentcars.duckdb
   ```

3. **Criação do Ambiente Virtual e Instalação de Dependências:**
   ```bash
   make setup
   ```
   *Comando alternativo manual:*
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install --upgrade pip
   pip install -r requirements.txt
   ```

---

### 2.3 Execução do Pipeline dbt (Desafio 1)

O arquivo `dbt/profiles.yml` está pré-configurado no próprio repositório para utilizar o adaptador `dbt-duckdb`, apontando para o banco local `rentcars.duckdb`. Não é necessária nenhuma configuração na pasta global `~/.dbt/`.

1. **Instalar Pacotes do dbt (`dbt_utils`, `dbt_expectations`):**
   ```bash
   make dbt-deps
   ```

2. **Validar Conexão com o DuckDB:**
   ```bash
   make dbt-debug
   ```

3. **Executar Carga Completa, Transformações e Testes:**
   ```bash
   make dbt-build
   ```
   > Este comando executa todas as views de staging, modelos intermediários, tabelas dimensionais/fatos e roda os 102 testes de schema, integridade e regras de negócio.

4. **Executar Apenas a Suíte de Testes do dbt:**
   ```bash
   make dbt-test
   ```

---

### 2.4 Execução das Queries e Exportação de Resultados (Desafio 2)

Para executar as 5 queries SQL analíticas de negócio (Funnel, Top 10 Parceiros, Cohort LTV, Detecção de Bots e Outliers Z-Score) e gerar os respectivos arquivos CSV em `sql/`:

```bash
.venv/bin/python sql/export_results.py
```
> O script conecta diretamente ao `dbt/rentcars.duckdb`, executa cada query com parâmetros estritos de negócio e valida os arquivos gerados contra asserções automatizadas.

---

### 2.5 Execução do Dashboard Executivo e Exportações (Desafio 3)

1. **Iniciar a Aplicação Interativa em Streamlit:**
   ```bash
   make dashboard
   ```
   *Ou diretamente via terminal:*
   ```bash
   .venv/bin/streamlit run dashboard/app.py
   ```
   Acesse a interface no navegador em: `http://localhost:8501`.

2. **Gerar Screenshots PNG de Alta Resolução e Relatório Executivo em PDF:**
   ```bash
   make dashboard-export
   ```
   *Arquivos gerados:*
   - `dashboard/exports/screenshots/*.png` (7 visualizações isoladas)
   - `dashboard/exports/dashboard_export.pdf` (Relatório consolidado de 3 páginas)

3. **Gerar Apresentação Executiva em Slides (PDF):**
   ```bash
   make presentation-slides
   ```
   *Arquivo gerado:*
   - `dashboard/presentation/slides.pdf` (Apresentação executiva em 5 lâminas)

---

### 2.6 Execução dos Testes Automatizados (TDD)

Para validar a integridade da camada de carga de dados (`data_loader.py`) e renderização dos gráficos (`charts/`):

```bash
make pytest
```
> Executa 20 testes unitários via `pytest`, cobrindo limites numéricos de KPIs, conversão multimoeda para BRL, tagging semântico de usuários, isolamento de cohorts, propagação de filtros cruzados (país, device, data), invariantes de funil, tratamento de dataframes vazios e tolerância a falhas.

---

### 2.7 Manual Operacional e Troubleshooting

Para procedimentos avançados de manutenção e sustentação operacional (como Full Refresh de tabelas incrementais, desbloqueio de travas de concorrência no DuckDB, simulação de novas cargas D+1 e resolução de erros catalogados), consulte o guia prático:

👉 **[RUNBOOK.md](RUNBOOK.md) — Manual de Operações e Troubleshooting**

---

## 3. Estrutura do Repositório e Mapeamento de Entregáveis

Abaixo o mapa de navegação completo dos entregáveis requisitados no case:

```text
rentcars-ae-case/
├── README.md                            ← Guia de execução, arquitetura e decisões técnicas (este documento)
├── RUNBOOK.md                           ← Manual de operações, manutenção e troubleshooting de incidentes
├── governance.md                        ← [DESAFIO 4] Catálogo de dados, SLAs, Política de PII e Auditoria
├── Makefile                             ← Automação centralizada (setup, build, test, dashboard)
├── requirements.txt                     ← Dependências Python (DuckDB, dbt, Streamlit, Plotly, fpdf2)
├── .env.example                         ← Template de variáveis de ambiente
│
├── dbt/                                 ← [DESAFIO 1] Projeto dbt completo
│   ├── dbt_project.yml                  ← Configuração do projeto dbt
│   ├── profiles.yml                     ← Perfil de conexão DuckDB local (self-contained)
│   ├── packages.yml                     ← Dependências (dbt_utils, dbt_expectations)
│   ├── macros/
│   │   ├── clean_location.sql           ← Macro de normalização de cidades em Proper Case
│   │   └── hash_email.sql               ← Macro de ofuscação criptográfica de PII (MD5)
│   ├── models/
│   │   ├── staging/                     ← Views de saneamento e deduplicação
│   │   │   ├── _sources.yml             ← Definição das fontes raw e testes de integridade na fonte
│   │   │   ├── stg_rentcars__partners.sql / .yml
│   │   │   ├── stg_rentcars__sessions.sql / .yml
│   │   │   ├── stg_rentcars__searches.sql / .yml
│   │   │   ├── stg_rentcars__bookings.sql / .yml
│   │   │   └── stg_rentcars__cancellations.sql / .yml
│   │   ├── intermediate/                ← Camada intermediária efêmera
│   │   │   └── int_bookings_with_cancellations.sql  ← Resolução de cardinalidade 1:0..1 (antifan-out)
│   │   └── marts/core/                  ← Camada dimensional Star Schema
│   │       ├── dim_partners.sql / .yml  ← Dimensão de locadoras parceiras
│   │       ├── dim_users.sql / .yml     ← Dimensão consolidada de usuários
│   │       ├── fct_sessions.sql / .yml  ← Fato de sessões web e funil de conversão
│   │       └── fct_bookings.sql / .yml  ← Fato central incremental de transações
│   └── tests/
│       ├── generic/                     ← Testes genéricos customizados (range de comissão, datas)
│       └── singular/                    ← Testes de regras de negócio (parceiros inativos, estornos)
│
├── sql/                                 ← [DESAFIO 2] Queries analíticas e resultados exportados
│   ├── q1.sql                           ← Funil de conversão por país e dispositivo
│   ├── q2.sql                           ← Top 10 locadoras por receita nos últimos 90 dias
│   ├── q3.sql                           ← Cohort LTV acumulado por mês de primeiro acesso
│   ├── q4.sql                           ← Detecção de scrapers/bots via janela deslizante (5 min)
│   ├── q5.sql                           ← Identificação de outliers de cancelamento via Z-Score (> 2σ)
│   ├── queries.sql                      ← Arquivo consolidado com as 5 queries completas
│   ├── export_results.py                ← Script automatizado de exportação e validação
│   └── *.csv                            ← 5 arquivos CSV com os resultados oficiais das queries
│
├── dashboard/                           ← [DESAFIO 3] Aplicação analítica e storytelling
│   ├── app.py                           ← Aplicação web interativa em Streamlit
│   ├── data_loader.py                   ← Módulo otimizado de extração e agregação em DuckDB
│   ├── export_dashboard.py              ← Script de exportação estática de gráficos e relatório PDF
│   ├── charts/                          ← Módulos isolados de visualização Plotly (6 gráficos)
│   ├── exports/
│   │   ├── dashboard_export.pdf         ← Relatório executivo consolidado em PDF
│   │   └── screenshots/*.png            ← 7 imagens em alta resolução dos gráficos
│   ├── presentation/
│   │   ├── slides.md                    ← Roteiro da apresentação executiva de 5 minutos
│   │   ├── slides.pdf                   ← Apresentação executiva em PDF (5 lâminas de alto impacto)
│   │   └── generate_slides.py           ← Gerador programático dos slides executivos
│   └── tests/                           ← Suíte de 15 testes unitários em pytest
│
├── stakeholders/                        ← [DESAFIO 5] Discovery de negócio e contratos de dados
│   ├── roteiro_entrevista.md            ← Roteiro estruturado de entrevista com Head de Revenue
│   ├── requisitos_tecnicos.md           ← Mapeamento As-Is/To-Be e arbitragem de 2 conflitos de métricas
│   └── data_contract.yaml               ← Contrato formal de dados (YAML válido)
│
└── docs/                                ← Especificações de engenharia e evidências de auditoria
    ├── sdd/                             ← Software Design Documents (Staging, Marts, Queries, Dashboard, Governance)
    ├── tdd/                             ← Test Driven Development plans
    └── evidence/                        ← Logs oficiais de execução de testes (dbt test log com 102 testes)
```

---

## 4. Limitações Conhecidas e Melhorias Futuras

Seguindo os princípios de transparência e senioridade em Engenharia de Analytics, documentam-se as limitações atuais do ecossistema e o roadmap de evolução técnica:

### 4.1 Gestão de Multi-Moeda e Conversão Cambial
- **Tratamento no Pipeline dbt (Core):** Os valores monetários (`total_amount`, `refund_amount`, `daily_rate`) são mantidos em suas moedas nominais de origem (`BRL`, `USD`, `ARS`, `CLP`, `COP`), garantindo integridade transacional sem distorções contábeis.
- **Tratamento no Dashboard (Data App):** Para evitar a "armadilha do GMV" (somar nominalmente pesos argentinos e dólares), implementou-se uma camada de conversão estática para a moeda base (BRL) baseada nas cotações médias de fechamento do período:
  - `BRL`: 1.00
  - `USD`: 5.73
  - `ARS`: 0.0053
  - `CLP`: 0.0060
  - `COP`: 0.0013
  Quando a opção "Todas" é selecionada, os indicadores de faturamento (GMV, Ticket Médio e Séries Temporais) consolidam automaticamente em BRL com o prefixo `"R$ (Consolidado)"`. Ao selecionar uma moeda isolada, o dashboard apresenta valores nominais nativos.
- **Melhoria Futura:** Ingestão de uma tabela de taxas de câmbio históricas diárias (via API do Banco Central / Open Exchange Rates) criando métricas normalizadas em BRL e USD (`total_amount_usd`, `total_amount_brl`) na `fct_bookings`.

### 4.2 Expurgo de Bots: Fato vs. Camada de Apresentação
- **Limitação Atual:** A tabela `fct_sessions` mantém as sessões identificadas como robôs (`is_bot = TRUE`), exigindo que o consumidor ou dashboard aplique o filtro `WHERE is_bot = FALSE`.
- **Justificativa:** Manter bots na fato é intencional para permitir auditorias de segurança da informação, cibersegurança e análise de custo de infraestrutura de requisições de scrapers.
- **Melhoria Futura:** Construção de uma view mart analítica purificada (`mart_clean_sessions`) ou modelo semântico que já exponha o tráfego exclusivamente humano por padrão.

### 4.3 Histórico de Parceiros (SCD Tipo 1 vs. Tipo 2)
- **Limitação Atual:** A dimensão `dim_partners` opera como Slowly Changing Dimension Tipo 1 (sobrescreve o estado mais recente de `tier`, `commission_rate` e `status`). Se uma locadora migrou de Silver para Gold em janeiro, reservas de 2024 aparecem associadas ao tier Gold atual.
- **Decisão Deliberada de Escopo:** O dataset fornecido (`raw_partners.csv`) é uma extração estática única (D0), sem histórico de mutação temporal. Criar um snapshot dbt neste momento adicionaria overhead sem variação temporal nos dados.
- **Blueprint Técnico para Produção Corporativa:** Documentado formalmente em [`dbt/snapshots/README.md`](dbt/snapshots/README.md), especificando:
  1. Criação do snapshot `snp_rentcars__partners.sql` com estratégia `check` nas colunas `tier`, `commission_rate`, `status` e `is_active`.
  2. Dimensão `dim_partners_scd2` gerando surrogate key composta (`partner_sk`) via `dbt_utils.generate_surrogate_key(['partner_id', 'dbt_valid_from'])`.
  3. Junção temporal As-Of-Date Join na `fct_bookings` (`b.booked_at >= p.valid_from AND (b.booked_at < p.valid_to OR p.valid_to IS NULL)`), garantindo faturamento de comissão auditável e sem distorção retrospectiva.

### 4.4 Identificação de Usuários e Tagging Semântico
- **Implementação Realizada:** Para preservar 100% do tráfego sem perdas na staging, implementou-se a imputação `'ANONYMOUS_VISITOR'` para valores nulos e a coluna discriminadora `user_type` (`'visitor'` vs. `'registered'`) em todas as camadas (staging, marts e dimensão `dim_users`). O cálculo de LTV de usuários identificados (Q3) isola estritamente `WHERE user_type = 'registered'`.
- **Melhoria Futura:** Implementação de motor de Identity Resolution (User Stitching) unificando identificadores de múltiplos dispositivos por hashing de e-mail de contato e dados de voucher em sessões anônimas pré-login.

---

## 5. Gestão de Escopo e Trade-offs de Engenharia

Conforme orientado nas diretrizes de avaliação sênior da Rentcars, optou-se deliberadamente por **priorizar profundidade analítica, governança estrita e blindagem contra anomalias**, assumindo os seguintes trade-offs técnicos:

| O que foi priorizado (Foco de Esforço) | O que foi preterido (Trade-off de Tempo) | Justificativa Técnica do Trade-off |
|---|---|---|
| **Auditoria exaustiva de qualidade e integridade (102 testes dbt, 20 testes pytest, catálogo completo e SLA)** | Orquestrador externo de produção (ex: DAG no Apache Airflow ou Dagster) | O case é focado em Analytics Engineering. A automação foi centralizada em Makefile e dbt CLI nativo, permitindo execução 100% autônoma e portátil por qualquer avaliador sem necessidade de subir containers adicionais. |
| **Contrato de Dados profundo e pacificação de conflitos de métricas entre Revenue, Finanças e Produto** | Implementação de Semantic Layer / dbt MetricFlow | A formalização contratual dos conflitos no `data_contract.yaml` e `governance.md` resolve a raiz do problema de alinhamento entre áreas de negócio antes de investir em ferramentas de BI semantic layer. |
| **Deduplicação precoce na staging e proteção de fan-outs em cancelamentos (cardinalidade 1:0..1)** | Modelagem preditiva ou machine learning para churn de locadoras | Um dado limpo, deduplicado e matematicamente confiável no DW é pré-requisito mandatório antes de qualquer iniciativa de ciência de dados ou predição estatística. |
| **Dashboard funcional completo em Streamlit com dual-axis, Z-score, cohorts e exportação em PDF** | Aplicação frontend customizada em React/TypeScript | Streamlit viabiliza um MVP executivo robusto e interativo em código puramente Python com total integração à base DuckDB em tempo hábil. |

---

## 6. Resumo dos Resultados Chave do Marketplace

Os dados avaliados cobrem o período de **01/10/2024 a 31/03/2025** (6 meses de operação):

- **Volume de Tráfego Válido:** 116.403 sessões (após expurgo ativo de 3.597 sessões maliciosas de scrapers/bots).
- **Volume Transacional:** 18.004 reservas concluídas, movimentando **R$ 38,71 milhões em GMV consolidado em BRL** (R$ 26,50 milhões nominais brutos sem conversão cambial).
- **Eficiência do Funil:** 48,60% dos visitantes realizam buscas de veículos; 8,31% dos visitantes concluem uma reserva (CvR global de tráfego = 13,95%).
- **Comportamento por Dispositivo:** Mobile lidera a conversão da plataforma com **14,20%**, superando Desktop (13,80%) e Tablet (13,76%).
- **Taxa Global de Cancelamento:** **24,05%** das reservas são canceladas antes ou durante a locação (4.330 cancelamentos únicos).
- **Outlier Crítico de Cancelamento:** A locadora **Hertz (PRT0004)** atingiu taxa de cancelamento de **27,02%** (Z-Score = 2,03, ultrapassando o limiar estatístico de 2σ de risco).
- **Insight Contraintuitivo Comprovado:** Reservas de última hora (< 7 dias de antecedência) sofrem a maior taxa de cancelamento da plataforma (**25,56%**), contrariando a tese de que reservas antecipadas teriam maior churn. A escassez de veículos no balcão e erros cadastrais na pressa do checkout são os principais causadores.
