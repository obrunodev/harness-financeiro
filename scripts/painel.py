#!/usr/bin/env python3
"""
scripts/painel.py - Gera os blocos de resumo dentro dos arquivos .md e o projecao.md.

Os totais que antes eram copiados à mão entre arquivos (README, casa, planejamento...)
agora são calculados a partir das fontes e escritos entre os marcadores
<!-- painel:NOME:inicio --> e <!-- painel:NOME:fim -->. Tudo fora dos marcadores
continua sendo editado normalmente.

Uso:
    python scripts/painel.py           # atualiza todos os blocos + projecao.md
    python scripts/painel.py --check   # só confere se está tudo atualizado (sai com 1 se não estiver)
"""
from __future__ import annotations

import argparse
import sys
from typing import Callable, Dict, List

import fincore as fc
from fincore import ZERO, fmt_brl, mes_abrev, mes_nome, mes_str
import projecao


def _pct(parte, total) -> str:
    if not total:
        return "-"
    return f"{int(round(float(parte) / float(total) * 100))}%"


def _proximas_quitacoes(M, limite=3) -> str:
    partes = []
    for mes, contas in list(M["quitacoes"].items())[:limite]:
        partes.append(f"{mes_abrev(mes)} −{fmt_brl(sum((c.valor for c in contas), ZERO))}")
    return " · ".join(partes) if partes else "nenhuma parcela ativa"


def _proximo_criterio(M) -> str:
    for nivel, texto, ok in M["criterios"]:
        if not ok:
            return texto
    return "todos os critérios atendidos"


# ------------------------------------------------------------------------------
# README.md
# ------------------------------------------------------------------------------

def bloco_resumo(M) -> str:
    renda = M["renda"]
    var = renda["base"] - M["renda_fixa"]
    if M["compromissos"] > M["renda_fixa"]:
        status_sal = "⚠️ Acima do salário: parte das contas depende de renda variável"
    else:
        status_sal = "✅ Cabem no salário. A renda da Ari e da loja fica livre"
    credores = " · ".join(f"{c} {fmt_brl(v)}" for c, v in M["credores"].items())
    sem = ", ".join(M["sem_orcamento"])
    obs_sobra = f"Desconta variáveis ({fmt_brl(M['variaveis'])}) e o dia a dia orçado ({fmt_brl(M['dia_a_dia'])})"
    if sem:
        obs_sobra += f". Ainda sem orçamento: {sem}"
    n_lanc = len(M["lancamentos"])
    linhas = [
        f"## 📈 Resumo Geral ({mes_nome(M['mes'])})",
        "",
        "> [!NOTE]",
        "> Bloco gerado por `scripts/painel.py`. Não edite à mão: altere as fontes e rode `python scripts/painel.py`.",
        "",
        "| Indicador | Valor Atual | Status / Observação |",
        "| :--- | :---: | :--- |",
        f"| **Ganhos Mensais** | `{fmt_brl(renda['base'])}` | Cenário base ([casa.md](casa.md)). {fmt_brl(var)} é renda variável; conservador {fmt_brl(renda['conservador'])} |",
        f"| **Total Contas Mensais** | `{fmt_brl(M['nao_variaveis'])}` | Contas fixas e parcelas, sem as variáveis ([contas_mensais.md](contas_mensais.md)) |",
        f"| **Saldo após Contas Fixas** | `{fmt_brl(M['saldo_apos_fixas'])}` | Ganhos − contas fixas. Ainda não desconta variáveis nem o dia a dia |",
        f"| **Sobra antes do Custo de Vida** | `{fmt_brl(M['sobra_antes_custo_vida'])}` | {obs_sobra} |",
        f"| **Compromissos vs Salário do Bruno** | `{fmt_brl(M['compromissos'])}` / `{fmt_brl(M['renda_fixa'])}` | {status_sal} |",
        f"| **Contas em Atraso** | `{fmt_brl(M['total_atrasados'])}` | {len(M['atrasados'])} itens em [contas_atrasadas.md](contas_atrasadas.md) |",
        f"| **Dívidas Consolidadas** | `{fmt_brl(M['total_dividas'])}` | {credores} ([emprestimos.md](emprestimos.md)) |",
        f"| **Parcelas do Mês** | `{fmt_brl(M['parcelas_mes'])}` | Próximas quitações: {_proximas_quitacoes(M)} ([projecao.md](projecao.md)) |",
        f"| **Degrau da Escada** | `{M['degrau']} · {fc.DEGRAUS[M['degrau']]}` | Para subir: {_proximo_criterio(M)} ([sonhos_e_objetivos.md](sonhos_e_objetivos.md)) |",
        f"| **Reserva Guardada** | `{fmt_brl(M['reserva'])}` | Meta da mini-reserva: {fmt_brl(M['mini_reserva'])} ([dados/saldos.csv](dados/saldos.csv)) |",
        f"| **Gasto Lançado no Mês** | `{fmt_brl(M['saidas_mes'])}` | {n_lanc} lançamentos em `dados/lancamentos/{mes_str(M['mes'])}.csv` |",
    ]
    return "\n".join(linhas)


