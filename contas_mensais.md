# 📅 Contas Mensais

Este arquivo é usado para acompanhar o pagamento das contas recorrentes e parceladas de cada mês.

---

## 📈 Contas de Dezembro/2026

Substitua `[ ]` por `[x]` à medida que as contas forem pagas. Os metadados de cada conta (valor, dia, início e número de parcelas) ficam em `dados/contas.csv`.

> [!TIP]
> Transporte, almoços, mercado e outros gastos do dia a dia **não são boletos**: eles ficam no orçamento abaixo e são acompanhados pelos lançamentos (`python scripts/lancar.py gasto ...`).

### 🔄 1. Despesas Fixas / Recorrentes (Contínuas)
- [x] **Academia Ariadne** — `R$ 160,00` — Vence dia **03** *(Pago — confirmado em 11/12/2026)*
- [x] **Van Escolar Ethan** — `R$ 250,00` — Vence dia **05** *(Pago — confirmado em 11/12/2026)*
- [x] **Aluguel** — `R$ 1.840,00` — Vence dia **10** *(Pago — confirmado em 05/12/2026)*
- [ ] **Internet** — `R$ 100,00` — Vence dia **10**
- [ ] **Água DAE (Dezembro/2026)** [Variável] — `R$ 150,00` [Confirmar] — Vence dia **10** *(Vencimento dia 10 confirmado pelo usuário)*
- [ ] **Guardinha (Dezembro/2026)** — `R$ 40,00` — Vence dia **16**
- [ ] **DAS (MEI) - Dezembro/2026** [Variável] — `R$ 82,05` [Confirmar] — Vence dia **20** *(valor 2026; depende da atividade do MEI)*
- [ ] **Energia CPFL (Dezembro/2026)** [Variável] — `R$ 400,00` [Confirmar] — Vence dia **24**
- [ ] **Vivo Ariadne** — `R$ 71,00` — Vence dia **[preencher]**
- [x] **Google AI Pro** — `R$ 999,90` — Vence dia **[preencher]** *(Plano atualizado de R$ 100,00 para R$ 999,90; Pago — confirmado em 05/12/2026)*
- [ ] **Academia Bruno** — `R$ 160,00` — Vence dia **[preencher]**

### ⏳ 2. Despesas Parceladas / Temporárias (Com Fim Definido)
- [ ] **Acordo Cartão Ariadne** (5/10) — `R$ 100,00` — Vence dia **10**
- [ ] **Impressora Eliana** (12/12) 🛒 [Loja Shopee] — `R$ 338,58` — Vence dia **20** *(🚨 ÚLTIMA PARCELA: pagar para a **Carol**, NÃO para a Eliana!)*
- [ ] **Impressora 2 + Impressora Térmica Eliana** (1/10) 🛒 [Loja Shopee] — `R$ 600,00` — Vence dia **20**
- [ ] **Filamentos Carol** 🛒 [Loja Shopee] — `R$ 91,30` — Vence dia **20** *(Última parcela prevista)*
- [ ] **Acordo Lis Itaú Ariadne** (5/11) — `R$ 56,63` — Vence dia **22** *(Parcelas 2/11 e 4/11 quitadas; confirmar 3/11)*
- [ ] **Notebook Ari** (8/10) — `R$ 556,86` — Vence dia **25**
- [ ] **Empréstimo Mãe** (4/6) — `R$ 140,00` — Vence dia **[preencher]**

---

<!-- painel:orcamento:inicio -->
## 🧾 Orçamento do Dia a Dia (Dezembro/2026)

> [!NOTE]
> Gastos que não são boleto. Orçamento em `dados/categorias.csv`; o lançado vem de `dados/lancamentos/2026-12.csv`. Bloco gerado por `scripts/painel.py`.

| Categoria | Orçamento | Lançado no mês | Uso | Observação |
| :--- | :---: | :---: | :---: | :--- |
| Transporte Bruno | `R$ 1.127,00` | `R$ 0,00` | 0% | Uber até Vinhedo seg e qua: seg 50 + 70, qua 70 + 70 = R$ 260/semana x 4,33 |
| Transporte Ari | `R$ 780,00` | `R$ 0,00` | 0% | Uber até o The One ter, qui e sex: 6 viagens/semana de R$ 20 a 40 (média 30) x 4,33. Faixa R$ 520 a 1.040 [Confirmar] |
| Almoço Bruno | `R$ 260,00` | `R$ 0,00` | 0% | R$ 30 por dia x 2 dias por semana |
| Almoço Ari | `R$ 300,00` | `R$ 0,00` | 0% | [Confirmar] 3 dias/semana (~13 dias/mês); R$ 300 equivale a ~R$ 23 por dia |
| Mercado | `[preencher]` | `R$ 0,00` | - | [preencher] orçamento mensal |
| Pets | `[preencher]` | `R$ 0,00` | - | [preencher] ração, areia e veterinário (Max, Negão e Chloe) |
| Farmácia e saúde | `[preencher]` | `R$ 0,00` | - | [preencher] |
| Ethan | `[preencher]` | `R$ 0,00` | - | [preencher] escola, roupas e passeios (a van já está nas contas) |
| Envios da loja | `R$ 290,00` | `R$ 0,00` | 0% | Uber Moto seg a sáb: ~R$ 7 a 20 nos dias úteis e R$ 15 a 19 no sábado (~R$ 67/semana x 4,33). Faixa R$ 217 a 516 [Confirmar]. Custo da loja, pago hoje pelo caixa da casa |
| **TOTAL DIA A DIA** | **`R$ 2.757,00`** | **`R$ 0,00`** | 0% | - |
<!-- painel:orcamento:fim -->

