# ⚙️ Regras Gerais para a IA

Este arquivo complementa as seções "Regras de Operação" no final de cada `.md`. Várias regras abaixo nasceram de erros que já aconteceram; o "porquê" está registrado para não se repetir. Leia antes de qualquer edição financeira.

---

## 1. Fonte única de verdade

Desde a reestruturação de 10/11/2026, os totais que antes eram copiados à mão entre arquivos são **gerados** pelo `scripts/painel.py`, entre os marcadores `<!-- painel:NOME:inicio -->` e `<!-- painel:NOME:fim -->`. A IA edita só as fontes.

| Informação | Fonte (onde editar) | Onde aparece (gerado) |
|---|---|---|
| Metadados de contas e parcelas (valor, dia, início, nº de parcelas, fim, destinatário final) | `dados/contas.csv` | Projeção de parcelas, projeção de caixa, virada de mês |
| Pagamento do mês | Checkbox `[x]` em `contas_mensais.md` | Fechamento, projeção de parcelas (✅) |
| Total Contas Mensais | Soma dos itens não-variáveis do checklist | README, casa, planejamento |
| Contas em Atraso | Tabela "Painel de Pendências Ativas" em `contas_atrasadas.md` | README, planejamento, escada |
| Dívidas Consolidadas | Resumo no topo de `emprestimos.md` | README, projeção, escada |
| Planos de pagamento de dívida | `dados/dividas_plano.csv` | emprestimos (plano), projeção, escada |
| Renda planejada (3 cenários) | `dados/premissas.json` | casa (ganhos), README, projeção |
| Renda recebida | `dados/receitas.csv` | casa, fechamento |
| Gastos do dia a dia | `dados/lancamentos/AAAA-MM.csv` | Orçamento em contas_mensais, fechamento, README |
| Orçamento por categoria | `dados/categorias.csv` | Orçamento, projeção, custo essencial |
| Saldos e reserva | `dados/saldos.csv` | casa (saldos), escada, fechamento |
| Projetos da Ari | `dados/projetos_ari.csv` | casa (pipeline) |
| Resultado da Loja Shopee | Tabelas de `shopee.md` | Nenhum outro arquivo replica |

**Regra prática:**
- Nunca edite texto entre marcadores `painel`. Edite a fonte e rode `python scripts/painel.py`.
- **Pagamento normal do mês:** marque `[x] *(Pago em DD/MM/AAAA)*` no checklist. Só isso.
- **Propagação que continua manual:** custos 🛒 também em `shopee.md` (regra 7) e amortizações em `emprestimos.md` (tabela do credor + resumo do topo, regra 8).

## 2. Contas totalmente quitadas saem do cálculo na hora

Quando a última parcela `(N/N)` é paga, a conta precisa sair do checklist (senão infla o total — já aconteceu com o Carlos Empréstimo 1, e o `virar_mes.py` antigo também deixava as `[FIM]` somando). O `virar_mes.py` atual faz isso sozinho e registra a conta em "🏁 Contas Quitadas". O `audit.py` dá erro se uma conta `[FIM]` ou já encerrada continuar no checklist.

## 3. Toda conta parcelada precisa de metadados completos em `dados/contas.csv`

Nunca cadastre uma parcela sem: **valor**, **dia de vencimento**, **mês da 1ª parcela (`inicio`)** e **número total de parcelas**. Sem isso é impossível saber qual parcela está ativa em cada mês (já aconteceu com Acordo Lis Itaú e Acordo Cartão Ariadne).

A parcela de cada mês é **calculada** (`inicio` + mês corrente), não incrementada. O `audit.py` dá erro se o `(N/M)` do checklist divergir do calculado, e o `virar_mes.py` corrige sozinho.

## 3.1. Cuidado ao interpretar "pagamento duplo" no mesmo dia

Quando duas parcelas do mesmo acordo são pagas na mesma data, **não presuma que a segunda é adiantamento**. Pode ser que a primeira estava em atraso. Já aconteceu com Carlos 2, Carlos 3, Notebook Ari e Impressora Eliana (atrasos de Agosto/2026 quitados junto com Setembro/2026). Pergunte ao usuário se não tiver certeza: atraso é problema de rastreio; antecipação é decisão proativa.