# ------------------------------------------------------------------------------
# casa.md
# ------------------------------------------------------------------------------

def bloco_ganhos(M) -> str:
    premissas = M["premissas"]
    rec_mes = M["receitas_mes"]
    historico = fc.receitas_por_mes_e_fonte()
    linhas = [
        f"## 💰 Ganhos Mensais ({mes_nome(M['mes'])})",
        "",
        "> [!NOTE]",
        "> Gerado por `scripts/painel.py`. O valor planejado vem de `dados/premissas.json`; o que de fato entrou vem de `dados/receitas.csv`.",
        "",
        "| Membro | Origem da Renda | Valor Mensal | Status / Observações |",
        "| :--- | :--- | :---: | :--- |",
    ]
    for fid, f in premissas.get("renda", {}).items():
        base = fc.Decimal(str(f.get("base", 0)))
        tipo = "fixa" if f.get("tipo") == "fixa" else "variável"
        obs = [f"Recebido no mês: {fmt_brl(rec_mes.get(fid, ZERO))}"]
        if f.get("tipo") != "fixa":
            obs.append(f"Faixa {fmt_brl(fc.Decimal(str(f.get('conservador', 0))))} a {fmt_brl(fc.Decimal(str(f.get('otimista', 0))))}")
        meses_reg = sorted({m for (m, fonte) in historico if fonte == fid and m < M["mes"]})[-6:]
        if len(meses_reg) >= 3:
            media = sum((historico[(m, fid)] for m in meses_reg), ZERO) / len(meses_reg)
            minimo = min(historico[(m, fid)] for m in meses_reg)
            obs.append(f"Real: média {fmt_brl(media)}, pior mês {fmt_brl(minimo)} ({len(meses_reg)} meses)")
        else:
            obs.append(f"Histórico: {len(meses_reg)} mês(es) registrado(s)")
        if f.get("obs"):
            obs.append(f["obs"])
        linhas.append(f"| **{f.get('nome', fid)}** | {f.get('origem', '')} ({tipo}) | `{fmt_brl(base)}` | {'. '.join(obs)} |")
    r = M["renda"]
    linhas.append(f"| **TOTAL DE GANHOS** | - | **`{fmt_brl(r['base'])}`** | Conservador {fmt_brl(r['conservador'])} · Otimista {fmt_brl(r['otimista'])} |")
    return "\n".join(linhas)


