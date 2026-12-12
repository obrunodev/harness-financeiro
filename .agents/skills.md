# 🛠️ Skills — Procedimentos Passo a Passo

Procedimentos para as tarefas mais comuns. Sempre que um pedido do usuário se encaixar em um deles, siga o passo a passo (o "porquê" de cada regra está em `rules.md`). Todo comando abaixo pode ser `python3` ou `python`/`py` (Windows).

Depois de **qualquer** edição: `python scripts/painel.py` (se o comando usado já não rodou) e `python scripts/audit.py`.

---

## Registrar um pagamento de conta

1. Marcar `[x]` e anotar a data no checklist de `contas_mensais.md`: `*(Pago em DD/MM/AAAA)*`.
2. Se o valor pago era estimado (`[Confirmar]`): trocar pelo valor real e tirar a tag.
3. Se for 🛒 (loja): lançar o custo na tabela do mês em `shopee.md` e recalcular o resultado da loja.
4. Se for amortização de dívida pessoal (Mãe/Vando): registrar a saída em `emprestimos.md` (tabela do credor + resumo do topo).
5. `python scripts/painel.py` e `python scripts/audit.py`.

## Registrar um gasto do dia a dia

Quando o usuário contar um gasto que não é boleto (almoço, Uber, mercado, ração, farmácia...):
```bash
python scripts/lancar.py gasto 35,90 "Almoço em Vinhedo" --categoria "Almoço Bruno" --quem Bruno
python scripts/lancar.py gasto 7 "Uber Moto envio" --categoria "Envios da loja" --loja
python scripts/lancar.py gasto 412,30 "Mercado Covabra"      # sem --categoria, usa dados/regras_categoria.csv
```
Datas passadas: `--data AAAA-MM-DD`. Categorias disponíveis: `python scripts/lancar.py categorias`.

## Importar um extrato bancário

1. Rodar primeiro em simulação: `python scripts/importar_extrato.py <arquivo> --conta "Itaú Bruno" --quem Bruno --dry-run`.
2. Fatura de cartão (gasto positivo): acrescentar `--cartao`.
3. Se as colunas não forem reconhecidas, informar `--col-data`, `--col-desc`, `--col-valor`.
4. Importar sem `--dry-run`. Repetições são ignoradas automaticamente.
5. Revisar os "A classificar": ajustar a categoria no CSV do mês ou criar uma regra em `dados/regras_categoria.csv` (regex, categoria, entidade).
6. Entradas (salário, projetos, saques) também vão para `dados/receitas.csv` (próxima skill).

## Registrar uma receita (dinheiro que entrou)

```bash
python scripts/lancar.py receita bruno 8500 --conta "Itaú Bruno"
python scripts/lancar.py receita ari 1800 --obs "Projeto cozinha Silva"
python scripts/lancar.py receita loja 650 --conta "Conta Ariadne"     # e registrar o saque no shopee.md
```

## Registrar saldo de conta

```bash
python scripts/lancar.py saldo "Itaú conta corrente" 2100
python scripts/lancar.py saldo "Cofrinho Itaú" 450 --tipo reserva
```
Fazer no fechamento do mês para todas as contas. Contas `reserva` contam para a escada.

## Atualizar a renda planejada

Quando o usuário disser que a renda esperada mudou (aumento, novo emprego, média da loja diferente): editar `dados/premissas.json` (`conservador`, `base`, `otimista` da fonte) e rodar `python scripts/painel.py`. Não editar a tabela de ganhos do `casa.md` (é gerada).

## Registrar um projeto da Ari

```bash
python scripts/lancar.py projeto "Cliente Silva" 3500 --status fechado --previsto 2026-12-05 --descricao "Cozinha planejada"
```
Status: `proposta`, `fechado`, `em andamento`, `recebido`, `perdido`. Quando receber, atualizar `valor_recebido`/`status` no CSV e lançar a receita.

## Registrar uma conta atrasada manualmente

1. Adicionar linha em `contas_atrasadas.md` → "Painel de Pendências Ativas" (Conta, Vencimento, Valor com `[Confirmar]` se estimado, Status) e recalcular o TOTAL.
2. Se a conta ainda estiver no checklist do mês, anotar *"movida para contas_atrasadas.md"* e desmarcar dela o valor (ou removê-la do mês).
3. Se houver risco crítico (corte de água/luz, quebra de acordo, promessa com prazo), registrar em "Alertas Críticos" de `planejamento.md`.
4. `python scripts/painel.py` e `python scripts/audit.py`.

## Adicionar uma nova conta recorrente

