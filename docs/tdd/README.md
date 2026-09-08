# Test-Driven Development (TDD) — Rentcars Analytics Engineering

## 1. Visão Geral e Princípios
O Test-Driven Development (TDD) é aplicado na engenharia de analytics para assegurar determinismo e blindagem contra regressões. Nenhum modelo dbt, cálculo de métrica ou componente de visualização é considerado completo sem suítes de testes automatizados associadas.

## 2. O Ciclo TDD em Analytics
1. **Definição de Testes (Red):** Antes da implementação do modelo, são declarados os testes de esquema (`unique`, `not_null`, `relationships`, `accepted_values`) e testes singulares de negócio em arquivos `.sql` ou `.py`.
2. **Execução Inicial:** Execução do teste comprovando a falha ou ausência do modelo.
3. **Implementação do Modelo/Código (Green):** Desenvolvimento da lógica estrita para satisfazer os testes definidos.
4. **Validação e Refatoração (Refactor):** Otimização do SQL ou código Python mantendo todos os testes verdes (`dbt test`, `pytest`).

## 3. Tipologias de Testes no Projeto
- **Testes Nativos dbt:** Validação de unicidade e nulidade em PKs/FKs e domínios categóricos via YAML.
- **Testes Customizados / Genéricos (`tests/generic/`):** Testes reutilizáveis (ex: validação de ordenação temporal `dropoff_date >= pickup_date`, faixas válidas de comissão).
- **Testes Singulares de Negócio (`tests/singular/`):** Queries assertivas que retornam linhas apenas em caso de violação de regra (ex: reservas vinculadas a parceiros inativos).
- **Testes de Aplicação Python (`pytest`):** Testes unitários para pipelines de extração, cálculos de agregação e componentes do dashboard em `dashboard/tests/`.

## 4. Planos de Teste do Projeto
- `test_plan_dbt.md`: Plano de testes de schema, integridade referencial e testes singulares dbt.
- `test_plan_queries.md`: Plano de validação estatística e coerência dos CSVs das queries do Desafio 2.
- `test_plan_dashboard.md`: Plano de testes unitários para a aplicação de dashboard do Desafio 3.