def bloco_fluxo(M) -> str:
    sem = ", ".join(M["sem_orcamento"])
    obs_sobra = "Antes de mercado, pets, farmácia e Ethan" if not sem else f"Ainda sem orçamento: {sem}"
    if M["compromissos"] > M["renda_fixa"]:
        status = f"⚠️ {fmt_brl(M['compromissos'] - M['renda_fixa'])} acima do salário"
    else:
        status = f"✅ Sobram {fmt_brl(M['renda_fixa'] - M['compromissos'])} do salário"
    return "\n".join([
        "## 📊 Fluxo de Caixa Mensal Consolidado (Estimado)",
        "",
        "| Categoria | Valor | Observações |",
        "| :--- | :---: | :--- |",
        f"| **(+) Ganhos Totais** | `{fmt_brl(M['renda']['base'])}` | Cenário base (tabela acima) |",
        f"| **(-) Contas Mensais** | `{fmt_brl(M['nao_variaveis'])}` | Fixas e parcelas, sem as variáveis ([contas_mensais.md](contas_mensais.md)) |",
        f"| **(=) Saldo após Contas Fixas** | `{fmt_brl(M['saldo_apos_fixas'])}` | Ganhos − Contas Mensais |",
        f"| **(-) Contas Variáveis (estimadas)** | `{fmt_brl(M['variaveis'])}` | Água, energia, DAS |",
        f"| **(-) Orçamento do Dia a Dia** | `{fmt_brl(M['dia_a_dia'])}` | Transporte, almoços e envios da loja (`dados/categorias.csv`) |",
        f"| **(=) Sobra antes do Custo de Vida** | `{fmt_brl(M['sobra_antes_custo_vida'])}` | {obs_sobra} |",
        f"| **Compromissos vs Salário do Bruno** | `{fmt_brl(M['compromissos'])}` | {status}. Regra: contas fixas cabem no salário; renda variável vai para o colchão |",
    ])


def bloco_saldos(M) -> str:
    linhas = [
        "## 💳 Saldo Real em Conta",
        "",
        "> [!NOTE]",
        "> Gerado a partir do último registro de cada conta em `dados/saldos.csv`. Registre um novo saldo com `python scripts/lancar.py saldo`.",
        "",
        "| Conta | Titular | Saldo | Tipo | Data do registro |",
        "| :--- | :--- | :---: | :--- | :---: |",
    ]
    for conta, s in sorted(M["saldos"].items()):
        linhas.append(f"| {conta} | {s['titular']} | `{fmt_brl(s['saldo'])}` | {s['tipo']} | {fc.data_br(s['data'])} |")
    linhas.append(f"| **TOTAL EM CONTA** | - | **`{fmt_brl(M['em_conta'])}`** | reserva: {fmt_brl(M['reserva'])} | - |")
    return "\n".join(linhas)


def bloco_pipeline_ari(M) -> str:
    projetos = fc.ler_csv(fc.DADOS / "projetos_ari.csv")
    linhas = [
        "## 📐 Projetos da Ari (Pipeline)",
        "",
    ]
    if not projetos:
        linhas.append("Nenhum projeto registrado ainda. Cadastre em `dados/projetos_ari.csv` (cliente, valor, status, data prevista) "
                      "para a renda da Ari virar previsão em vez de chute.")
        return "\n".join(linhas)
    linhas += ["| Cliente | Projeto | Valor | Status | Previsão | A receber |", "| :--- | :--- | :---: | :--- | :---: | :---: |"]
    a_receber = ZERO
    propostas = ZERO
    for p in sorted(projetos, key=lambda x: x.get("data_prevista", "")):
        total = fc.parse_num(p.get("valor_total")) or ZERO
        recebido = fc.parse_num(p.get("valor_recebido")) or ZERO
        status = fc.chave(p.get("status", ""))
        falta = total - recebido if status in ("fechado", "a receber", "em andamento") else ZERO
        a_receber += falta
        if status == "proposta":
            propostas += total
        linhas.append(f"| {p.get('cliente', '')} | {p.get('descricao', '')} | `{fmt_brl(total)}` | {p.get('status', '')} | "
                      f"{fc.data_br(p.get('data_prevista', ''))} | `{fmt_brl(falta)}` |")
    linhas.append(f"| **TOTAL** | - | - | - | - | **`{fmt_brl(a_receber)}`** |")
    linhas.append("")
    linhas.append(f"Fechado e a receber: {fmt_brl(a_receber)}. Em proposta: {fmt_brl(propostas)}.")
    return "\n".join(linhas)


# ------------------------------------------------------------------------------
# contas_mensais.md
# ------------------------------------------------------------------------------

