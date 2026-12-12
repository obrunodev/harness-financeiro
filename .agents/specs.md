# 📐 Specs — Formato dos Arquivos, Tags e Dados

Referência de convenções. Mantenha esses formatos em qualquer edição; os scripts dependem deles.

---

## Tags usadas nos valores/itens

| Tag | Significado | Onde aparece |
|---|---|---|
| `[Variável]` | Valor muda todo mês (água, luz, DAS) — conferir a fatura, nunca copiar sem checar | `contas_mensais.md` |
| `[preencher]` | Dado ausente que o usuário ainda não informou | Qualquer arquivo |
| `[Confirmar]` | Valor estimado, ainda não validado | Qualquer arquivo |
| 🛒 [Loja Shopee] | Gasto/parcela da loja — espelhado em `shopee.md` | `contas_mensais.md` |
| `(N/M)` | Parcela N de M (calculada a partir de `dados/contas.csv`) | `contas_mensais.md` |
| `[FIM]` | Última parcela (aparece na projeção; nunca deve ficar no checklist depois da virada) | Projeções |
| `[x]` / `[ ]` | Pago / pendente no checklist do mês | `contas_mensais.md` |
| `<!-- painel:NOME:inicio -->` … `<!-- painel:NOME:fim -->` | Bloco gerado por `scripts/painel.py`. Não editar à mão | README, casa, contas_mensais, planejamento, emprestimos, sonhos |

---

## Arquivos `.md`

### `contas_mensais.md`
- `## 📈 Contas de MÊS/AAAA` — sempre o mês corrente (atualizado pelo `virar_mes.py`).
- Checklist: `- [ ] **Nome** (N/M) [tags] — `R$ X` — Vence dia **DD**`. Ao pagar: `[x] *(Pago em DD/MM/AAAA)*`. O nome deve bater com `nome` em `dados/contas.csv` (sem o mês entre parênteses).
- Blocos gerados: `orcamento`, `projecao_parcelas`, `pendencias`.
- "Metadados dos Acordos": leitura rápida; a fonte é `dados/contas.csv`.
- "🏁 Contas Quitadas": histórico preenchido pelo `virar_mes.py`.

### `contas_atrasadas.md`
- "Painel de Pendências Ativas": uma linha por conta vencida, discriminada por mês, com linha `TOTAL EM ATRASO`.
- Quitou: mover para "Histórico de Contas Quitadas (Atrasos)".

### `casa.md`
- Blocos gerados: `ganhos` (de `premissas.json` + `receitas.csv`), `fluxo`, `saldos` (de `saldos.csv`), `pipeline_ari` (de `projetos_ari.csv`).

### `shopee.md`
- Mês ativo no topo (Resultado, Custos, Saques) + histórico em `<details>`. O `virar_mes.py` arquiva e abre o mês novo.
- Todo item 🛒 do checklist tem linha na tabela de custos do mês.

### `emprestimos.md`
- Uma tabela por credor com Saldo Acumulado; resumo no topo com TOTAL GERAL. Bloco gerado `plano_quitacao`.

### `planejamento.md`
- Diagnóstico narrativo (manual, reescrito todo mês), bloco `obrigacoes`, bloco `cenarios`, Alertas Críticos (só riscos reais) e Plano de Ação.
- **Proibido** recriar o checklist inteiro aqui.

### `sonhos_e_objetivos.md`
- Blocos gerados `escada` e `parcela_fantasma`; tabela manual de objetivos.

### `projecao.md` e `fechamentos/AAAA-MM.md`
- Gerados por `projecao.py` (via painel) e `fechamento.py --salvar`. Não editar.

---

## Dados (`dados/`)

Separador vírgula, decimal com **ponto** (`1840.00`), datas `AAAA-MM-DD`, meses `AAAA-MM`, UTF-8.

| Arquivo | Colunas | Observações |
|---|---|---|
| `contas.csv` | `id,nome,tipo,valor,dia,inicio,parcelas,fim,categoria,entidade,essencial,destinatario_final,obs` | `tipo`: fixa, variavel, parcelada (exige inicio+parcelas), temporaria (exige fim). `entidade`: casa, loja, ari. `essencial`: s/n |
| `categorias.csv` | `categoria,orcamento,essencial,entidade,obs` | Orçamento vazio = ainda não definido. Essenciais entram no custo essencial da reserva |
| `lancamentos/AAAA-MM.csv` | `data,descricao,valor,tipo,categoria,quem,entidade,conta,origem,id` | `valor` sempre positivo; `tipo`: saida/entrada; `id` evita duplicidade |
| `receitas.csv` | `data,fonte,valor,conta,obs` | `fonte`: chaves de `premissas.json` (bruno, ari, loja) ou outros |
| `saldos.csv` | `data,conta,titular,saldo,tipo,obs` | Um registro por conta por data; vale o mais recente. `tipo`: corrente, reserva, caixinha |
| `projetos_ari.csv` | `cliente,descricao,valor_total,status,data_prevista,valor_recebido,obs` | `status`: proposta, fechado, em andamento, recebido, perdido |
| `sazonais.csv` | `mes,descricao,valor,tipo,confirmado,obs` | `mes`: `12` (todo ano) ou `2026-12`. `tipo`: entrada, saida, lembrete |
| `dividas_plano.csv` | `credor,valor_mensal,inicio,fim,obs` | `credor` igual ao nome em `emprestimos.md` |
| `regras_categoria.csv` | `padrao,categoria,entidade` | `padrao` é regex sem diferenciar maiúsculas; vale a primeira que casar |
| `premissas.json` | `renda` (por fonte: nome, origem, tipo, conservador, base, otimista, obs), `das_regularizado`, `parcela_fantasma_desde`, `mini_reserva_meses`, `meta_reserva_meses`, `regra_alocacao`, `limite_compra_espera_48h` | |
| `estado.json` | `ultima_virada` | Mantido pelo `virar_mes.py` (trava contra virada repetida) |
