# Runbook — Manual Operacional e Troubleshooting

Este documento é o manual prático de operação, manutenção e resolução de incidentes da plataforma de Analytics Engineering da **Rentcars**. Destina-se a engenheiros de analytics, engenheiros de dados e operadores de produção responsáveis pela sustentação do ecossistema.

---

## 1. Visão Geral da Operação

O pipeline opera sobre o **DuckDB** como motor OLAP embarcado de alta performance, transformando dados brutos em um Star Schema dimensional auditado via **dbt** e servindo dados analíticos para exportações automatizadas e para o **Dashboard Streamlit**.

```text
  [Arquivos CSV Brutos] 
           │
           ▼
 [Staging Views (dbt)]  ──(Deduplicação & Tagging)──► [Marts: Fatos & Dimensões]
                                                              │
                                     ┌────────────────────────┴────────────────────────┐
                                     ▼                                                 ▼
                         [Queries Analíticas (SQL)]                        [Dashboard Executivo]
                         └── sql/export_results.py                         └── dashboard/app.py
```

---

## 2. Procedimentos Operacionais Padrão (SOP)

### SOP-01: Rebuild Completo de Tabelas Incrementais (Full Refresh)

**Cenário:** Alteração estrutural em regras de negócio, inclusão de novas colunas (ex: `user_type`), ou necessidade de reprocessamento retroativo de reservas/sessões.

**Contexto:**
As tabelas `fct_bookings` e `fct_sessions` utilizam a estratégia `incremental` (`delete+insert`). Se executadas normalmente com `dbt run`, processam apenas registros novos com base na data máxima já carregada. Para forçar o reprocessamento de todo o histórico:

```bash
# Executar a partir da raiz do repositório
cd rentcars-ae-case

# Rebuild apenas da fato de reservas
cd dbt && ../.venv/bin/dbt run --full-refresh --select fct_bookings --profiles-dir .

# Rebuild apenas da fato de sessões
cd dbt && ../.venv/bin/dbt run --full-refresh --select fct_sessions --profiles-dir .

# Rebuild de todo o pipeline com validação de testes
cd dbt && ../.venv/bin/dbt run --full-refresh --profiles-dir . && ../.venv/bin/dbt test --profiles-dir .
```

---

### SOP-02: Gestão de Concorrência e Travamento de Arquivo (DuckDB File Locking)

**Cenário:** O DuckDB adota um modelo de arquivo único (`rentcars.duckdb`). Por padrão, conexões de escrita exigem lock exclusivo no arquivo.

**Boas Práticas de Concorrência:**
1. **Consumo Analítico Seguro:** Toda conexão criada para consumo (como no `dashboard/data_loader.py` e `sql/export_results.py`) deve sempre utilizar o parâmetro `read_only=True`:
   ```python
   con = duckdb.connect("dbt/rentcars.duckdb", read_only=True)
   ```
2. **Execução de Carga (Escrita):** Antes de executar `make dbt-build` ou `dbt run`:
   - Finalize sessões ativas do Streamlit se estiverem retendo handles abertos.
   - Encerre clientes SQL externos (como DBeaver, VSCode DuckDB Extension ou sessões Python interativas).
3. **Desbloqueio Manual de Emergência:** Se um processo abortar de forma abrupta e reter o arquivo de lock (`rentcars.duckdb.wal` ou file descriptor preso):
   ```bash
   # Identificar processos segurando o banco
   lsof | grep rentcars.duckdb

   # Encerrar o processo travado (substituir <PID>)
   kill -9 <PID>
   ```

---

### SOP-03: Ingestão de Novos Dados (Simulação D+1)

**Cenário:** A equipe transacional disponibiliza novos lotes de arquivos CSV para carga.

**Procedimento de Ingestão:**
1. Copie os novos arquivos para o diretório de dados:
   ```bash
   cp novo_lote_raw_bookings.csv challenges/data/raw_bookings.csv
   ```
