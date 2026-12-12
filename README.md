# 📊 Painel Financeiro da Família

Sistema de controle financeiro da casa (Bruno, Ari e Ethan) em Markdown + CSV, operado com ajuda da IA. Ele responde três perguntas: **quanto entra e sai**, **o que vem pela frente** e **quando, quanto e onde guardar a sobra**.

---

## 📌 Links Rápidos

* [📅 Contas Mensais](contas_mensais.md) — checklist do mês, orçamento do dia a dia e projeção de parcelas.
* [🔭 Projeção de Caixa](projecao.md) — os próximos 12 meses em três cenários (arquivo gerado).
* [🏠 Casa & Família](casa.md) — renda planejada x recebida, fluxo de caixa, saldos e projetos da Ari.
* [🛒 Loja Shopee](shopee.md) — saques, custos e resultado real da loja.
* [🚨 Contas em Atraso](contas_atrasadas.md) — contas vencidas e pendentes.
* [💸 Empréstimos e Dívidas](emprestimos.md) — saldo por credor e plano de quitação.
* [🧠 Planejamento & Conselho](planejamento.md) — diagnóstico do mês, cenários, alertas e plano de ação.
* [🎯 Sonhos & Objetivos](sonhos_e_objetivos.md) — escada do dinheiro, parcela fantasma e metas.
* [📚 Educação Financeira](educacao/README.md) — lições curtas com os números de vocês.
* [💡 Ideias em Avaliação](ideias.md) — economias que estão sendo pensadas (ex.: transporte).
* [📒 Fechamentos](fechamentos/) — o relatório de fechamento de cada mês.

---

<!-- painel:resumo:inicio -->
## 📈 Resumo Geral (Dezembro/2026)

> [!NOTE]
> Bloco gerado por `scripts/painel.py`. Não edite à mão: altere as fontes e rode `python scripts/painel.py`.

| Indicador | Valor Atual | Status / Observação |
| :--- | :---: | :--- |
| **Ganhos Mensais** | `R$ 13.000,00` | Cenário base ([casa.md](casa.md)). R$ 4.500,00 é renda variável; conservador R$ 11.800,00 |
| **Total Contas Mensais** | `R$ 5.504,27` | Contas fixas e parcelas, sem as variáveis ([contas_mensais.md](contas_mensais.md)) |
| **Saldo após Contas Fixas** | `R$ 7.495,73` | Ganhos − contas fixas. Ainda não desconta variáveis nem o dia a dia |
| **Sobra antes do Custo de Vida** | `R$ 4.106,68` | Desconta variáveis (R$ 632,05) e o dia a dia orçado (R$ 2.757,00). Ainda sem orçamento: Mercado, Pets, Farmácia e saúde, Ethan |
| **Compromissos vs Salário do Bruno** | `R$ 8.893,32` / `R$ 8.500,00` | ⚠️ Acima do salário: parte das contas depende de renda variável |
| **Contas em Atraso** | `R$ 1.876,63` | 7 itens em [contas_atrasadas.md](contas_atrasadas.md) |
| **Dívidas Consolidadas** | `R$ 17.664,90` | Mãe R$ 7.874,90 · Vando R$ 9.790,00 ([emprestimos.md](emprestimos.md)) |
| **Parcelas do Mês** | `R$ 1.883,37` | Próximas quitações: Jan/27 −R$ 429,88 · Mar/27 −R$ 696,86 · Jun/27 −R$ 100,00 ([projecao.md](projecao.md)) |
| **Degrau da Escada** | `0 · Apagar incêndios` | Para subir: Nenhuma conta em atraso ([sonhos_e_objetivos.md](sonhos_e_objetivos.md)) |
| **Reserva Guardada** | `R$ 400,00` | Meta da mini-reserva: R$ 4.840,05 ([dados/saldos.csv](dados/saldos.csv)) |
| **Gasto Lançado no Mês** | `R$ 0,00` | 0 lançamentos em `dados/lancamentos/2026-12.csv` |
<!-- painel:resumo:fim -->

---

## 🧭 Rotina do Casal

| Quando | Duração | O que fazer | Comando |
| :--- | :---: | :--- | :--- |
| Todo domingo | 15 min | Lançar os gastos da semana (ou importar o extrato) e ver as contas dos próximos 7 dias | `python scripts/importar_extrato.py <arquivo> --conta "Itaú Bruno"` |
| Dia do salário (10) | 45 min | Fechar o mês anterior, distribuir a sobra real e virar o mês | `python scripts/fechamento.py --salvar` e `python scripts/virar_mes.py --dry-run` |
| A cada 3 meses | 1 h | Revisar metas, renegociar contratos (internet, Vivo, academias, assinaturas) e ver quais produtos da loja dão lucro | `python scripts/projecao.py` |
| Uma vez por ano | - | Declaração anual do MEI (até o fim de maio), imposto de renda, reajuste do aluguel, material escolar, 13º e férias | `dados/sazonais.csv` |

