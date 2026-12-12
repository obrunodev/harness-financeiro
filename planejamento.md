# 🧠 Planejamento & Conselho Financeiro

Este arquivo serve como um guia estratégico e analítico para ajudar na organização financeira da casa. Ele detalha o diagnóstico atual de fluxo de caixa, projeta cenários de recebimento e estabelece prioridades claras de pagamento para sairmos do sufoco.

---

## 🔍 Diagnóstico de Caixa Atual (Dezembro/2026)

> [!NOTE]
> **Virada de Mês (Dezembro/2026) — Marco de Virada de Chave! 🎉**
> * **Todos os empréstimos do Carlos estão 100% QUITADOS:** Carlos 1, Carlos 2 (`9/10` e `10/10`) e Carlos 3 (`4/5` e `5/5` de 15/12) totalmente encerrados!
> * **Acordo Shopee (`3/3`) 100% QUITADO:** encerrado em novembro.
> * **Novo parcelamento da loja e impacto no salário do Bruno:** mesmo com o upgrade do **Google AI Pro** (`R$ 100,00` → **`R$ 999,90`**, `+ R$ 899,90/mês`) e a nova parcela de **Impressora 2 + Impressora Térmica Eliana `1/10`** (`R$ 600,00/mês` até Set/27), as contas mensais não-variáveis caíram para **`R$ 5.504,27`** (antes `R$ 5.834,37`) graças aos `R$ 1.830,00/mês` liberados. Somando variáveis (`R$ 632,05`) e o dia a dia orçado (`R$ 2.757,00`), os compromissos conhecidos de dezembro ficam em **`R$ 8.893,32`** (`R$ 393,32` acima do salário do Bruno, mas voltam a caber no salário já em Janeiro/2027). Em dezembro, **Aluguel**, **Google AI Pro**, **Van Escolar Ethan** e **Academia Ariadne** (`R$ 3.249,90`) já estão pagos!
> * **Dia 20/12 — atenção dupla nos equipamentos da loja:** encerram **Impressora Eliana `12/12` (pagar para a Carol!)** (`R$ 338,58`) e **Filamentos Carol** (`R$ 91,30`), liberando **`R$ 429,88/mês`** em Jan/2027, e começa **Impressora 2 + Impressora Térmica Eliana `1/10`** (`R$ 600,00`, pagar para a Eliana).
>
> 💳 **Saldos Reais em Conta:** A atualizar com a posição atual de Dezembro/2026 (`python scripts/lancar.py saldo`; último registro em `dados/saldos.csv`: `R$ 1.248,67` em 10/11/2026).

<!-- painel:obrigacoes:inicio -->
### Resumo das Obrigações em Dezembro/2026:
1. **Contas Atrasadas (backlog):** `R$ 1.876,63`
   * DAS (MEI) - Atrasados (desde 08/2025): `R$ 1.100,00` *(vencimento [Vários])*
   * DAS (MEI) - Julho/2026: `R$ 80,00` *(vencimento 20/07/2026)*
   * DAS (MEI) - Setembro/2026: `R$ 80,00` *(vencimento 20/09/2026)*
   * DAS (MEI) - Outubro/2026: `R$ 80,00` *(vencimento 20/10/2026)*
   * Acordo Lis Itaú Ariadne (3/11): `R$ 56,63` *(vencimento 22/10/2026)*
   * DAS (MEI) - Novembro/2026: `R$ 80,00` *(vencimento 20/11/2026)*
   * Energia CPFL (Novembro/2026): `R$ 400,00` [Confirmar] *(vencimento 24/11/2026)*
2. **Contas Correntes do Mês:** `R$ 8.893,32`
   * Despesas Fixas e Parceladas não-variáveis: `R$ 5.504,27`
   * Contas variáveis estimadas (água, energia, DAS): `R$ 632,05`
   * Orçamento do dia a dia definido (transporte, almoços e envios da loja): `R$ 2.757,00`
3. **Total Necessário para Cobrir o Mês e Limpar Atrasos:** **`R$ 10.769,95`** (ainda sem Mercado, Pets, Farmácia e saúde, Ethan)
<!-- painel:obrigacoes:fim -->

---

<!-- painel:cenarios:inicio -->
## 📅 Projeção de Cenários de Recebimento

> [!NOTE]
> Gerado por `scripts/painel.py`. A projeção mês a mês está em [projecao.md](projecao.md).

