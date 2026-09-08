# Roteiro de Entrevista com Stakeholder — Área de Revenue & Pricing

## 1. Contexto e Dados da Sessão
- **Stakeholder Entrevistada:** Lorena Mendes (Head de Revenue & Pricing)
- **Entrevistador:** Analytics Engineer Lead
- **Área Funcional:** Revenue, Pricing & Marketplace Monetization
- **Objetivo da Entrevista:** Mapear os fluxos operacionais e analíticos atuais (As-Is), identificar gargalos de dados e atritos de mensuração, formalizar definições semânticas de métricas financeiras e estruturar os requisitos para novos Data Marts e Contratos de Dados (To-Be).
- **Duração da Sessão:** 45 minutos.

---

## 2. Roteiro Estruturado de Perguntas e Respostas Simuladas

### Bloco 1: Objetivos e Contexto Estratégico da Área (10 min)

#### P1. Quais são as metas e OKRs prioritários da área de Revenue & Pricing para este trimestre?
- **Intenção Técnica do AE:** Identificar quais métricas exercem impacto direto nos bônus e decisões do time para priorizar a granularidade e a velocidade de entrega dos modelos no dbt.
- **Resposta Simulada (Head de Revenue):**  
  *"Nosso foco central está dividido em três alavancas: primeiro, maximizar o GMV líquido nas locações domésticas no Brasil e consolidar a expansão na América Latina (especialmente Argentina e Colômbia); segundo, reduzir a perda de margem por cancelamentos em reservas de última hora; e terceiro, auditar a aderência e rentabilidade efetiva dos parceiros categorizados como Gold e Bronze, garantindo que as taxas de comissão negociadas reflitam a taxa de conversão do parceiro no balcão."*
- **Perguntas de Follow-up:**  
  1. Com que periodicidade essas metas são avaliadas hoje pela diretoria executiva?  
  2. Há metas diferenciadas por moeda transacional ou todas são consolidadas em BRL/USD?

---

#### P2. Como a sua área define e mensura o conceito de "Receita" na prática diária?
- **Intenção Técnica do AE:** Detectar divergências semânticas conceituais entre Receita Bruta (GMV total acordado no voucher), Receita Confirmada (status confirmed/completed), Receita Líquida (após reembolsos) e Take Rate (fatia de comissão retida pela Rentcars).
- **Resposta Simulada (Head de Revenue):**  
  *"Aqui está nossa maior dor com o time de Finanças! Para Revenue, olhamos primariamente para a **Receita Bruta Confirmada**: todo voucher emitido com status confirmado ou completado (`total_amount`). Afinal, foi a demanda gerada pelo marketplace. Já a Controladoria nos cobra a **Receita Líquida de Reembolsos**, abatendo qualquer estorno concedido ao cliente após cancelamento. Para piorar, a diretoria de Produto nos pergunta sobre o **GMV Total**, que inclui reservas que ainda estão com status pendente de pagamento. Precisamos que o DW mostre essas três visões de forma clara para ninguém chegar na reunião com números diferentes."*
- **Perguntas de Follow-up:**  
  1. Os reembolsos de cancelamento devem ser atribuídos à data original da reserva ou à data do evento de cancelamento?  
  2. As diárias extras pagas diretamente no balcão da locadora entram nessa conta ou apenas o voucher transacionado na Rentcars?

---

### Bloco 2: KPIs, Definições e Métricas Críticas (15 min)

#### P3. Quais são os 5 principais indicadores que você e seus analistas acompanham semanalmente?
- **Intenção Técnica do AE:** Selecionar as métricas mandatórias que devem ser formalizadas com testes automatizados e SLAs rígidos no Data Contract.
- **Resposta Simulada (Head de Revenue):**  
  *"Acompanhamos religiosamente:  
  1. **Volume e GMV de Reservas Confirmadas:** segmentado por país e moeda;  
  2. **Taxa de Cancelamento por Parceiro:** identificando quem está furando a entrega de carros;  
  3. **Ticket Médio por Categoria de Veículo:** monitorando o mix entre economy e SUVs;  
  4. **Take Rate Efetivo (Comissão):** percentual médio retido frente ao negociado contratualmente;  
  5. **Conversão de Busca para Reserva (Search-to-Book):** para saber se nossos preços estão competitivos na vitrine."*
