# 3. O custo de dever

**Gatilho:** pagamento de um atrasado ou pedido de parcelamento do DAS.

## A ideia
Dívida tem dois custos: o juro (dinheiro) e a consequência (o que você perde se não pagar).

| Dívida | Custo em dinheiro | Consequência de não pagar |
| :--- | :--- | :--- |
| Água e luz | Multa e juros na próxima fatura | Corte do serviço |
| DAS do MEI | Multa de 0,33% ao dia (até 20%) + juros Selic ([Trivium](https://triviumcontabil.com.br/das-mei/)) | Com 12 meses seguidos sem pagar, o MEI perde a qualidade de segurado do INSS (auxílio-doença, salário-maternidade, aposentadoria); risco ao CNPJ |
| Acordos (cartão, Lis Itaú) | O acordo já embute juros | Quebrar o acordo faz a dívida voltar ao valor cheio |
| Mãe e Vando | Sem juros | Custo na relação; é o crédito de emergência da família |

Por isso a ordem de pagamento sugerida pelo `fechamento.py` é: água e luz, depois acordos e empréstimos com parcela, depois o resto, e o DAS por parcelamento.

## Juros compostos em uma conta
Uma dívida de R$ 1.000 a 3% ao mês vira cerca de R$ 1.426 em 12 meses (1,03 elevado a 12). O mesmo raciocínio funciona a favor quando o dinheiro está guardado rendendo.

## Com os números de vocês
- `contas_atrasadas.md` e o bloco Alertas Críticos de `planejamento.md`.
