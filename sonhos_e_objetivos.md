# 🎯 Sonhos & Objetivos Financeiros

Este arquivo registra as metas da família e responde a três perguntas: **quando** começar a guardar ou investir, **quanto** e **onde**. A resposta não é uma data, é um degrau: cada degrau só começa quando o anterior fecha.

---

<!-- painel:escada:inicio -->
## 🪜 Escada do Dinheiro: degrau atual 0 · Apagar incêndios

> [!NOTE]
> Gerado por `scripts/painel.py`. Cada degrau só começa quando o anterior fecha. As regras de cada degrau estão logo abaixo deste bloco.

| Degrau | Condição para subir | Situação |
| :--- | :--- | :---: |
| 0 · Apagar incêndios | Nenhuma conta em atraso | ⬜ R$ 1.876,63 em atraso |
| 0 · Apagar incêndios | DAS do MEI regularizado ou parcelado | ⬜ marque das_regularizado em dados/premissas.json |
| 1 · Mini-reserva | Mini-reserva de 1 mês de custo essencial (R$ 4.840,05) | ⬜ R$ 400,00 guardados |
| 2 · Dívidas com plano | Plano de quitação definido para cada credor | ⬜ Mãe: sem plano, Vando: sem plano |
| 3 · Reserva completa | Reserva de 6 meses de custo essencial (R$ 29.040,30) | ⬜ R$ 400,00 de R$ 29.040,30 |
| 4 · Objetivos e longo prazo | Caixinhas por objetivo e investimento de longo prazo | ⬜ |

Custo essencial mensal usado nas metas: **R$ 4.840,05** (parcial: falta orçar Mercado, Pets, Farmácia e saúde, Ethan).
<!-- painel:escada:fim -->

### O que fazer em cada degrau

| Degrau | O que fazer | Onde fica o dinheiro | Por quê |
| :--- | :--- | :--- | :--- |
| **0 · Apagar incêndios** | Pagar os atrasados (água e luz primeiro) e parcelar o DAS do MEI | Conta corrente, só para as contas do mês | Multa e juros correm todo dia; água e luz têm risco de corte; o MEI sem pagar perde a cobertura do INSS |
| **1 · Mini-reserva** | Juntar 1 mês de custo essencial | Liquidez diária rendendo 100% do CDI ou mais (Tesouro Selic, CDB de liquidez diária ou caixinha do banco), numa conta separada | Para o próximo imprevisto não virar mais um empréstimo da Mãe |
| **2 · Dívidas com plano** | Combinar um valor mensal com a Mãe e com o Vando e cumprir | Pagamento fixo no dia do salário (`dados/dividas_plano.csv`) | Não têm juros, mas têm custo na relação e hoje são o crédito de emergência da família |
| **3 · Reserva completa** | Chegar a 6 meses de custo essencial | O mesmo lugar da mini-reserva | Duas das três rendas da casa são variáveis; colchão maior compensa isso |
| **4 · Objetivos e longo prazo** | Uma caixinha por objetivo e, depois de estudar, investimento de longo prazo | Até 2 anos: pós-fixado. Acima de 2 anos: prefixado ou IPCA+. Aposentadoria e estudos do Ethan: Tesouro IPCA+ | O prazo do investimento acompanha o prazo do objetivo |