2. Se o schema de colunas permanecer idêntico, execute a carga incremental padrão:
   ```bash
   make dbt-run
   ```
3. Valide os contratos e regras de integridade com a suíte de testes:
   ```bash
   make dbt-test
   ```
4. Se novas colunas foram adicionadas, atualize `dbt/models/staging/stg_rentcars__*.sql` e execute o **SOP-01 (Full Refresh)**.

---

### SOP-04: Regeneração de Artefatos Analíticos e Relatórios Executivos

**Cenário:** Atualização dos relatórios pós-carga diária.

```bash
# 1. Regenerar os 5 CSVs analíticos com asserções TDD
.venv/bin/python sql/export_results.py

# 2. Exportar figuras PNG de alta resolução e gerar o PDF executivo consolidado
make dashboard-export
# Artefato gerado em: dashboard/exports/dashboard_export.pdf

# 3. Validar a integridade da suíte de testes unitários do dashboard
make pytest
```

---

## 3. Catálogo de Erros e Troubleshooting

| # | Mensagem de Erro | Causa Raiz | Solução Técnica |
|---|---|---|---|
| **E1** | `duckdb.IOException: Could not set lock on file "rentcars.duckdb"` | Outro processo (Streamlit, DBeaver, terminal Python) abriu o banco em modo leitura/escrita exclusivo. | 1. Feche o Streamlit ou conexões ativas.<br>2. Verifique conexões com `lsof \| grep rentcars.duckdb`.<br>3. Garanta que consumidores usem `read_only=True`. |
| **E2** | `IO Error: No files found that match the pattern "../challenges/data/raw_*.csv"` | O comando dbt foi disparado a partir da raiz sem `--project-dir dbt`, ou script Python executou sem mudar para a pasta do DuckDB. | Executar sempre via `Makefile` (`make dbt-run`) ou navegar até `cd dbt` antes de invocar o dbt/python diretamente. |
| **E3** | `Runtime Error: No dbt_project.yml found at expected path` | O comando `dbt` foi invocado diretamente no diretório raiz do repositório em vez de dentro de `dbt/`. | Executar `cd dbt && ../.venv/bin/dbt ... --profiles-dir .` ou utilizar os atalhos do `Makefile`. |
| **E4** | `NotOpenSSLWarning: urllib3 v2 only supports OpenSSL 1.1.1+` | O Python local do macOS utiliza LibreSSL nativo em vez de OpenSSL 3.x. | Trata-se de um warning informativo da biblioteca urllib3. Não bloqueia operações OLAP ou execução do pipeline. |
| **E5** | `Address already in use: 8501` ao rodar o Streamlit | Uma instância anterior do dashboard permaneceu ativa em background na porta 8501. | Identifique e finalize a porta:<br>`lsof -i :8501`<br>`kill -9 <PID>`<br>Ou execute em porta alternativa:<br>`.venv/bin/streamlit run dashboard/app.py --server.port 8502` |
| **E6** | `Column "user_type" not found in fct_bookings` | A tabela incremental foi criada antes da adição do campo e executada com `dbt run` normal. | Executar `dbt run --full-refresh --select fct_bookings --profiles-dir .` para recriar a estrutura da tabela física. |

---

## 4. Checklist de Deploy e Verificação Pré-Entrega

Antes de publicar qualquer alteração no branch `main` ou submeter o repositório para avaliação:

- [ ] `make dbt-build` executa sem erros (`PASS=10 models, 0 errors`).
- [ ] `make dbt-test` completa com sucesso (`102 testes dbt, 0 erros`).
- [ ] `make pytest` executa 100% verde (`20 testes unitários passados`).
- [ ] `python sql/export_results.py` passa nas asserções TDD dos 5 desafios.
- [ ] `make dashboard-export` gera `dashboard/exports/dashboard_export.pdf` atualizado.
- [ ] Nenhum arquivo temporário `.duckdb.wal` ou pasta de cache `.pytest_cache` residual comitada.