def bloco_orcamento(M) -> str:
    gasto_cat: Dict[str, fc.Decimal] = {}
    gasto_loja = ZERO
    cats_loja = {c.nome for c in M["categorias"] if c.entidade == "loja"}
    for l in M["lancamentos"]:
        if l.tipo != "saida":
            continue
        if l.entidade == "loja" and l.categoria not in cats_loja:
            gasto_loja += l.valor
            continue
        gasto_cat[l.categoria] = gasto_cat.get(l.categoria, ZERO) + l.valor
    ignorar = {"Contas e parcelas", "Transferências internas", "Receitas"}
    linhas = [
        f"## 🧾 Orçamento do Dia a Dia ({mes_nome(M['mes'])})",
        "",
        "> [!NOTE]",
        f"> Gastos que não são boleto. Orçamento em `dados/categorias.csv`; o lançado vem de `dados/lancamentos/{mes_str(M['mes'])}.csv`. Bloco gerado por `scripts/painel.py`.",
        "",
        "| Categoria | Orçamento | Lançado no mês | Uso | Observação |",
        "| :--- | :---: | :---: | :---: | :--- |",
    ]
    tot_orc = ZERO
    tot_gasto = ZERO
    for c in M["categorias"]:
        if c.entidade not in ("casa", "loja") or c.nome in ignorar:
            continue
        if c.entidade == "loja" and c.orcamento is None and c.nome not in gasto_cat:
            continue
        gasto = gasto_cat.pop(c.nome, ZERO)
        if c.orcamento is None and gasto == 0 and not c.essencial:
            continue
        if c.orcamento is not None:
            orc = fmt_brl(c.orcamento)
        else:
            orc = "-" if c.nome == "A classificar" else "[preencher]"
        uso = _pct(gasto, c.orcamento) if c.orcamento else "-"
        if c.orcamento and gasto > c.orcamento:
            uso += " ⚠️"
        tot_orc += c.orcamento or ZERO
        tot_gasto += gasto
        nome = f"{c.nome} (loja)" if c.entidade == "loja" and "loja" not in fc.chave(c.nome) else c.nome
        linhas.append(f"| {nome} | `{orc}` | `{fmt_brl(gasto)}` | {uso} | {c.obs} |")
    for nome, gasto in sorted(gasto_cat.items()):
        if nome in ignorar:
            continue
        tot_gasto += gasto
        linhas.append(f"| {nome} | `[preencher]` | `{fmt_brl(gasto)}` | - | Categoria sem cadastro em `dados/categorias.csv` |")
    linhas.append(f"| **TOTAL DIA A DIA** | **`{fmt_brl(tot_orc)}`** | **`{fmt_brl(tot_gasto)}`** | {_pct(tot_gasto, tot_orc)} | - |")
    if gasto_loja:
        linhas.append("")
        linhas.append(f"Gastos lançados como da loja (entidade=loja) neste mês: {fmt_brl(gasto_loja)}. Eles entram no resultado da loja, não no orçamento da casa.")
    return "\n".join(linhas)


def bloco_projecao_parcelas(M) -> str:
    mes0 = M["mes"]
    parceladas = [c for c in M["contas"] if c.eh_parcelada and c.fim_efetivo and c.fim_efetivo >= mes0]
    parceladas.sort(key=lambda c: (c.fim_efetivo, c.nome))
    if not parceladas:
        return "## 📅 Projeção de Parcelas e Datas de Término\n\nNenhuma parcela ativa. 🎉"
    ultimo = max(c.fim_efetivo for c in parceladas)
    pagos = {fc.chave(fc.nome_base(i.nome)): i.pago for i in M["checklist"]}
    cab = "| Mês / Ano | " + " | ".join(f"{c.nome} (até {mes_abrev(c.fim_efetivo)})" for c in parceladas) + " | Total Parcelas |"
    sep = "| :--- | " + " | ".join(":---:" for _ in parceladas) + " | :---: |"
    linhas = [
        "## 📅 Projeção de Parcelas e Datas de Término",
        "",
        "> [!NOTE]",
        "> Gerada por `scripts/painel.py` a partir de `dados/contas.csv` (início e número de parcelas de cada acordo). ✅ = marcada como paga no checklist do mês.",
        "",
        cab,
        sep,
    ]
    mes = mes0
    while mes <= ultimo:
        celulas = []
        total = ZERO
        for c in parceladas:
            if not c.ativa_em(mes):
                celulas.append("-")
                continue
            n = c.parcela_em(mes)
            txt = f"({n}/{c.parcelas}) " if n else ""
            txt += f"`{fmt_brl(c.valor)}`"
            if mes == c.fim_efetivo:
                txt += " [FIM]"
                if c.destinatario_final:
                    txt += f" [{c.destinatario_final}]"
            if mes == mes0 and pagos.get(fc.chave(c.nome)):
                txt += " ✅"
            total += c.valor
            celulas.append(txt)
        linhas.append(f"| **{mes_abrev(mes)}** | " + " | ".join(celulas) + f" | **`{fmt_brl(total)}`** |")
        mes = fc.mes_add(mes, 1)
    return "\n".join(linhas)


