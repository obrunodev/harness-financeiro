# 🤖 Instruções para Agentes de IA (Agent Harness)

Este repositório é o sistema de controle financeiro da família (Bruno, Ari e Ethan), operado com ajuda de IA. Para garantir precisão matemática e consistência, ele tem um **Agent Harness**: regras declarativas, dados estruturados e scripts determinísticos. O objetivo não é só controlar: é **dar visão do futuro** e **ensinar o casal a decidir** o que fazer com a sobra.

---

## ⚡ Regras Fundamentais de Operação

1. **Consulte o harness antes de editar:**
   * [`.agents/rules.md`](.agents/rules.md) — regras de negócio e tabela de **Fonte Única de Verdade**.
   * [`.agents/skills.md`](.agents/skills.md) — passo a passo: pagamento, gasto, receita, extrato, fechamento, virada, plano de dívida, conselheiro de compras, ensino.
   * [`.agents/specs.md`](.agents/specs.md) — tags, formato dos `.md` e colunas dos CSV em `dados/`.

2. **Edite só as fontes.** Tudo entre `<!-- painel:NOME:inicio -->` e `<!-- painel:NOME:fim -->` é gerado. Depois de editar uma fonte:
   ```bash
   python scripts/painel.py
   ```

3. **Validação mecânica obrigatória.** Depois de qualquer alteração financeira:
   ```bash
   python scripts/audit.py
   ```
   * `STATUS: SUCESSO INTEGRAL` (código 0): edição consistente.
   * Qualquer erro (código 1): corrija a causa antes de responder ao usuário.

4. **Gastos e receitas são registrados, não estimados:**
   ```bash
   python scripts/lancar.py gasto <valor> "<descrição>" [--categoria X] [--loja]
   python scripts/lancar.py receita <bruno|ari|loja|outros> <valor>
   python scripts/lancar.py saldo "<conta>" <valor> [--tipo reserva]
   python scripts/importar_extrato.py <arquivo.csv|ofx> --conta "<conta>" [--cartao] [--dry-run]
   ```

5. **Fechamento e virada de mês:**
   ```bash
   python scripts/fechamento.py --salvar     # sobra real e distribuição sugerida
   python scripts/virar_mes.py --dry-run     # simula: mostra não pagas, quitações e alertas
   python scripts/virar_mes.py               # aplica (move não pagas para atrasadas, calcula parcelas)
   ```
   Depois da virada: conferir as contas variáveis, reescrever o diagnóstico de `planejamento.md` e rodar a auditoria.

6. **Visão do futuro:** `python scripts/projecao.py` (também roda junto com o painel) gera `projecao.md` com 12 meses em três cenários.

7. **Tags de incerteza (anti-alucinação):** nunca invente datas ou valores. Use `[preencher]` para ausentes e `[Confirmar]` para estimativas, e liste esses itens ao final de cada resposta.

8. **Ensine com os números deles.** Quando um gatilho de [`educacao/README.md`](educacao/README.md) acontecer, apresente a lição em poucas linhas. Sobre investimentos, apresente critérios e informação pública com data; não é recomendação.

> Windows: use `python` ou `py` no lugar de `python3`. Os scripts só usam a biblioteca padrão do Python 3.8+.