| Cenário | Renda do mês | Compromissos | Sobra antes do custo de vida | Depois de zerar os atrasados |
| :--- | :---: | :---: | :---: | :---: |
| Conservador | `R$ 11.800,00` | `R$ 8.893,32` | `R$ 2.906,68` | `R$ 1.030,05` |
| Base | `R$ 13.000,00` | `R$ 8.893,32` | `R$ 4.106,68` | `R$ 2.230,05` |
| Otimista | `R$ 13.500,00` | `R$ 8.893,32` | `R$ 4.606,68` | `R$ 2.730,05` |
| Só o salário do Bruno | `R$ 8.500,00` | `R$ 8.893,32` | `- R$ 393,32` | `- R$ 2.269,95` |

Parcelas da loja neste mês: R$ 1.029,88 (Impressora Eliana, Impressora 2 + Impressora Térmica Eliana, Filamentos Carol). Devem sair do caixa da loja.
<!-- painel:cenarios:fim -->

---

## ⚡ Alertas Críticos & Foco Imediato (Dezembro/2026)

Em vez de duplicar o checklist diário (que você acompanha diretamente em [contas_mensais.md](contas_mensais.md)), este painel monitora apenas os **riscos reais** e pontos de atenção:

| Alerta / Conta | Valor | Risco / Por que é crítico |
| :--- | :---: | :--- |
| ⚡ **CPFL (Energia) - Novembro/2026** | `R$ 400,00` [Confirmar] | **Risco de Corte / Atraso:** Fatura vencida em `24/11` pendente de quitação (além da de dezembro em `24/12`). Prioridade #1 imediata! |
| 🚨 **Impressora Eliana (12/12) `[FIM]`** | `R$ 338,58` | **TROCA DE DESTINATÁRIO (20/12):** Última parcela — o pagamento **DEVE ser feito para a CAROL** (e NÃO para a Eliana). |
| 🧾 **DAS MEI (em aberto desde 08/2025)** | `R$ 1.420,00` [Confirmar] | **Perda de cobertura do INSS e risco ao CNPJ:** `R$ 1.100,00` (desde 08/25) + Jul/Set/Out/Nov (`R$ 320,00`). Parcelar no Portal do Simples Nacional. |

---

## 📈 Plano de Ação Estratégico

1. **Prioridade Imediata (Energia CPFL + Bloco Essencial de Dezembro):**
   * Quitar **Energia CPFL (Novembro)** assim que confirmar o valor exato para eliminar qualquer risco de corte.
   * Cobrir o bloco essencial restante de dezembro (**Aluguel**, **Google AI Pro**, **Van Escolar Ethan** e **Academia Ariadne** já pagos!): **Água DAE Dezembro** (`R$ 150,00` [Confirmar]), **Internet** (`R$ 100,00`) e **Acordo Cartão Ariadne `5/10`** (`R$ 100,00`).
2. **Dia 20/12 — Equipamentos da Loja Shopee (`R$ 1.029,88` no dia 20):**
   * Pagar **Impressora Eliana `12/12` para a CAROL** (`R$ 338,58`), **Filamentos Carol** (`R$ 91,30`) — ambos encerrando agora — e a 1ª parcela de **Impressora 2 + Impressora Térmica Eliana `1/10`** (`R$ 600,00`, até Set/27). A partir de Janeiro/2027, as parcelas da loja caem para `R$ 600,00/mês` (devem sair prioritariamente do caixa da loja) e os compromissos conhecidos voltam a caber no salário do Bruno.
3. **Regularização do MEI e Degrau 0 → Degrau 1 (`sonhos_e_objetivos.md`):**
   * Conferir o débito automático do **Acordo Lis Itaú `3/11`** (`R$ 56,63`) e pedir o parcelamento dos `R$ 1.420,00` de DAS MEI no Portal do Simples Nacional (conferindo a entrega da DASN-SIMEI). Depois, marcar `"das_regularizado": true` em `dados/premissas.json`.
   * Zerando os atrasados e regularizando o DAS, a família sai do **Degrau 0** para o **Degrau 1 (Mini-reserva)** e pode ativar a **parcela fantasma** (`R$ 1.830,00/mês` já liberados em dezembro) para montar a reserva sem sufoco.
4. **Atualizar saldos, receitas e custo de vida real:**
   * Registrar saldos atuais (`python scripts/lancar.py saldo`), receitas recebidas em dezembro (`python scripts/lancar.py receita`) e gastos do dia a dia (`python scripts/lancar.py gasto` ou `importar_extrato.py`) para definir orçamento real de Mercado, Pets, Farmácia e Ethan.