def bloco_pendencias(M) -> str:
    itens = []
    for i in M["checklist"]:
        if "[preencher]" in i.linha:
            itens.append(f"> * **{i.nome}**: dado ausente (`[preencher]`).")
        if "[Confirmar]" in i.linha:
            itens.append(f"> * **{i.nome}**: valor estimado, conferir na fatura (`[Confirmar]`).")
    for nome in M["sem_orcamento"]:
        itens.append(f"> * **{nome}**: categoria essencial sem orçamento em `dados/categorias.csv` (`[preencher]`).")
    if not itens:
        return "## 🔍 Informações Gerais & Pendências\n\nNenhuma pendência de dados. ✅"
    return "\n".join(["## 🔍 Informações Gerais & Pendências", "", "> [!WARNING]",
                      "> Existem informações ausentes ou variáveis que precisam de atenção:"] + itens)


# ------------------------------------------------------------------------------
# planejamento.md
# ------------------------------------------------------------------------------

def bloco_obrigacoes(M) -> str:
    linhas = [f"### Resumo das Obrigações em {mes_nome(M['mes'])}:",
              f"1. **Contas Atrasadas (backlog):** `{fmt_brl(M['total_atrasados'])}`"]
    for a in M["atrasados"]:
        conf = " [Confirmar]" if a["confirmar"] else ""
        linhas.append(f"   * {a['conta']}: `{fmt_brl(a['valor'])}`{conf} *(vencimento {a['vencimento']})*")
    correntes = M["nao_variaveis"] + M["variaveis"] + M["dia_a_dia"]
    linhas += [
        f"2. **Contas Correntes do Mês:** `{fmt_brl(correntes)}`",
        f"   * Despesas Fixas e Parceladas não-variáveis: `{fmt_brl(M['nao_variaveis'])}`",
        f"   * Contas variáveis estimadas (água, energia, DAS): `{fmt_brl(M['variaveis'])}`",
        f"   * Orçamento do dia a dia definido (transporte, almoços e envios da loja): `{fmt_brl(M['dia_a_dia'])}`",
        f"3. **Total Necessário para Cobrir o Mês e Limpar Atrasos:** **`{fmt_brl(correntes + M['total_atrasados'])}`**"
        + (f" (ainda sem {', '.join(M['sem_orcamento'])})" if M["sem_orcamento"] else ""),
    ]
    return "\n".join(linhas)


def bloco_cenarios(M) -> str:
    linhas = [
        "## 📅 Projeção de Cenários de Recebimento",
        "",
        "> [!NOTE]",
        "> Gerado por `scripts/painel.py`. A projeção mês a mês está em [projecao.md](projecao.md).",
        "",
        "| Cenário | Renda do mês | Compromissos | Sobra antes do custo de vida | Depois de zerar os atrasados |",
        "| :--- | :---: | :---: | :---: | :---: |",
    ]
    for cen, nome in (("conservador", "Conservador"), ("base", "Base"), ("otimista", "Otimista")):
        renda = M["renda"][cen]
        sobra = renda - M["compromissos"]
        linhas.append(f"| {nome} | `{fmt_brl(renda)}` | `{fmt_brl(M['compromissos'])}` | `{fmt_brl(sobra)}` | `{fmt_brl(sobra - M['total_atrasados'])}` |")
    linhas.append(f"| Só o salário do Bruno | `{fmt_brl(M['renda_fixa'])}` | `{fmt_brl(M['compromissos'])}` | "
                  f"`{fmt_brl(M['renda_fixa'] - M['compromissos'])}` | `{fmt_brl(M['renda_fixa'] - M['compromissos'] - M['total_atrasados'])}` |")
    loja = [c for c in M["contas"] if c.loja and c.ativa_em(M["mes"])]
    if loja:
        linhas.append("")
        linhas.append(f"Parcelas da loja neste mês: {fmt_brl(sum((c.valor for c in loja), ZERO))} "
                      f"({', '.join(c.nome for c in loja)}). Devem sair do caixa da loja.")
    return "\n".join(linhas)