- **Perguntas de Follow-up:**  
  1. Existe alguma tolerância para nulos no ticket médio em reservas pendentes?  
  2. Como vocês agrupam as categorias de veículos em relatórios executivos?

---

#### P4. Quando você analisa a "Taxa de Cancelamento", qual é a fórmula e base de cálculo exata que você utiliza?
- **Intenção Técnica do AE:** Formalizar a álgebra da métrica e desarmar conflitos com a área de Operações/Atendimento.
- **Resposta Simulada (Head de Revenue):**  
  *"Para nós de Revenue, calculamos: `Total de Cancelamentos / (Reservas Confirmadas + Reservas Canceladas)`. Desconsideramos reservas `pending` ou `no_show` porque elas têm dinâmicas comerciais à parte. Porém, o time de Operações divide os cancelamentos pelo total absoluto de linhas geradas no banco, o que dilui a taxa e faz parecer que o cancelamento é menor do que a realidade percebida pelo cliente."*
- **Perguntas de Follow-up:**  
  1. Se um cliente cancelar e refizer a reserva na sequência (rebooking), isso deve contar como 1 cancelamento ou neutralizar?  
  2. Como vocês tratam cancelamentos com antecedência negativa (após o horário do pickup)?

---

#### P5. Como a área opera e consolida o faturamento em múltiplas moedas (BRL, USD, ARS, CLP, COP)?
- **Intenção Técnica do AE:** Identificar se o modelo dimensional precisa de suporte a taxas de conversão de câmbio históricas (FX rates) ou se visualizações por moeda segregada atendem a demanda atual.
- **Resposta Simulada (Head de Revenue):**  
  *"Hoje sofremos muito porque os analistas baixam os números e aplicam um câmbio médio estático no Excel para tentar somar tudo em BRL ou USD. Na Argentina (ARS), com a desvalorização cambial, isso distorce completamente nosso faturamento real. No estado ideal, queremos poder visualizar os relatórios tanto na **moeda de origem da transação** quanto em uma **moeda padrão convertida pelo câmbio do dia da reserva**."*
- **Perguntas de Follow-up:**  
  1. O câmbio oficial de fechamento mensal do Banco Central é aceito como referência ou deve ser uma API de câmbio comercial diária?

---

### Bloco 3: Dores Operacionais e Acesso a Dados (10 min)

#### P6. Qual é o fluxo atual para vocês obterem esses dados hoje?
- **Intenção Técnica do AE:** Mapear os gargalos operacionais e o tempo desperdiçado em processos manuais (As-Is).
- **Resposta Simulada (Head de Revenue):**  
  *"Toda segunda-feira de manhã um dos meus analistas sêniores gasta 4 horas abrindo tickets ou rodando scripts manuais no banco relacional para extrair CSVs brutos de reservas e cancelamentos. Depois, ele passa mais 3 horas cruzando VLOOKUP no Excel com a lista de parceiros e limpando registros duplicados. O relatório para a diretoria só fica pronto na terça à tarde. É um desperdício imenso de capacidade técnica."*
- **Perguntas de Follow-up:**  
  1. Quantas versões dessa planilha existem circulando entre as áreas hoje?  
  2. Já houve decisões de precificação tomadas com base em planilhas desatualizadas?

---

#### P7. Qual é a sua maior desconfiança ou frustração técnica com a base de dados atual?
- **Intenção Técnica do AE:** Identificar anomalias de integridade que corroeram a confiança dos stakeholders e que os dbt tests devem mitigar.
- **Resposta Simulada (Head de Revenue):**  
  *"Tenho duas grandes frustrações: primeira, a quantidade absurda de bots e robôs que inflam o volume de tráfego, fazendo parecer que nossa conversão despencou quando na verdade foi um scraper fazendo 50 buscas em 5 minutos; segunda, descobrir que estamos com reservas ativas vinculadas a parceiros que deveriam estar inativos no sistema, ou reservas com valores negativos que quebram as médias de ticket."*
