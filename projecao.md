# 🔭 Projeção de Caixa: Dez/26 a Nov/27

> [!NOTE]
> Arquivo gerado por `scripts/projecao.py` (roda junto com `scripts/painel.py`). Não edite à mão.
> Fontes: `dados/contas.csv`, `dados/categorias.csv`, `dados/premissas.json`, `dados/sazonais.csv` e `dados/dividas_plano.csv`.
> **Ainda não inclui:** Mercado, Pets, Farmácia e saúde, Ethan. Enquanto essas categorias não tiverem orçamento, a sobra abaixo é o que sobra **antes** delas.

## Resumo

- Parcelas: R$ 1.883,37 em Dez/26 e R$ 0,00 em Nov/27.
- Os compromissos conhecidos cabem no salário do Bruno a partir de **Jan/27** (margem de R$ 36,56). Daí em diante, a renda da Ari e da loja fica livre.
- Parcela fantasma: se cada parcela que termina continuar sendo paga para a reserva, em Nov/27 isso soma **R$ 3.713,37 por mês** de aporte automático.

## Mês a mês

| Mês | Parcelas | Compromissos | Sobra conservador | Sobra base | Sobra otimista | Margem do salário do Bruno | O que muda |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| Dez/26 | R$ 1.883,37 | R$ 8.893,32 | R$ 2.906,68 | R$ 4.106,68 | R$ 4.606,68 | - R$ 393,32 ⚠️ | sai Carlos Empréstimo 2 (-R$ 765,00); sai Acordo Shopee (-R$ 300,00); começa Impressora 2 + Impressora Térmica Eliana (+R$ 600,00); sai Carlos Empréstimo 3 (-R$ 765,00); 13º salário do Bruno [preencher]; Natal e presentes [preencher] |
| Jan/27 | R$ 1.453,49 | R$ 8.463,44 | R$ 3.336,56 | R$ 4.536,56 | R$ 5.036,56 | R$ 36,56 | sai Filamentos Carol (-R$ 91,30); sai Impressora Eliana (-R$ 338,58); Material escolar e uniforme do Ethan [preencher] |
| Fev/27 | R$ 1.453,49 | R$ 8.463,44 | R$ 3.336,56 | R$ 4.536,56 | R$ 5.036,56 | R$ 36,56 | - |
| Mar/27 | R$ 756,63 | R$ 7.766,58 | R$ 4.033,42 | R$ 5.233,42 | R$ 5.733,42 | R$ 733,42 | sai Empréstimo Mãe (-R$ 140,00); sai Notebook Ari (-R$ 556,86) |
| Abr/27 | R$ 756,63 | R$ 7.766,58 | R$ 4.033,42 | R$ 5.233,42 | R$ 5.733,42 | R$ 733,42 | lembrete: Imposto de renda (declaração) |
| Mai/27 | R$ 756,63 | R$ 7.766,58 | R$ 4.033,42 | R$ 5.233,42 | R$ 5.733,42 | R$ 733,42 | lembrete: DASN-SIMEI (declaração anual do MEI) |
| Jun/27 | R$ 656,63 | R$ 7.666,58 | R$ 4.133,42 | R$ 5.333,42 | R$ 5.833,42 | R$ 833,42 | sai Acordo Cartão Ariadne (-R$ 100,00) |
| Jul/27 | R$ 600,00 | R$ 7.609,95 | R$ 4.190,05 | R$ 5.390,05 | R$ 5.890,05 | R$ 890,05 | sai Acordo Lis Itaú Ariadne (-R$ 56,63) |
| Ago/27 | R$ 600,00 | R$ 7.609,95 | R$ 4.190,05 | R$ 5.390,05 | R$ 5.890,05 | R$ 890,05 | - |
| Set/27 | R$ 600,00 | R$ 7.609,95 | R$ 4.190,05 | R$ 5.390,05 | R$ 5.890,05 | R$ 890,05 | - |
| Out/27 | R$ 0,00 | R$ 7.009,95 | R$ 4.790,05 | R$ 5.990,05 | R$ 6.490,05 | R$ 1.490,05 | sai Impressora 2 + Impressora Térmica Eliana (-R$ 600,00) |
| Nov/27 | R$ 0,00 | R$ 7.009,95 | R$ 4.790,05 | R$ 5.990,05 | R$ 6.490,05 | R$ 1.490,05 | - |

Compromissos = contas fixas + contas variáveis estimadas + parcelas + orçamento do dia a dia definido. Sobra = renda do cenário + entradas sazonais − saídas sazonais − compromissos. Margem do salário do Bruno = salário − compromissos (negativa = as contas dependem de renda variável).

## Dívidas familiares

| Credor | Saldo hoje | Previsão de quitação |
| :--- | ---: | :--- |
| Mãe | R$ 7.874,90 | Sem previsão: falta um plano em `dados/dividas_plano.csv` |
| Vando | R$ 9.790,00 | Sem previsão: falta um plano em `dados/dividas_plano.csv` |