# ------------------------------------------------------------------------------
# emprestimos.md e sonhos_e_objetivos.md
# ------------------------------------------------------------------------------

def bloco_plano_quitacao(M) -> str:
    planos = fc.carregar_planos_divida()
    linhas = [
        "## 🗓️ Plano de Quitação",
        "",
        "> [!NOTE]",
        "> Gerado por `scripts/painel.py` a partir de `dados/dividas_plano.csv`. Para combinar um plano, preencha valor mensal e início lá.",
        "",
        "| Credor | Saldo Devedor | Plano ativo | Previsão de quitação |",
        "| :--- | :---: | :--- | :--- |",
    ]
    for cred, saldo in M["credores"].items():
        ativos = [p for p in planos if fc.chave(p["credor"]) == fc.chave(cred) and p["valor_mensal"] > 0
                  and (not p["fim"] or p["fim"] >= M["mes"])]
        txt_plano = "; ".join(
            f"{fmt_brl(p['valor_mensal'])}/mês" + (f" até {mes_abrev(p['fim'])}" if p["fim"] else "") for p in ativos
        ) or "Nenhum [preencher]"
        prev = M["previsoes"].get(cred)
        if prev:
            txt_prev = mes_abrev(prev)
        elif ativos:
            txt_prev = "Sem previsão: o plano atual não cobre o saldo todo"
        else:
            txt_prev = "Sem previsão: falta combinar um plano"
        linhas.append(f"| **{cred}** | `{fmt_brl(saldo)}` | {txt_plano} | {txt_prev} |")
    return "\n".join(linhas)


def bloco_escada(M) -> str:
    marca = lambda ok: "✅" if ok else "⬜"
    linhas = [
        f"## 🪜 Escada do Dinheiro: degrau atual {M['degrau']} · {fc.DEGRAUS[M['degrau']]}",
        "",
        "> [!NOTE]",
        "> Gerado por `scripts/painel.py`. Cada degrau só começa quando o anterior fecha. As regras de cada degrau estão logo abaixo deste bloco.",
        "",
        "| Degrau | Condição para subir | Situação |",
        "| :--- | :--- | :---: |",
    ]
    situacao = {
        0: f"{fmt_brl(M['total_atrasados'])} em atraso",
        1: f"{fmt_brl(M['reserva'])} guardados",
        2: ", ".join(f"{c}: {'com plano' if M['previsoes'].get(c) else 'sem plano'}" for c in M["credores"]),
        3: f"{fmt_brl(M['reserva'])} de {fmt_brl(M['meta_reserva'])}",
    }
    for nivel, texto, ok in M["criterios"]:
        extra = situacao.get(nivel, "") if not ok else ""
        if nivel == 0 and "DAS" in texto:
            extra = "" if ok else "marque das_regularizado em dados/premissas.json"
        linhas.append(f"| {nivel} · {fc.DEGRAUS[nivel]} | {texto} | {marca(ok)} {extra} |")
    linhas.append(f"| 4 · {fc.DEGRAUS[4]} | Caixinhas por objetivo e investimento de longo prazo | {'✅ liberado' if M['degrau'] >= 4 else '⬜'} |")
    linhas.append("")
    faltando = ", ".join(M["essencial_faltando"])
    linhas.append(f"Custo essencial mensal usado nas metas: **{fmt_brl(M['custo_essencial'])}**"
                  + (f" (parcial: falta orçar {faltando})." if faltando else "."))
    return "\n".join(linhas)