- **Perguntas de Follow-up:**  
  1. Se expurgarmos 100% dos bots identificados, seu time aceita uma reindexação histórica na taxa de conversão?  
  2. Os parceiros inativos com reservas ativas geram cobrança de comissão no final do mês?

---

### Bloco 4: Necessidades Futuras e Arquitetura Desejada (10 min)

#### P8. Se você tivesse um Data Warehouse moderno e curado, quais novas análises sua área priorizaria?
- **Intenção Técnica do AE:** Mapear requisitos de negócio para a criação de novos Marts analíticos especializados (Gold layer).
- **Resposta Simulada (Head de Revenue):**  
  *"Gostaria imediatamente de uma **Matriz de Rentabilidade Real por Parceiro**, que mostre: volume de reservas, GMV bruto, comissão retida, taxa de cancelamento e valor de reembolso gerado. Hoje não sabemos com clareza se o parceiro X nos dá lucro ou se os custos operacionais de reembolso anulam a comissão recebida. Também precisamos de um **alerta automatizado de outliers de cancelamento**, para suspender anúncios de locadoras que cancelam mais que 2 desvios-padrão da média do mercado."*
- **Perguntas de Follow-up:**  
  1. Qual o intervalo mínimo de reservas para que uma locadora seja considerada elegível ao cálculo estatístico de outlier?  
  2. A rentabilidade por parceiro precisa ser segmentada por categoria de carro?

---

#### P9. Quem mais na empresa consome ou audita esses mesmos números de receita e reservas?
- **Intenção Técnica do AE:** Identificar a malha de governança multi-stakeholder e potenciais impactos de quebra de contrato.
- **Resposta Simulada (Head de Revenue):**  
  *"Finanças/Controladoria consome para faturamento de comissões e DRE; Produto/Growth consome para medir a eficácia das campanhas e funil de conversão; e o time de Operações/Atendimento usa para negociar SLAs com as locadoras. Se a engenharia alterar a lógica de deduplicação ou o nome de uma coluna sem nos avisar, todos esses times travam ao mesmo tempo."*
- **Perguntas de Follow-up:**  
  1. Existe hoje algum fórum formal de governança para aprovação de mudanças em métricas?

---

#### P10. Se a Engenharia de Analytics garantir que os dados estejam disponíveis e auditados diariamente às 08:00 (D-1), como vocês gostariam de consumi-los?
- **Intenção Técnica do AE:** Definir a camada de entrega (Semantic Layer, BI, SQL self-service ou contratos de dados).
- **Resposta Simulada (Head de Revenue):**  
  *"Queremos dois canais: um **Dashboard Executivo interativo** com filtros por país, moeda e parceiro para consulta rápida em reuniões; e tabelas analíticas (`marts`) bem documentadas e estáveis no Data Warehouse para que nossos analistas possam rodar SQL próprio com total confiança, sabendo que as chaves primárias são únicas e que os cancelamentos já estão consolidados."*
- **Perguntas de Follow-up:**  
  1. Se houver um atraso na carga de ingestão da madrugada, qual o horário limite tolerável antes de emitirmos um alerta de incidente?

---

## 3. Síntese dos Requisitos Coletados

| Eixo Analítico | Demanda do Stakeholder | Resolução Técnica do Analytics Engineer |
|---|---|---|
| **Definição de Receita** | Coexistência de Receita Bruta, Receita Líquida e GMV. | Implementação de métricas segregadas e explícitas no mart `fct_bookings` e documentadas no Data Contract. |
| **Deduplicação de Cancelamentos** | Eliminar risco de duplicação em reservas com múltiplos cancelamentos. | Criação de camada intermediária `int_bookings_with_cancellations` com agregação 1:0..1. |
| **Higienização de Tráfego** | Expurgo obrigatório de robôs e scrapers do cálculo de conversão. | Filtro centralizado `is_bot = FALSE` nos modelos dimensionais e marts analíticos. |
| **Automação de D-1** | Eliminar o processo manual de 7 horas semanais em planilhas Excel. | Pipeline dbt incremental automatizado rodando diariamente via DuckDB/Airflow com SLA D-1 (08:00). |
| **Rentabilidade de Parceiros** | Mapear margem real abatendo reembolsos e comissões. | Especificação do modelo dimensional `mart_partner_profitability`. |
