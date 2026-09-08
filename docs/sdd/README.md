# Spec-Driven Development (SDD) — Rentcars Analytics Engineering

## 1. Visão Geral e Princípios
O Spec-Driven Development (SDD) é a metodologia norteadora deste projeto. Nenhum modelo SQL, macro de engenharia ou script em Python é implementado no repositório sem que sua especificação técnica correspondente tenha sido previamente documentada, revisada e homologada nesta pasta.

## 2. O Ciclo de Desenvolvimento SDD
1. **Especificação (Spec):** Redação da especificação técnica detalhando objetivos de negócio, granularidade, schemas de entrada e saída e regras de transformação.
2. **Revisão Crítica:** Análise de bordas, riscos de fan-out, tratamento de PII e invariantes de integridade (utilizando skills `review-engineer`, `dbt-spec`, `sql-spec`).
3. **Aprovação:** Alinhamento dos critérios de aceitação e definição estrita do Definition of Done.
4. **Implementação:** Construção das camadas e código derivada diretamente da especificação aprovada.

## 3. Estrutura Padrão de um Documento de Spec
Todo arquivo em `docs/sdd/` deve conter:
- **Título e Contexto:** Propósito e pilar de negócio atendido.
- **Inputs (Origens):** Tabelas/arquivos de entrada, granularidade e colunas utilizadas.
- **Outputs (Destinos):** Tabela/modelo gerado, chave primária (PK), granularidade e colunas finais.
- **Regras de Transformação:** Regras de negócio, normalizações categóricas, filtros defensivos (`is_bot`, dados de teste).
- **Tratamento de Edge Cases e Invariantes:** Multi-moeda, deduplicação de cancelamentos, datas invertidas, nulos esperados.
- **Governança de Dados:** Tags de PII, restrições de acesso e contratos de dados.

## 4. Relação de Specs do Projeto
- `staging_spec.md`: Especificação da camada de limpeza e tipagem dos 5 datasets raw.
- `marts_spec.md`: Especificação do modelo Star Schema (Dimensões e Fatos).
- `queries_spec.md`: Especificação técnica das queries analíticas do Desafio 2.
- `dashboard_spec.md`: Especificação de arquitetura e visualizações do Desafio 3.
- `governance_spec.md`: Especificação da auditoria de qualidade e governança do Desafio 4.
