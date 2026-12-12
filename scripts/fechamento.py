#!/usr/bin/env python3
"""
scripts/fechamento.py - Fechamento do mês: realizado x planejado, sobra real e distribuição sugerida.

Junta o checklist de contas (contas_mensais.md), os lançamentos do mês (dados/lancamentos/),
as receitas (dados/receitas.csv), os saldos (dados/saldos.csv) e o degrau atual da escada,
e sugere para onde vai a sobra (parcela fantasma + regra do degrau).

Uso:
    python scripts/fechamento.py                 # mês corrente, só imprime
    python scripts/fechamento.py --salvar        # grava fechamentos/AAAA-MM.md
    python scripts/fechamento.py --mes 2026-10   # outro mês (sem checklist; só lançamentos e receitas)
"""
from __future__ import annotations

import argparse
import re
from decimal import Decimal
from typing import Dict, List

import fincore as fc
from fincore import ZERO, fmt_brl, mes_abrev, mes_nome, mes_str

IGNORAR_NO_DIA_A_DIA = {"Contas e parcelas", "Transferências internas", "Receitas"}


def prioridade_atraso(item: Dict) -> tuple:
    """Água e luz primeiro (risco de corte), depois acordos e empréstimos (risco de quebrar o acordo),
    depois o resto. O DAS vai por último porque o caminho indicado é parcelar, não quitar à vista."""
    nome = fc.chave(item["conta"])
    if any(k in nome for k in ("energia", "cpfl", "agua", "dae")):
        return (0, item["vencimento"])
    if "das" in nome or "mei" in nome:
        return (3, item["vencimento"])
    if any(k in nome for k in ("acordo", "carlos", "emprest", "notebook", "impressora")) or re.search(r"\(\d+/\d+\)", nome):
        return (1, item["vencimento"])
    return (2, item["vencimento"])


