#!/usr/bin/env python3
"""
scripts/projecao.py - Projeção de caixa dos próximos meses.

Junta contas e parcelas (dados/contas.csv), orçamento do dia a dia (dados/categorias.csv),
renda em três cenários (dados/premissas.json), despesas sazonais (dados/sazonais.csv) e
planos de dívida (dados/dividas_plano.csv) e escreve projecao.md.

Uso:
    python scripts/projecao.py              # gera projecao.md (12 meses)
    python scripts/projecao.py --meses 18   # horizonte maior
    python scripts/projecao.py --stdout     # só imprime, não grava
"""
from __future__ import annotations

import argparse
from typing import List

import fincore as fc
from fincore import ZERO, fmt_brl, mes_abrev, mes_add


def linhas_mes(mes, contas, categorias, premissas):
    fixas = sum((c.valor for c in contas if c.tipo == "fixa" and c.ativa_em(mes)), ZERO)
    variaveis = sum((c.valor for c in contas if c.variavel and c.ativa_em(mes)), ZERO)
    parcelas = sum((c.valor for c in contas if c.eh_parcelada and c.ativa_em(mes)), ZERO)
    dia_a_dia = sum((c.orcamento for c in categorias if c.orcamento is not None and c.entidade in ("casa", "loja")), ZERO)
    entradas = ZERO
    saidas = ZERO
    notas = []
    for s in fc.sazonais_do_mes(mes):
        if s["tipo"] == "lembrete":
            notas.append(f"lembrete: {s['descricao']}")
        elif s["valor"] is None:
            notas.append(f"{s['descricao']} [preencher]")
        elif s["tipo"] == "entrada":
            entradas += s["valor"]
            notas.append(f"+ {s['descricao']} {fmt_brl(s['valor'])}")
        else:
            saidas += s["valor"]
            notas.append(f"- {s['descricao']} {fmt_brl(s['valor'])}")
    for c in contas:
        fe = c.fim_efetivo
        if c.eh_parcelada and fe and fc.mes_add(fe, 1) == mes:
            notas.insert(0, f"sai {c.nome} (-{fmt_brl(c.valor)})")
        if c.eh_parcelada and c.inicio == mes:
            notas.insert(0, f"começa {c.nome} (+{fmt_brl(c.valor)})")
    compromissos = fixas + variaveis + parcelas + dia_a_dia
    return {
        "mes": mes, "fixas": fixas, "variaveis": variaveis, "parcelas": parcelas, "dia_a_dia": dia_a_dia,
        "compromissos": compromissos, "entradas": entradas, "saidas": saidas, "notas": notas,
        "sobra": {cen: fc.renda_por_cenario(premissas, cen) + entradas - saidas - compromissos
                  for cen in ("conservador", "base", "otimista")},
        "margem_fixa": fc.renda_fixa(premissas) - compromissos,
    }


