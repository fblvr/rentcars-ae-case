Dados Disponíveis
Consulte o raw/data_dictionary.md para descrição detalhada de cada coluna, regras de negócio e
relacionamentos entre tabelas.

Arquivo | Descrição | Linhas | Desafios
raw_partners.csv | Catálogo de parceiros/locadoras com status e comissões | 22 | D4, D5
raw_sessions.csv | Sessões de navegação dos usuários na plataforma | 120.000 | D1, D2
raw_searches.csv | Buscas realizadas — origem, destino, datas e preços | 80.000 | D1, D2
raw_bookings.csv | Reservas confirmadas com parceiro, usuário e receita | 18.000 | D1, D2, D3
raw_cancellations.csv | Cancelamentos e motivos associados às reservas | 4.400 | D1, D3


Entregáveis Esperados

Ao final dos 5 dias corridos, submeta um repositório Git com:

repo-case-ae-rentcars/
├── dbt/ ← Projeto dbt completo (sources, staging, marts, testes)
├── sql/ ← queries.sql + resultados CSV das 5 queries
├── dashboard/ ← PDF / screenshots + slides de apresentação
├── governance.md ← Catálogo, SLA, PII, problemas identificados e remediações
├── stakeholders/ ← roteiro_entrevista.md + requisitos_tecnicos.md + data_contract.yaml
└── README.md ← Setup, decisões técnicas e como executar o projeto


O README.md deve conter obrigatoriamente:
• Como executar o projeto dbt do zero (pré-requisitos, profiles.yml, comandos)
• Diagrama de arquitetura do modelo de dados (ASCII aceito)
• Justificativa para as principais decisões de modelagem e materialização
• Limitações conhecidas e melhorias que implementaria com mais tempo

Nossa dica
• Um modelo dbt incremental bem documentado, com testes funcionando, e um discovery de stakeholder com data contract completo valem mais do que 5 desafios superficiais. Documente o que não implementou e por quê. 