def bloco_parcela_fantasma(M) -> str:
    desde = fc.mes_de_str(M["premissas"].get("parcela_fantasma_desde"))
    linhas = [
        "## 👻 Parcela Fantasma",
        "",
        "> [!NOTE]",
        "> Gerado por `scripts/painel.py`. Quando uma parcela termina, o mesmo valor continua saindo no mesmo dia, só que para a reserva (ou para o degrau atual).",
        "",
        "| A partir de | Parcela que terminou | Valor liberado | Aporte automático acumulado |",
        "| :--- | :--- | :---: | :---: |",
    ]
    if not desde:
        linhas.append("| - | Defina `parcela_fantasma_desde` em `dados/premissas.json` | - | - |")
        return "\n".join(linhas)
    acumulado = ZERO
    eventos = sorted(
        [(fc.mes_add(c.fim_efetivo, 1), c) for c in M["contas"] if c.eh_parcelada and c.fim_efetivo
         and fc.mes_add(c.fim_efetivo, 1) >= desde],
        key=lambda x: (x[0], x[1].nome))
    for mes, c in eventos:
        acumulado += c.valor
        linhas.append(f"| {mes_abrev(mes)} | {c.nome} | `{fmt_brl(c.valor)}` | `{fmt_brl(acumulado)}` |")
    linhas.append("")
    linhas.append(f"Neste mês ({mes_abrev(M['mes'])}) o aporte da parcela fantasma é de **{fmt_brl(M['fantasma'])}**.")
    return "\n".join(linhas)


# ------------------------------------------------------------------------------

BLOCOS: Dict[str, List[tuple]] = {
    "README.md": [("resumo", bloco_resumo)],
    "casa.md": [("ganhos", bloco_ganhos), ("fluxo", bloco_fluxo), ("saldos", bloco_saldos), ("pipeline_ari", bloco_pipeline_ari)],
    "contas_mensais.md": [("orcamento", bloco_orcamento), ("projecao_parcelas", bloco_projecao_parcelas), ("pendencias", bloco_pendencias)],
    "planejamento.md": [("obrigacoes", bloco_obrigacoes), ("cenarios", bloco_cenarios)],
    "emprestimos.md": [("plano_quitacao", bloco_plano_quitacao)],
    "sonhos_e_objetivos.md": [("escada", bloco_escada), ("parcela_fantasma", bloco_parcela_fantasma)],
}


def gerar(check: bool = False) -> int:
    M = fc.calcular_metricas()
    desatualizados = []
    faltando = []
    for arquivo, blocos in BLOCOS.items():
        path = fc.REPO_ROOT / arquivo
        texto = fc.ler_texto(path)
        novo = texto
        for nome, func in blocos:
            novo, achou = fc.substituir_bloco(novo, nome, func(M))
            if not achou:
                faltando.append(f"{arquivo}: marcador painel:{nome}")
        if novo != texto:
            desatualizados.append(arquivo)
            if not check:
                fc.escrever_texto(path, novo)
    proj_path = fc.REPO_ROOT / "projecao.md"
    proj = projecao.gerar_projecao()
    if not proj_path.exists() or fc.ler_texto(proj_path) != proj:
        desatualizados.append("projecao.md")
        if not check:
            fc.escrever_texto(proj_path, proj)

    for f in faltando:
        print(f"{fc.YELLOW}⚠ Marcador ausente: {f}{fc.RESET}")
    if check:
        if desatualizados:
            print(f"{fc.RED}✗ Blocos desatualizados em: {', '.join(desatualizados)}. Rode: python scripts/painel.py{fc.RESET}")
            return 1
        print(f"{fc.GREEN}✓ Todos os blocos gerados estão atualizados{fc.RESET}")
        return 0
    if desatualizados:
        print(f"{fc.GREEN}✓ Atualizado: {', '.join(desatualizados)}{fc.RESET}")
    else:
        print(f"{fc.GREEN}✓ Nada mudou: blocos já estavam atualizados{fc.RESET}")
    return 0


def main():
    fc.preparar_console()
    ap = argparse.ArgumentParser(description="Gera os blocos de resumo nos .md e o projecao.md.")
    ap.add_argument("--check", action="store_true", help="Só confere; sai com código 1 se algo estiver desatualizado")
    args = ap.parse_args()
    sys.exit(gerar(check=args.check))


if __name__ == "__main__":
    main()
