# 7. Separar casa e loja

**Gatilho:** primeiro fechamento com saques da loja registrados.

## A ideia
Quando o dinheiro da loja e o da casa se misturam, ninguém sabe se a loja dá lucro. Em 2026 o harness tinha três números diferentes para a loja: R$ 1.300 no `casa.md`, R$ 2.000 na conta de cabeça, e só um saque registrado (julho).

Três conceitos:
- **Faturamento:** o que a Shopee repassa.
- **Lucro:** faturamento menos todos os custos (filamento, embalagem, anúncios, Uber Envios, parcelas da impressora, parte da energia).
- **Pró-labore:** o valor fixo que a loja paga para a casa. O resto fica na loja como **capital de giro** (para comprar filamento e pagar as parcelas do mês seguinte) e, quando sobrar, vai para o degrau atual da escada.

## Como o harness ajuda
- Saques: `python scripts/lancar.py receita loja <valor>` + tabela de saques do `shopee.md`.
- Custos sem boleto: `python scripts/lancar.py gasto <valor> "<descrição>" --loja`.
- `python scripts/fechamento.py`: seção "Resultado da loja".

## Perguntas para o casal
1. Quais produtos vendem mais e quais dão mais lucro por hora de impressão?
2. Qual pró-labore a loja aguenta pagar todo mês, mesmo num mês fraco?