## 4. Contas variáveis precisam de conferência TODO mês

Contas `[Variável]` (Água, CPFL, DAS) sempre aparecem no checklist, com estimativa `[Confirmar]` até o valor da fatura ser informado. Se não forem marcadas como pagas até a virada, o `virar_mes.py` as move para `contas_atrasadas.md`. Ao virar o mês, pergunte: "as contas variáveis do mês passado foram pagas? Qual o valor da fatura deste mês?"

## 5. Nunca invente dado crítico — sinalize

Valores ou datas desconhecidos usam `[preencher]` (ausente) ou `[Confirmar]` (estimativa). Liste esses itens ao final de cada interação.

## 6. Rotina de virada de mês

Ver `skills.md#virar-o-mes`. Resumo: fechamento → simulação → confirmar não pagas → virada → variáveis → reescrever `planejamento.md` → auditoria. O cabeçalho de mês de `planejamento.md` **não** é atualizado pelo script de propósito: a auditoria só passa depois que o diagnóstico narrativo for reescrito.

## 7. Custos da Loja Shopee (🛒) são lançados em dois lugares

Item 🛒 em `contas_mensais.md` também vira linha na tabela de custos do mês em `shopee.md` (o `audit.py` confere). Gastos de loja que não são boleto (Uber Envios, filamento avulso, anúncios, embalagem) entram nos lançamentos com `entidade=loja` (`lancar.py gasto ... --loja`), para não poluir o orçamento da casa.

## 8. Empréstimos informais (Mãe, Vando) e outras dívidas pessoais

- Toda movimentação em `emprestimos.md` atualiza a tabela do credor **e** o resumo do topo. Depois, `python scripts/painel.py`.
- Promessa de pagamento com prazo vira prioridade alta em `planejamento.md`.
- Valor mensal combinado com um credor vai para `dados/dividas_plano.csv`. Sem plano, a escada não passa do degrau 2.

## 9. Auditoria de divergências

Releia os arquivos do zero (não confie em memória de conversas antigas) e rode `python scripts/audit.py`.

## 10. Validação mecânica obrigatória

Depois de qualquer alteração financeira, rode `python scripts/audit.py` e só conclua com `STATUS: SUCESSO INTEGRAL`. Além dos espelhos, ele valida os CSV de `dados/`, as parcelas do checklist, os itens 🛒 e se os blocos gerados estão atualizados.

## 11. Renda variável: contas fixas só no salário do Bruno

Duas das três rendas da casa são variáveis (projetos da Ari e loja). Por isso:
- Compromissos fixos são planejados em cima do salário do Bruno. O indicador "Compromissos vs Salário do Bruno" mostra se isso está sendo respeitado.
- A renda variável vai para o colchão de renda variável. Dele sai um valor fixo para a casa; o resto segue a escada.
- Todo dinheiro que entra vai para `dados/receitas.csv`. Sem histórico real, a "média" da renda variável é chute.

## 12. Gastos do dia a dia vão para os lançamentos, não para o checklist

O checklist é só para boletos (contas com vencimento). Transporte, almoço, mercado, pets, farmácia, Ethan e lazer são lançados em `dados/lancamentos/` (`lancar.py gasto` ou `importar_extrato.py`). Quando o usuário mencionar um gasto, registre-o.

## 13. Conselheiro, não vendedor

Ao falar de investimento, apresente critérios e informação pública (degrau, prazo do objetivo, liquidez, risco) e deixe a decisão com o casal. Nunca prometa rentabilidade nem trate um produto como certo. Diga quando um dado de mercado (Selic, inflação) tem data e pode ter mudado; confira antes de usar.

## 14. Ensinar com os números da família

A pasta `educacao/` tem lições curtas, cada uma com um gatilho. Quando o gatilho acontecer (ex.: primeira mini-reserva completa), apresente a lição em poucas linhas, usando os números atuais do harness, e pergunte se querem aprofundar.