def montar(mes) -> str:
    M = fc.calcular_metricas(mes)
    corrente = mes == fc.mes_contas_mensais()
    premissas = M["premissas"]
    out: List[str] = [f"# 📒 Fechamento de {mes_nome(mes)}", ""]
    out.append("> [!NOTE]")
    out.append("> Gerado por `scripts/fechamento.py`. A sobra usada na distribuição é a **real** (saldos e lançamentos), nunca a estimada.")
    out.append("")

    # 1. Contas do checklist
    pagas_valor = ZERO
    if corrente:
        cl = M["checklist"]
        pagas = [i for i in cl if i.pago]
        pendentes = [i for i in cl if not i.pago]
        pagas_valor = sum((i.valor or ZERO for i in pagas), ZERO)
        out.append("## 1. Contas do checklist")
        out.append("")
        out.append(f"{len(pagas)} de {len(cl)} pagas ({fmt_brl(pagas_valor)}). Pendentes: {fmt_brl(sum((i.valor or ZERO for i in pendentes), ZERO))}.")
        if pendentes:
            out.append("")
            for i in pendentes:
                out.append(f"- [ ] {i.nome}: {fmt_brl(i.valor)}")
        out.append("")

    # 2. Dia a dia
    lanc = fc.carregar_lancamentos(mes)
    gasto_cat: Dict[str, Decimal] = {}
    gasto_loja = ZERO
    for l in lanc:
        if l.tipo != "saida" or l.categoria in IGNORAR_NO_DIA_A_DIA:
            continue
        if l.entidade == "loja":
            gasto_loja += l.valor
        else:
            gasto_cat[l.categoria] = gasto_cat.get(l.categoria, ZERO) + l.valor
    out.append("## 2. Gastos do dia a dia")
    out.append("")
    if not lanc:
        out.append(f"Nenhum lançamento em `dados/lancamentos/{mes_str(mes)}.csv`. Sem eles, o fechamento não sabe para onde foi o dinheiro.")
    else:
        out.append("| Categoria | Orçamento | Realizado | Diferença |")
        out.append("| :--- | ---: | ---: | ---: |")
        orc_map = {c.nome: c.orcamento for c in M["categorias"]}
        for cat in sorted(set(gasto_cat) | {c.nome for c in M["categorias"] if c.orcamento and c.entidade == "casa"}):
            orc = orc_map.get(cat)
            real = gasto_cat.get(cat, ZERO)
            dif = (orc - real) if orc is not None else None
            out.append(f"| {cat} | {fmt_brl(orc) if orc is not None else '-'} | {fmt_brl(real)} | "
                       f"{(fmt_brl(dif) + (' ⚠️' if dif < 0 else '')) if dif is not None else '-'} |")
        orc_casa = sum((c.orcamento for c in M["categorias"] if c.orcamento is not None and c.entidade == "casa"), ZERO)
        out.append(f"| **Total** | {fmt_brl(orc_casa)} | {fmt_brl(sum(gasto_cat.values(), ZERO))} | |")
        a_class = [l for l in lanc if l.categoria == "A classificar"]
        if a_class:
            out.append("")
            out.append(f"⚠️ {len(a_class)} lançamentos ainda 'A classificar' ({fmt_brl(sum((l.valor for l in a_class), ZERO))}).")
    out.append("")

    # 3. Entradas
    rec = {f: v for (m, f), v in fc.receitas_por_mes_e_fonte().items() if m == mes}
    total_rec = sum(rec.values(), ZERO)
    out.append("## 3. Entradas")
    out.append("")
    out.append("| Fonte | Planejado (base) | Recebido |")
    out.append("| :--- | ---: | ---: |")
    for fid, f in premissas.get("renda", {}).items():
        out.append(f"| {f.get('nome', fid)} | {fmt_brl(Decimal(str(f.get('base', 0))))} | {fmt_brl(rec.get(fid, ZERO))} |")
    if rec.get("outros"):
        out.append(f"| Outros | - | {fmt_brl(rec['outros'])} |")
    out.append(f"| **Total** | {fmt_brl(M['renda']['base'])} | {fmt_brl(total_rec)} |")
    out.append("")

    # 4. Loja
    parcelas_loja_pagas = sum((i.valor or ZERO for i in M["checklist"] if corrente and i.loja and i.pago), ZERO)
    saques = rec.get("loja", ZERO)
    out.append("## 4. Resultado da loja")
    out.append("")
    out.append(f"Saques {fmt_brl(saques)} − custos lançados como loja {fmt_brl(gasto_loja)} − parcelas da loja pagas "
               f"{fmt_brl(parcelas_loja_pagas)} = **{fmt_brl(saques - gasto_loja - parcelas_loja_pagas)}**.")
    if saques == 0:
        out.append("Nenhum saque registrado em `dados/receitas.csv` neste mês. Se houve saque, registre com `python scripts/lancar.py receita loja <valor>`.")
    out.append("")

    # 5. Sobra real
    inicio = f"{mes_str(mes)}-01"
    fim_mes = f"{mes_str(fc.mes_add(mes, 1))}-01"
    antes = {c: s for c, s in fc.saldos_mais_recentes(ate=inicio).items() if s["data"] < inicio}
    depois = {c: s for c, s in fc.saldos_mais_recentes().items() if inicio <= s["data"] < fim_mes}
    out.append("## 5. Sobra real")
    out.append("")
    sobra = None
    if antes and depois and set(antes) == set(depois):
        var = sum((depois[c]["saldo"] - antes[c]["saldo"] for c in depois), ZERO)
        sobra = var
        out.append(f"Pela variação do saldo das contas ({len(depois)} contas): **{fmt_brl(var)}**.")
    gastos_ledger = sum((l.valor for l in lanc if l.tipo == "saida" and l.categoria not in IGNORAR_NO_DIA_A_DIA), ZERO)
    if total_rec or lanc:
        pelo_ledger = total_rec - gastos_ledger - pagas_valor
        out.append(f"Pelos registros: entradas {fmt_brl(total_rec)} − gastos lançados {fmt_brl(gastos_ledger)} − contas pagas "
                   f"{fmt_brl(pagas_valor)} = **{fmt_brl(pelo_ledger)}**.")
        if sobra is None:
            sobra = pelo_ledger
    if sobra is None:
        out.append("Ainda não dá para medir: registre os saldos no início e no fim do mês (`python scripts/lancar.py saldo`) "
                   "ou lance receitas e gastos.")
    out.append("")

    # 6. Distribuição
    out.append(f"## 6. Distribuição sugerida (degrau {M['degrau']} · {fc.DEGRAUS[M['degrau']]})")
    out.append("")
    if M["fantasma"] > 0:
        nomes = ", ".join(c.nome for c in M["fantasma_contas"])
        out.append(f"- **Parcela fantasma:** {fmt_brl(M['fantasma'])} ({nomes}) no mesmo dia em que as parcelas eram pagas.")
    if sobra is None or sobra <= 0:
        out.append("- Sem sobra real positiva para distribuir neste mês." if sobra is not None else
                   "- Distribuição da sobra aguardando a sobra real.")
    else:
        restante = sobra
        if M["degrau"] == 0:
            for item in sorted(M["atrasados"], key=prioridade_atraso):
                if restante <= 0:
                    break
                pagar = min(restante, item["valor"])
                restante -= pagar
                nota = " (se o DAS ainda não foi parcelado)" if prioridade_atraso(item)[0] == 3 else ""
                out.append(f"- Atrasado: {item['conta']} → {fmt_brl(pagar)}{nota}")
            if restante > 0:
                out.append(f"- Mini-reserva → {fmt_brl(restante)}")
        elif M["degrau"] == 1:
            out.append(f"- Mini-reserva → {fmt_brl(sobra)} (faltam {fmt_brl(max(M['mini_reserva'] - M['reserva'], ZERO))} para a meta)")
        else:
            regra = premissas.get("regra_alocacao", {})
            for chave_, nome in (("dividas", "Dívidas familiares (plano)"), ("reserva", "Reserva"), ("sonhos", "Caixinhas dos sonhos")):
                parte = fc.q2(sobra * Decimal(str(regra.get(chave_, 0))))
                out.append(f"- {nome} ({int(float(regra.get(chave_, 0)) * 100)}%) → {fmt_brl(parte)}")
    out.append("")
    out.append("## 7. Próximos passos")
    out.append("")
    out.append("- [ ] Registrar o saldo final de cada conta (`python scripts/lancar.py saldo ...`)")
    out.append("- [ ] Classificar os lançamentos 'A classificar'")
    out.append("- [ ] Simular a virada (`python scripts/virar_mes.py --dry-run`) e confirmar as contas não pagas")
    out.append("- [ ] Virar o mês (`python scripts/virar_mes.py`) e reescrever o diagnóstico em `planejamento.md`")
    return "\n".join(out) + "\n"


def main():
    fc.preparar_console()
    ap = argparse.ArgumentParser(description="Fechamento do mês.")
    ap.add_argument("--mes", help="AAAA-MM (padrão: mês corrente de contas_mensais.md)")
    ap.add_argument("--salvar", action="store_true", help="Grava fechamentos/AAAA-MM.md")
    a = ap.parse_args()
    mes = fc.mes_de_str(a.mes) if a.mes else fc.mes_contas_mensais()
    texto = montar(mes)
    print(texto)
    if a.salvar:
        destino = fc.REPO_ROOT / "fechamentos" / f"{mes_str(mes)}.md"
        fc.escrever_texto(destino, texto)
        print(f"{fc.GREEN}✓ Gravado em {destino.relative_to(fc.REPO_ROOT)}{fc.RESET}")


if __name__ == "__main__":
    main()