def gerar_projecao(meses: int = 12) -> str:
    mes0 = fc.mes_contas_mensais()
    contas = fc.carregar_contas()
    categorias = fc.carregar_categorias()
    premissas = fc.carregar_premissas()
    sem_orcamento = [c.nome for c in categorias if c.orcamento is None and c.entidade == "casa" and c.essencial]
    desde = fc.mes_de_str(premissas.get("parcela_fantasma_desde"))

    serie = [linhas_mes(mes_add(mes0, i), contas, categorias, premissas) for i in range(meses)]
    primeiro_cabe = next((s for s in serie if s["margem_fixa"] >= 0), None)

    out: List[str] = []
    out.append(f"# 🔭 Projeção de Caixa: {mes_abrev(mes0)} a {mes_abrev(serie[-1]['mes'])}")
    out.append("")
    out.append("> [!NOTE]")
    out.append("> Arquivo gerado por `scripts/projecao.py` (roda junto com `scripts/painel.py`). Não edite à mão.")
    out.append("> Fontes: `dados/contas.csv`, `dados/categorias.csv`, `dados/premissas.json`, `dados/sazonais.csv` e `dados/dividas_plano.csv`.")
    if sem_orcamento:
        out.append(f"> **Ainda não inclui:** {', '.join(sem_orcamento)}. Enquanto essas categorias não tiverem orçamento, a sobra abaixo é o que sobra **antes** delas.")
    out.append("")
    out.append("## Resumo")
    out.append("")
    out.append(f"- Parcelas: {fmt_brl(serie[0]['parcelas'])} em {mes_abrev(serie[0]['mes'])} e {fmt_brl(serie[-1]['parcelas'])} em {mes_abrev(serie[-1]['mes'])}.")
    if primeiro_cabe:
        out.append(f"- Os compromissos conhecidos cabem no salário do Bruno a partir de **{mes_abrev(primeiro_cabe['mes'])}** "
                   f"(margem de {fmt_brl(primeiro_cabe['margem_fixa'])}). Daí em diante, a renda da Ari e da loja fica livre.")
    else:
        out.append("- Em nenhum mês do horizonte os compromissos cabem só no salário do Bruno.")
    if desde:
        fant, _ = fc.parcela_fantasma(contas, serie[-1]["mes"], desde)
        out.append(f"- Parcela fantasma: se cada parcela que termina continuar sendo paga para a reserva, em "
                   f"{mes_abrev(serie[-1]['mes'])} isso soma **{fmt_brl(fant)} por mês** de aporte automático.")
    out.append("")
    out.append("## Mês a mês")
    out.append("")
    out.append("| Mês | Parcelas | Compromissos | Sobra conservador | Sobra base | Sobra otimista | Margem do salário do Bruno | O que muda |")
    out.append("| :--- | ---: | ---: | ---: | ---: | ---: | ---: | :--- |")
    for s in serie:
        margem = fmt_brl(s["margem_fixa"]) + (" ⚠️" if s["margem_fixa"] < 0 else "")
        out.append(f"| {mes_abrev(s['mes'])} | {fmt_brl(s['parcelas'])} | {fmt_brl(s['compromissos'])} | "
                   f"{fmt_brl(s['sobra']['conservador'])} | {fmt_brl(s['sobra']['base'])} | {fmt_brl(s['sobra']['otimista'])} | "
                   f"{margem} | {'; '.join(s['notas']) or '-'} |")
    out.append("")
    out.append("Compromissos = contas fixas + contas variáveis estimadas + parcelas + orçamento do dia a dia definido. "
               "Sobra = renda do cenário + entradas sazonais − saídas sazonais − compromissos. "
               "Margem do salário do Bruno = salário − compromissos (negativa = as contas dependem de renda variável).")
    out.append("")

    credores = fc.saldos_credores()
    if credores:
        out.append("## Dívidas familiares")
        out.append("")
        out.append("| Credor | Saldo hoje | Previsão de quitação |")
        out.append("| :--- | ---: | :--- |")
        for cred, saldo in credores.items():
            prev = fc.previsao_quitacao(cred, saldo, mes0)
            txt = mes_abrev(prev) if prev else "Sem previsão: falta um plano em `dados/dividas_plano.csv`"
            out.append(f"| {cred} | {fmt_brl(saldo)} | {txt} |")
        out.append("")
    return "\n".join(out) + "\n"


def main():
    fc.preparar_console()
    ap = argparse.ArgumentParser(description="Projeção de caixa dos próximos meses.")
    ap.add_argument("--meses", type=int, default=12)
    ap.add_argument("--stdout", action="store_true", help="Só imprime, não grava projecao.md")
    args = ap.parse_args()
    texto = gerar_projecao(args.meses)
    if args.stdout:
        print(texto)
    else:
        fc.escrever_texto(fc.REPO_ROOT / "projecao.md", texto)
        print(texto)
        print(f"{fc.GREEN}✓ projecao.md atualizado{fc.RESET}")


if __name__ == "__main__":
    main()