---

<!-- painel:projecao_parcelas:inicio -->
## 📅 Projeção de Parcelas e Datas de Término

> [!NOTE]
> Gerada por `scripts/painel.py` a partir de `dados/contas.csv` (início e número de parcelas de cada acordo). ✅ = marcada como paga no checklist do mês.

| Mês / Ano | Filamentos Carol (até Dez/26) | Impressora Eliana (até Dez/26) | Empréstimo Mãe (até Fev/27) | Notebook Ari (até Fev/27) | Acordo Cartão Ariadne (até Mai/27) | Acordo Lis Itaú Ariadne (até Jun/27) | Impressora 2 + Impressora Térmica Eliana (até Set/27) | Total Parcelas |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Dez/26** | `R$ 91,30` [FIM] | (12/12) `R$ 338,58` [FIM] [Carol] | (4/6) `R$ 140,00` | (8/10) `R$ 556,86` | (5/10) `R$ 100,00` | (5/11) `R$ 56,63` | (1/10) `R$ 600,00` | **`R$ 1.883,37`** |
| **Jan/27** | - | - | (5/6) `R$ 140,00` | (9/10) `R$ 556,86` | (6/10) `R$ 100,00` | (6/11) `R$ 56,63` | (2/10) `R$ 600,00` | **`R$ 1.453,49`** |
| **Fev/27** | - | - | (6/6) `R$ 140,00` [FIM] | (10/10) `R$ 556,86` [FIM] | (7/10) `R$ 100,00` | (7/11) `R$ 56,63` | (3/10) `R$ 600,00` | **`R$ 1.453,49`** |
| **Mar/27** | - | - | - | - | (8/10) `R$ 100,00` | (8/11) `R$ 56,63` | (4/10) `R$ 600,00` | **`R$ 756,63`** |
| **Abr/27** | - | - | - | - | (9/10) `R$ 100,00` | (9/11) `R$ 56,63` | (5/10) `R$ 600,00` | **`R$ 756,63`** |
| **Mai/27** | - | - | - | - | (10/10) `R$ 100,00` [FIM] | (10/11) `R$ 56,63` | (6/10) `R$ 600,00` | **`R$ 756,63`** |
| **Jun/27** | - | - | - | - | - | (11/11) `R$ 56,63` [FIM] | (7/10) `R$ 600,00` | **`R$ 656,63`** |
| **Jul/27** | - | - | - | - | - | - | (8/10) `R$ 600,00` | **`R$ 600,00`** |
| **Ago/27** | - | - | - | - | - | - | (9/10) `R$ 600,00` | **`R$ 600,00`** |
| **Set/27** | - | - | - | - | - | - | (10/10) `R$ 600,00` [FIM] | **`R$ 600,00`** |
<!-- painel:projecao_parcelas:fim -->

<details>
<summary>Histórico da projeção antiga (Jul/26 a Fev/27, com datas de pagamento)</summary>

| Mês / Ano | Carlos 1 (Até Ago/26) | Carlos 2 (Até Nov/26) | Carlos 3 (Até Dez/26) | Notebook Ari (Até Fev/27) | Impressora (Até Dez/26) | Filamentos Carol (Até Dez/26) | Shopee (Até Nov/26) | Total Parcelas |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Jul/26** | (9/10) `R$ 765,00` | (6/10) `R$ 765,00` | - | (3/10) `R$ 556,86` | (7/12) `R$ 338,58` | `R$ 123,64` | - | **`R$ 2.549,08`** |
| **Ago/26** | (10/10) `R$ 765,00` [FIM] | (7/10) `R$ 765,00` [ATRASO, PAGO 05/09] | (1/5) `R$ 765,00` [PAGO no prazo] | (4/10) `R$ 556,86` [ATRASO, PAGO 05/09] | (8/12) `R$ 338,58` [ATRASO, PAGO 05/09] | `R$ 91,30` | - | **`R$ 3.281,74`** |
| **Set/26** | - | (8/10) `R$ 765,00` [PAGO 05/09] | (2/5) `R$ 765,00` [PAGO 05/09] | (5/10) `R$ 556,86` [PAGO 05/09] | (9/12) `R$ 338,58` [PAGO 19/09] | `R$ 91,30` [PAGO 19/09] | (1/3) `R$ 300,00` [PAGO] | **`R$ 2.816,74`** |
| **Out/26** | - | (9/10) `R$ 765,00` [PAGO] | (3/5) `R$ 765,00` [PAGO] | (6/10) `R$ 556,86` [PAGO 20/10] | (10/12) `R$ 338,58` [PAGO 06/10] | `R$ 91,30` [PAGO 06/10] | (2/3) `R$ 300,00` [PAGO] | **`R$ 2.816,74`** |
| **Nov/26** | - | (10/10) `R$ 765,00` [PAGO][FIM] | (4/5) `R$ 765,00` [PAGO] | (7/10) `R$ 556,86` [PAGO] | (11/12) `R$ 338,58` [PAGO] | `R$ 91,30` [PAGO] | (3/3) `R$ 300,00` [PAGO][FIM] | **`R$ 2.816,74`** |
| **Dez/26** | - | - | (5/5) `R$ 765,00` [PAGO][FIM] | (8/10) `R$ 556,86` | (12/12) `R$ 338,58` [Carol][FIM] | `R$ 91,30` [FIM] | - | **`R$ 1.751,74`** |
| **Jan/27** | - | - | - | (9/10) `R$ 556,86` | - | - | - | **`R$ 556,86`** |
| **Fev/27** | - | - | - | (10/10) `R$ 556,86` [FIM] | - | - | - | **`R$ 556,86`** |