1. Perguntar: valor, dia de vencimento, se é fixa ou variável, se é essencial, se é da casa, da loja ou da Ari.
2. Adicionar linha em `dados/contas.csv` (`tipo` = `fixa` ou `variavel`).
3. Adicionar ao checklist de `contas_mensais.md` (seção 1).
4. Meses anteriores não pagos: cada um como linha própria em `contas_atrasadas.md`.

## Adicionar uma nova conta parcelada / acordo

1. Coletar: valor da parcela, dia, mês da 1ª parcela, número de parcelas (regra 3).
2. Adicionar em `dados/contas.csv` (`tipo=parcelada`, `inicio=AAAA-MM`, `parcelas=N`; destinatário final se houver).
3. Se ela já está ativa no mês corrente, adicionar ao checklist (seção 2) com o `(N/M)` calculado. Se começa no mês seguinte, o `virar_mes.py` a inclui sozinho.
4. `python scripts/painel.py` (a projeção de parcelas e a de caixa se atualizam).

## Fechamento do mês {#fechamento}

1. Pedir ao usuário os saldos finais de cada conta e registrar (`lancar.py saldo`).
2. Garantir que os gastos do mês foram lançados (extratos importados) e classificados.
3. `python scripts/fechamento.py --salvar` → gera `fechamentos/AAAA-MM.md` com realizado x orçado, entradas, resultado da loja, **sobra real** e a distribuição sugerida pelo degrau.
4. Apresentar ao casal a sobra real e a distribuição. A decisão final é deles.

## Virar o mês {#virar-o-mes}

1. Fazer o fechamento (skill acima).
2. Simular: `python scripts/virar_mes.py --dry-run`.
3. Para cada conta listada como não paga, confirmar com o usuário: se foi paga, marcar `[x]` antes de aplicar. As que continuarem sem `[x]` vão para `contas_atrasadas.md`.
4. Aplicar: `python scripts/virar_mes.py`. Ele calcula as parcelas do novo mês, tira as quitadas, inclui acordos novos, arquiva a loja e roda o painel.
5. Perguntar o valor das faturas variáveis do novo mês (água, energia, DAS) e atualizar.
6. Reescrever o diagnóstico, os alertas e o plano de ação de `planejamento.md` para o novo mês (texto, não só números) e atualizar o cabeçalho de mês de lá.
7. `python scripts/audit.py` até `STATUS: SUCESSO INTEGRAL`.

## Auditoria de divergências {#auditoria}

`python scripts/audit.py` verifica: espelhos da fonte única, consistência interna das tabelas, cabeçalhos de mês, CSV de `dados/`, parcelas do checklist contra `dados/contas.csv`, contas encerradas ainda no checklist, itens 🛒 no `shopee.md`, blocos gerados desatualizados e tags `[preencher]`/`[Confirmar]`. Corrija a causa raiz e rode de novo.

## Registrar um empréstimo/dívida pessoal nova

1. Linha na tabela do credor em `emprestimos.md` (Data, Descrição, Tipo, Valor, Saldo Acumulado) e resumo do topo atualizado.
2. Promessa de pagamento com prazo → prioridade em `planejamento.md`.
3. `python scripts/painel.py`.

## Combinar um plano de quitação

Quando o casal combinar um valor mensal com um credor: adicionar linha em `dados/dividas_plano.csv` (credor, valor_mensal, inicio, fim opcional). Se for um boleto/transferência mensal fixa, cadastrar também em `dados/contas.csv` e no checklist. Rodar o painel: a previsão de quitação aparece em `emprestimos.md` e na projeção.

## Conselheiro: "posso comprar X?" {#conselheiro}

1. Ver o degrau atual (README ou `sonhos_e_objetivos.md`). Abaixo do degrau 4, compras não essenciais competem com atrasados e reserva: diga isso com o número.
2. Ver o orçamento da categoria no mês (`contas_mensais.md` → Orçamento do Dia a Dia).
3. Se o valor passa de `limite_compra_espera_48h` (`dados/premissas.json`), sugerir esperar 48 horas e, se ainda quiserem, juntar numa caixinha em vez de parcelar.
4. Nunca proibir: mostrar o efeito (ex.: "isso adia a mini-reserva em X semanas") e deixar a decisão com eles.

## Ensinar (trilha de aprendizado) {#ensinar}

Quando um gatilho de `educacao/README.md` acontecer, apresentar a lição correspondente em poucas linhas, com os números atuais do harness, e perguntar se querem aprofundar. Marcar a lição como vista na tabela de `educacao/README.md`.
