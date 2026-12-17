# Rentcars — Apresentação Executiva de Analytics (Desafio 3)
**Período de Análise:** 01/10/2024 a 31/03/2025  
**Audiência:** Diretoria Executiva & Liderança de Negócios

---

## Slide 1: Contexto e Métricas Globais da Operação
### O Marketplace Rentcars em Números
- **Volume de Tráfego:** 116.403 sessões humanas válidas (após expurgo de 3.597 sessões de crawlers/bots).
- **Escala Transacional:** 18.004 reservas finalizadas, movimentando **R$ 26,5M em GMV** acumulado.
- **Ticket Médio Consolidado:** R$ 2.619,98 por locação concluída.
- **Eficiência Geral:** Taxa de conversão de visita em reserva de **13,95%**, com **24,05%** de cancelamento pós-reserva.

---

## Slide 2: Diagnóstico do Funil de Conversão
### Onde a Rentcars Perde Demanda?
- **Sessão ➔ Busca (Engajamento Inicial):** 48,6% dos usuários navegam além da home e realizam buscas por data/localidade.
- **Busca ➔ Reserva (O Grande Atrito):** 82,9% dos usuários que realizam buscas abandonam a jornada sem concluir a locação.
- **Dispositivo Contraintuitivo:** Usuários em **Mobile apresentam maior conversão que Desktop (14,20% vs 13,80%)**, demonstrando a maturidade do app e mobile web na jornada de locação.

---

## Slide 3: Sazonalidade e Concentração de Supply
### Faturamento Mensal e Desempenho dos Top Parceiros
- **Picos de Demanda:** Dezembro/Janeiro e Março concentram os maiores volumes de reservas e GMV, acompanhando o período de férias de verão e Carnaval na América Latina.
- **Top 10 Locadoras:** Enterprise (CL - R$ 827k), Foco (AR - R$ 733k) e EconoCar (CO - R$ 720k) lideram a receita nos últimos 90 dias.
- **Diversidade Cambial:** Forte participação de transações em BRL, USD e ARS, exigindo governança cambial estruturada para apuração contábil.

---

## Slide 4: Auditoria de Risco e Cancelamentos
### Estabilidade Operacional e Outliers Estatísticos
- **Outlier Crítico Identificado:** A locadora **Hertz (PRT0004)** apresentou taxa de cancelamento de **27,02%**, distanciando-se em **2,03σ** (Z-Score > 2.0) da média da plataforma (24,05%).
- **Motivos Primários:** Desistência voluntária do cliente, voos cancelados e divergência de preço concentram mais de 65% dos cancelamentos.
- **Cancelamentos Tardios:** 87 eventos de cancelamento foram processados com data posterior ao início da locação (`days_before_pickup < 0`), gerando passivo de reembolso e atrito operacional com as locadoras.

---

## Slide 5: Insight Contraintuitivo e Plano de Ação
### O Dado que Surpreende
- **O Mito:** Assume-se que reservas feitas com muita antecedência cancelam mais por esquecimento do cliente.
- **A Evidência:** **Reservas de última hora (< 7 dias de antecedência) têm o maior cancelamento da plataforma (25,56%)**, superando reservas com 7 a 30 dias de antecedência (23,79%).
- **Causa-Raiz:** Falta de confirmação imediata de frota pelas locadoras (`parceiro_sem_veiculo`) e pressa do usuário levando a erros de preenchimento (`erro_usuario`).

### 3 Ações Estratégicas Recomendadas
1. **Garantia de Estoque Last-Minute:** Impor SLA de confirmação instantânea de frota para reservas com retirada em até 7 dias, penalizando locadoras com alta recusa.
2. **Intervenção Comercial na Hertz:** Notificação formal e plano conjunto de redução de cancelamentos para a locadora identificada no quadrante de outlier (>2σ).
3. **Bloqueio de Scrapers Mobile:** Implementação de rate-limiting dinâmico para sessões com mais de 50 buscas em 5 minutos, protegendo a infraestrutura e a integridade do analytics.