</details>

---

<!-- painel:pendencias:inicio -->
## 🔍 Informações Gerais & Pendências

> [!WARNING]
> Existem informações ausentes ou variáveis que precisam de atenção:
> * **Água DAE (Dezembro/2026)**: valor estimado, conferir na fatura (`[Confirmar]`).
> * **DAS (MEI) - Dezembro/2026**: valor estimado, conferir na fatura (`[Confirmar]`).
> * **Energia CPFL (Dezembro/2026)**: valor estimado, conferir na fatura (`[Confirmar]`).
> * **Vivo Ariadne**: dado ausente (`[preencher]`).
> * **Google AI Pro**: dado ausente (`[preencher]`).
> * **Academia Bruno**: dado ausente (`[preencher]`).
> * **Empréstimo Mãe**: dado ausente (`[preencher]`).
> * **Mercado**: categoria essencial sem orçamento em `dados/categorias.csv` (`[preencher]`).
> * **Pets**: categoria essencial sem orçamento em `dados/categorias.csv` (`[preencher]`).
> * **Farmácia e saúde**: categoria essencial sem orçamento em `dados/categorias.csv` (`[preencher]`).
> * **Ethan**: categoria essencial sem orçamento em `dados/categorias.csv` (`[preencher]`).
<!-- painel:pendencias:fim -->

---

## 📌 Metadados dos Acordos e Regras Fixas
> [!NOTE]
> A fonte oficial dos metadados é `dados/contas.csv` (início, número de parcelas, término, destinatário final). A lista abaixo é só para leitura rápida.

* **Impressora 3D (Loja Shopee):** Na última parcela (**12/12** em Dez/2026), o pagamento deve ser feito para a **Carol**, e não para a Eliana.
* **Impressora 2 + Impressora Térmica Eliana (Loja Shopee):** 10 parcelas de R$ 600,00 (Dez/2026 a Set/2027).
* **Carlos Empréstimo 2:** 10 parcelas de R$ 765,00 — **`[FIM]` 100% QUITADO** (todas as 10 parcelas pagas).
* **Carlos Empréstimo 3:** 5 parcelas de R$ 765,00 — **`[FIM]` 100% QUITADO** (todas as 5 parcelas pagas, incluindo 5/5 de 15/12/2026).
* **Notebook Ariadne:** 10 parcelas de R$ 556,86 (Término previsto em Fev/2027).
* **Acordo Shopee:** 3 parcelas de R$ 300,00 — **`[FIM]` 100% QUITADO** em Nov/2026.
* **Acordo Lis Itaú Ariadne:** 11 parcelas de R$ 56,63 ("Crediario Autom", término previsto em Jun/2027). Parcelas 2/11 (Set) e 4/11 (Nov) quitadas; confirmar 3/11 (Out).
* **Acordo Cartão Crédito Ariadne:** 10 parcelas de R$ 100,00 (Término previsto em Mai/2027).
* **Empréstimo Mãe:** 6 parcelas de R$ 140,00 (Término previsto em Fev/2027). Parcela 3/6 paga em Nov/2026; restam **3 parcelas** (4/6 a 6/6).

---

## 🏁 Contas Quitadas

Contas que chegaram ao fim saem do checklist e do total na virada do mês (o `scripts/virar_mes.py` registra aqui).

| Conta | Última parcela | Valor da parcela | Observação |
| :--- | :---: | :---: | :--- |
| Carlos Empréstimo 1 | Ago/26 | `R$ 765,00` | Quitado (10/10) |
| Acordo Shopee | Nov/26 | `R$ 300,00` | Quitado (3/3) em Nov/2026 |
| Carlos Empréstimo 2 | Nov/26 | `R$ 765,00` | Quitado (10/10) em Nov/2026 |
| Carlos Empréstimo 3 | Dez/26 | `R$ 765,00` | Quitado (5/5 — 15/12 paga antecipadamente; confirmado em 05/12/2026) |
