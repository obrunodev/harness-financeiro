# 🏠 Casa & Família

Este arquivo centraliza as informações gerais da casa, o perfil dos membros da família (incluindo os pets) e o controle dos ganhos mensais para auxiliar no planejamento financeiro.

---

## 👥 Membros da Família

### 👨‍👩‍👦 Humanos
* **Bruno** — Responsável pelo controle financeiro. Trabalha em Vinhedo (Jardim Itália), presencial às segundas e quartas (novo emprego!).
* **Ariadne** — Esposa. Projetista de móveis planejados; trabalha no The One Office Tower (Jardim Florida, Jundiaí), presencial às terças, quintas e sextas.
* **Ethan** — Filho.

### 📍 Deslocamentos
* **Casa:** Parque Centenário, Jundiaí.
* **Envios da loja:** agência no Jardim Sales, a ~2 km de casa, no sentido do The One (dá para a Ari deixar os pacotes no caminho).
* **Distâncias em linha reta:** casa → trabalho do Bruno ~13 km; casa → The One ~6 km.

### 🐾 Pets
* **Max** — Cachorro (Pastor Alemão com Border Collie).
* **Negão** — Gato (Vira-lata).
* **Chloe** — Gata (Vira-lata).

---

<!-- painel:ganhos:inicio -->
## 💰 Ganhos Mensais (Dezembro/2026)

> [!NOTE]
> Gerado por `scripts/painel.py`. O valor planejado vem de `dados/premissas.json`; o que de fato entrou vem de `dados/receitas.csv`.

| Membro | Origem da Renda | Valor Mensal | Status / Observações |
| :--- | :--- | :---: | :--- |
| **Bruno** | Salário + Ajuda de Custo (fixa) | `R$ 8.500,00` | Recebido no mês: R$ 0,00. Histórico: 1 mês(es) registrado(s). R$ 8.000 de salário + R$ 500 de ajuda de custo. [Confirmar] se é CLT (13º e férias) |
| **Ariadne** | Projetos de móveis planejados (variável) | `R$ 2.500,00` | Recebido no mês: R$ 0,00. Faixa R$ 2.000,00 a R$ 3.000,00. Histórico: 0 mês(es) registrado(s). Lucro médio informado de R$ 2.000 a R$ 3.000 por mês |
| **Loja Shopee** | Lucro da loja (variável) | `R$ 2.000,00` | Recebido no mês: R$ 0,00. Faixa R$ 1.300,00 a R$ 2.000,00. Histórico: 1 mês(es) registrado(s). Lucro médio informado de R$ 2.000. [Confirmar] se já desconta os envios (~R$ 290/mês, contados como gasto mensal no harness), filamento e anúncios. Conservador = valor antigo do casa.md |
| **TOTAL DE GANHOS** | - | **`R$ 13.000,00`** | Conservador R$ 11.800,00 · Otimista R$ 13.500,00 |
<!-- painel:ganhos:fim -->

---

<!-- painel:fluxo:inicio -->
## 📊 Fluxo de Caixa Mensal Consolidado (Estimado)

| Categoria | Valor | Observações |
| :--- | :---: | :--- |
| **(+) Ganhos Totais** | `R$ 13.000,00` | Cenário base (tabela acima) |
| **(-) Contas Mensais** | `R$ 5.504,27` | Fixas e parcelas, sem as variáveis ([contas_mensais.md](contas_mensais.md)) |
| **(=) Saldo após Contas Fixas** | `R$ 7.495,73` | Ganhos − Contas Mensais |
| **(-) Contas Variáveis (estimadas)** | `R$ 632,05` | Água, energia, DAS |
| **(-) Orçamento do Dia a Dia** | `R$ 2.757,00` | Transporte, almoços e envios da loja (`dados/categorias.csv`) |
| **(=) Sobra antes do Custo de Vida** | `R$ 4.106,68` | Ainda sem orçamento: Mercado, Pets, Farmácia e saúde, Ethan |
| **Compromissos vs Salário do Bruno** | `R$ 8.893,32` | ⚠️ R$ 393,32 acima do salário. Regra: contas fixas cabem no salário; renda variável vai para o colchão |
<!-- painel:fluxo:fim -->

---

<!-- painel:saldos:inicio -->
## 💳 Saldo Real em Conta

> [!NOTE]
> Gerado a partir do último registro de cada conta em `dados/saldos.csv`. Registre um novo saldo com `python scripts/lancar.py saldo`.

| Conta | Titular | Saldo | Tipo | Data do registro |
| :--- | :--- | :---: | :--- | :---: |
| Cofrinho Itaú | Bruno | `R$ 400,00` | reserva | 10/11/2026 |
| Conta Ariadne | Ariadne | `R$ 0,00` | corrente | 10/11/2026 |
| Itaú conta corrente | Bruno | `R$ 648,67` | corrente | 10/11/2026 |
| Mercado Pago | Bruno | `R$ 200,00` | corrente | 10/11/2026 |
| **TOTAL EM CONTA** | - | **`R$ 1.248,67`** | reserva: R$ 400,00 | - |
<!-- painel:saldos:fim -->

---

<!-- painel:pipeline_ari:inicio -->
## 📐 Projetos da Ari (Pipeline)

Nenhum projeto registrado ainda. Cadastre em `dados/projetos_ari.csv` (cliente, valor, status, data prevista) para a renda da Ari virar previsão em vez de chute.
<!-- painel:pipeline_ari:fim -->

---

## ⚙️ Regras de Operação (Instruções para a IA)
1. **Renda planejada:** quando o usuário informar mudança de renda esperada, atualize `dados/premissas.json` (cenários conservador, base e otimista) e rode `python scripts/painel.py`. A tabela de ganhos acima é gerada; não edite à mão.
2. **Renda recebida:** todo dinheiro que entrar (salário, projeto da Ari, saque da loja) vai para `dados/receitas.csv` com `python scripts/lancar.py receita <fonte> <valor>`. É assim que a média real da renda variável passa a existir.
3. **Contas fixas cabem no salário do Bruno:** a renda da Ari e da loja não deve ser usada para planejar contas fixas. Ela entra no colchão de renda variável e paga um valor fixo para a casa; o que passar disso vai para o degrau atual da escada (`sonhos_e_objetivos.md`).
4. **Saldos:** registre o saldo de cada conta no fechamento do mês com `python scripts/lancar.py saldo "<conta>" <valor>`. Contas do tipo `reserva` contam para a escada.
5. **Projetos da Ari:** cada proposta ou contrato vai para `dados/projetos_ari.csv` (status: proposta, fechado, recebido ou perdido).
