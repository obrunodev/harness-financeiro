# 🚨 Contas em Atraso

Este arquivo serve como um banco de dados e controle de fluxo para todas as despesas (fixas ou parceladas) que já passaram da data de vencimento e ainda não foram quitadas.

---

## 📊 Painel de Pendências Ativas

| Conta / Descrição | Data Vencimento | Valor original | Status / Observações |
| :--- | :---: | :---: | :--- |
| **DAS (MEI) - Atrasados (desde 08/2025)** | [Vários] | `R$ 1.100,00` | Estimado (11 parcelas de R$ 100,00 com juros/multas) |
| **DAS (MEI) - Julho/2026** | 20/07/2026 | `R$ 80,00` | Pendente de pagamento |
| **DAS (MEI) - Setembro/2026** | 20/09/2026 | `R$ 80,00` | Pendente de pagamento |
| **DAS (MEI) - Outubro/2026** | 20/10/2026 | `R$ 80,00` | Pendente de pagamento |
| **Acordo Lis Itaú Ariadne (3/11)** | 22/10/2026 | `R$ 56,63` | Pendente de confirmação (débito aut.) |
| **DAS (MEI) - Novembro/2026** | 20/11/2026 | `R$ 80,00` | Pendente de pagamento |
| **Energia CPFL (Novembro/2026)** | 24/11/2026 | `R$ 400,00` [Confirmar] | Pendente de confirmação/pagamento |
| **TOTAL EM ATRASO** | - | **`R$ 1.876,63`** | - |

---

## ✅ Histórico de Contas Quitadas (Atrasos)

| Conta / Descrição | Data Vencimento | Valor Pago | Data de Pagamento / Observações |
| :--- | :---: | :---: | :--- |
| **Energia CPFL (Outubro/2026)** | 24/10/2026 | `R$ 400,00` [Confirmar] | Quitado (confirmado em 05/12/2026) |
| **Água DAE (Outubro/2026)** | 10/10/2026 | `R$ 150,00` [Confirmar] | Quitado (confirmado em 05/12/2026 — DAE em dia) |
| **Academia Bruno (Setembro/2026)** | [Setembro] | `R$ 160,00` | Pago (informado em 10/11/2026; confirmado em 05/12/2026) |
| **Carlos Empréstimo 2 (9/10)** | 30/10/2026 | `R$ 765,00` | Pago (informado em 10/11/2026; Carlos 100% quitado em 05/12/2026) |
| **Energia CPFL (Setembro/2026)** | 24/09/2026 | `R$ 400,00` [Confirmar] | Pago em 20/10/2026 |
| **Acordo Lis Itaú Ariadne (2/11)** | 22/09/2026 | `R$ 58,20` | Débito automático "Crediario Autom 02/11" em 06/10/2026 (orig. R$ 56,63 + juros) |
| **Energia CPFL (Julho/2026)** | 24/07/2026 | `R$ 478,14` | Pago em 25/08/2026 |
| **DAE (Água) - Julho/2026** | 09/07/2026 | `R$ 144,91` | Pago em Setembro/2026 |
| **DAE (Água) - Agosto/2026** | 09/08/2026 | `R$ 150,00` | Pago em Setembro/2026 |
| **DAE (Água) - Setembro/2026** | 09/09/2026 | `R$ 150,00` | Pago em Setembro/2026 |
| **Guardinha - Agosto/2026** | 16/08/2026 | `R$ 40,00` | Pago em Setembro/2026 |
| **Guardinha - Setembro/2026** | 16/09/2026 | `R$ 40,00` | Pago em Setembro/2026 |

---

## ⚙️ Regras de Operação (Instruções para a IA)
1. **Lançamento de Atraso:** Quando um mês virar ou uma conta vencer no [contas_mensais.md](contas_mensais.md) e não estiver marcada como paga, ela deve ser transferida para este arquivo.
2. **Baixa de Pagamento:** Assim que uma conta em atraso for quitada, mova a linha para o histórico de quitadas ao final deste arquivo, recalcule o TOTAL EM ATRASO e rode `python scripts/painel.py` (o README e o planejamento se atualizam sozinhos).
3. **Virada automática:** o `scripts/virar_mes.py` move para cá, sozinho, toda conta do checklist que não estiver marcada como paga no fim do mês.