> [!NOTE]
> Contexto em 10/11/2026: Selic em 13,75% ao ano (Copom de 04/11/2026) e inflação esperada de 5,2% para 2026 pelo Focus ([Nomad](https://www.nomadglobal.com/portal/analises/analise-do-copom-novembro-de-2026)). Com juros nesse nível, a reserva não precisa de risco para render acima da inflação. Este arquivo organiza critérios para vocês decidirem; não é recomendação de investimento.

---

<!-- painel:parcela_fantasma:inicio -->
## 👻 Parcela Fantasma

> [!NOTE]
> Gerado por `scripts/painel.py`. Quando uma parcela termina, o mesmo valor continua saindo no mesmo dia, só que para a reserva (ou para o degrau atual).

| A partir de | Parcela que terminou | Valor liberado | Aporte automático acumulado |
| :--- | :--- | :---: | :---: |
| Dez/26 | Acordo Shopee | `R$ 300,00` | `R$ 300,00` |
| Dez/26 | Carlos Empréstimo 2 | `R$ 765,00` | `R$ 1.065,00` |
| Dez/26 | Carlos Empréstimo 3 | `R$ 765,00` | `R$ 1.830,00` |
| Jan/27 | Filamentos Carol | `R$ 91,30` | `R$ 1.921,30` |
| Jan/27 | Impressora Eliana | `R$ 338,58` | `R$ 2.259,88` |
| Mar/27 | Empréstimo Mãe | `R$ 140,00` | `R$ 2.399,88` |
| Mar/27 | Notebook Ari | `R$ 556,86` | `R$ 2.956,74` |
| Jun/27 | Acordo Cartão Ariadne | `R$ 100,00` | `R$ 3.056,74` |
| Jul/27 | Acordo Lis Itaú Ariadne | `R$ 56,63` | `R$ 3.113,37` |
| Out/27 | Impressora 2 + Impressora Térmica Eliana | `R$ 600,00` | `R$ 3.713,37` |

Neste mês (Dez/26) o aporte da parcela fantasma é de **R$ 1.830,00**.
<!-- painel:parcela_fantasma:fim -->

---

## 🚦 Status Atual dos Objetivos

| Categoria | Objetivo | Valor Estimado | Progresso Atual | Onde está guardado | Status / Próximo Passo |
| :---: | :--- | :---: | :---: | :--- | :--- |
| **Médio** | 🛡️ Reserva de Emergência | 6 meses de custo essencial (ver escada acima) | `R$ 400,00` | Cofrinho Itaú [Confirmar] | Primeiro a mini-reserva (degrau 1). Conferir quanto o Cofrinho rende em relação ao CDI |
| **Médio** | 🚗 Compra de Carro | `Não definido` | `R$ 0,00` (0%) | - | Antes de definir o valor: comparar o custo total de ter carro com os ~R$ 2.000/mês de transporte atuais ([educacao/06-uber-ou-carro.md](educacao/06-uber-ou-carro.md)) |
| **Curto** | 🎮 Nintendo Switch Lite | `R$ 1.200,00` | `R$ 0,00` (0%) | - | Degrau 4: caixinha própria, comprar à vista |
| **Curto** | 🎮 PlayStation 5 | `R$ 3.800,00` | `R$ 0,00` (0%) | - | Degrau 4: depois do Switch, caixinha própria |

---

## 📈 Estratégia de Alocação da Sobra

1. **Parcela fantasma (sempre, automática):** cada parcela que termina continua saindo no mesmo dia, para o degrau atual. O orçamento não muda e o dinheiro não se dissolve no dia a dia.
2. **Sobra real do fechamento** (`python scripts/fechamento.py`), conforme o degrau:
   * **Degrau 0:** 100% para atrasados e DAS.
   * **Degrau 1:** 100% para a mini-reserva.
   * **Degrau 2 em diante:** 50% dívidas familiares, 30% reserva, 20% caixinhas dos sonhos (regra em `dados/premissas.json`).
3. **Lucro da loja:** fica no caixa da loja até cobrir as parcelas da loja do mês seguinte. O que passar disso vira pró-labore para a casa e segue a regra acima.
4. **Só vale sobra real:** a distribuição usa o que de fato sobrou no fechamento (saldo das contas e lançamentos), nunca a sobra estimada.

---

## ⚙️ Regras de Operação (Instruções para a IA)
1. **Aportes:** quando o usuário guardar dinheiro para um objetivo, atualize o "Progresso Atual" acima e registre o saldo da conta em `dados/saldos.csv` (`python scripts/lancar.py saldo "<conta>" <valor> --tipo reserva`).
2. **Metas atingidas:** mude o status para `Quitado` ao chegar a 100% e mova para um histórico de conquistas no fim do arquivo.
3. **Pedidos de compra:** antes de responder "posso comprar X?", siga a skill do conselheiro em `.agents/skills.md` (orçamento da categoria, degrau atual e espera de 48 horas acima do limite em `dados/premissas.json`).
4. **Degrau:** o bloco da escada é gerado. Se o usuário regularizar o DAS, marque `"das_regularizado": true` em `dados/premissas.json` e rode `python scripts/painel.py`.