> [!TIP]
> No Windows, o comando costuma ser `python` ou `py` (e não `python3`).

## 🧰 Comandos

| Comando | Para quê |
| :--- | :--- |
| `python scripts/lancar.py gasto 35,90 "Almoço" --categoria "Almoço Bruno" --quem Bruno` | Registrar um gasto (com `--loja` se for da loja) |
| `python scripts/lancar.py receita ari 1800 --obs "Projeto cozinha"` | Registrar dinheiro que entrou (fontes: bruno, ari, loja, outros) |
| `python scripts/lancar.py saldo "Cofrinho Itaú" 450 --tipo reserva` | Registrar o saldo de uma conta |
| `python scripts/lancar.py projeto "Cliente" 3500 --status fechado --previsto 2026-12-05` | Registrar um projeto da Ari |
| `python scripts/importar_extrato.py extrato.ofx --conta "Itaú Bruno" --quem Bruno` | Importar extrato CSV ou OFX (use `--dry-run` para conferir antes) |
| `python scripts/painel.py` | Recalcular todos os resumos e a projeção |
| `python scripts/projecao.py` | Ver a projeção de 12 meses |
| `python scripts/fechamento.py --salvar` | Fechar o mês e sugerir a distribuição da sobra |
| `python scripts/virar_mes.py --dry-run` | Simular a virada de mês (depois rode sem `--dry-run`) |
| `python scripts/audit.py` | Auditoria completa (rodar depois de qualquer edição) |

## 🗂️ Onde Mora Cada Dado

| Dado | Fonte (edite aqui) | Aparece em |
| :--- | :--- | :--- |
| Contas e parcelas (valor, dia, início, nº de parcelas) | `dados/contas.csv` + checklist de `contas_mensais.md` | Contas mensais, projeção, README |
| Pagamento do mês | Checkbox em `contas_mensais.md` | Fechamento, projeção de parcelas |
| Contas atrasadas | `contas_atrasadas.md` | README, planejamento, escada |
| Dívidas com familiares | `emprestimos.md` + `dados/dividas_plano.csv` | README, projeção, escada |
| Renda planejada (3 cenários) | `dados/premissas.json` | Casa, README, projeção |
| Renda recebida | `dados/receitas.csv` | Casa, fechamento |
| Gastos do dia a dia | `dados/lancamentos/AAAA-MM.csv` | Orçamento em contas mensais, fechamento |
| Orçamento por categoria | `dados/categorias.csv` | Contas mensais, projeção, custo essencial |
| Regras de categoria do extrato | `dados/regras_categoria.csv` | Importador de extrato |
| Saldos das contas e reserva | `dados/saldos.csv` | Casa, escada, fechamento |
| Projetos da Ari | `dados/projetos_ari.csv` | Casa |
| Gastos e datas sazonais | `dados/sazonais.csv` | Projeção |

---

## 🤖 Regras para a IA

O processo completo está em [`AGENTS.md`](AGENTS.md) e na pasta [`.agents/`](.agents/):
* [`rules.md`](.agents/rules.md) — regras de negócio e a tabela de fonte única de verdade.
* [`skills.md`](.agents/skills.md) — passo a passo das tarefas (pagamento, gasto, receita, extrato, fechamento, virada, conselheiro de compras).
* [`specs.md`](.agents/specs.md) — formato dos arquivos, tags e colunas dos CSV.

Resumo das regras do sistema:

1. **Dados ausentes:** nunca inventar valor ou data. Use `[preencher]` (ausente) e `[Confirmar]` (estimativa) e liste esses itens ao final de cada interação.
2. **Parcelas:** a parcela de cada mês é calculada a partir de `dados/contas.csv` (mês de início + número de parcelas). Contas que terminam saem do checklist na virada. A última parcela da Impressora (12/12) vai para a **Carol** (campo `destinatario_final`).
3. **Empréstimos familiares:** saldo = recebido − amortizado. Toda movimentação tem data, valor, origem/destino e status. Planos de pagamento ficam em `dados/dividas_plano.csv`.
4. **Renda variável:** as contas fixas são planejadas só em cima do salário do Bruno. A renda da Ari e da loja vai para o colchão de renda variável. O lucro da loja primeiro cobre as parcelas e insumos da loja; o que passar vira pró-labore.
5. **Blocos gerados:** nada entre `<!-- painel:...:inicio -->` e `<!-- painel:...:fim -->` é editado à mão. Altere a fonte e rode `python scripts/painel.py`.
6. **Auditoria:** depois de qualquer edição financeira, rode `python scripts/audit.py` e só conclua com `STATUS: SUCESSO INTEGRAL`.
