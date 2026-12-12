#!/usr/bin/env python3
"""
scripts/lancar.py - Registro rápido de gastos, receitas, saldos e projetos.

Exemplos:
    python scripts/lancar.py gasto 35,90 "Almoço em Vinhedo" --categoria "Almoço Bruno" --quem Bruno
    python scripts/lancar.py gasto 7 "Uber Moto envio" --categoria "Envios da loja" --loja
    python scripts/lancar.py gasto 412,30 "Mercado Covabra"            # categoria pela regra (Mercado)
    python scripts/lancar.py receita ari 1800 --obs "Projeto cozinha"   # fontes: bruno, ari, loja, outros
    python scripts/lancar.py saldo "Cofrinho Itaú" 450 --tipo reserva
    python scripts/lancar.py projeto "Cliente Silva" 3500 --status fechado --previsto 2026-12-05 --descricao "Cozinha"
    python scripts/lancar.py categorias                                 # lista categorias e orçamentos

Depois de cada registro o painel é atualizado (use --sem-painel para pular).
"""
from __future__ import annotations

import argparse
import datetime
import sys

import fincore as fc
from fincore import fmt_brl


def hoje() -> str:
    return datetime.date.today().isoformat()


def cmd_gasto(a) -> None:
    valor = fc.parse_num(a.valor)
    if valor is None or valor <= 0:
        sys.exit("Valor inválido. Use, por exemplo, 35,90 ou 35.90")
    categorias = fc.carregar_categorias()
    if a.categoria:
        categoria = fc.resolver_categoria(a.categoria, categorias)
        if not categoria:
            nomes = ", ".join(c.nome for c in categorias)
            sys.exit(f"Categoria '{a.categoria}' não encontrada. Opções: {nomes}")
        entidade = next((c.entidade for c in categorias if c.nome == categoria), "casa")
    else:
        categoria, entidade = fc.classificar(a.descricao)
    if a.loja:
        entidade = "loja"
    elif a.ari:
        entidade = "ari"
    data = a.data or hoje()
    linha = {
        "data": data, "descricao": a.descricao, "valor": fc.fmt_csv(valor), "tipo": "saida",
        "categoria": categoria, "quem": a.quem or "", "entidade": entidade, "conta": a.conta or "",
        "origem": "manual", "id": fc.id_lancamento(data, valor, a.descricao, a.conta or ""),
    }
    gravados, dup = fc.gravar_lancamentos([linha])
    if dup:
        print(f"{fc.YELLOW}⚠ Lançamento igual já existia; nada gravado.{fc.RESET}")
    else:
        print(f"{fc.GREEN}✓ Gasto {fmt_brl(valor)} em '{categoria}' ({entidade}) em {fc.data_br(data)}{fc.RESET}")


def cmd_receita(a) -> None:
    valor = fc.parse_num(a.valor)
    if valor is None or valor <= 0:
        sys.exit("Valor inválido.")
    fonte = fc.chave(a.fonte)
    validas = list(fc.carregar_premissas().get("renda", {}).keys()) + ["outros"]
    if fonte not in validas:
        sys.exit(f"Fonte '{a.fonte}' inválida. Use: {', '.join(validas)}")
    data = a.data or hoje()
    fc.anexar_csv(fc.DADOS / "receitas.csv", [{"data": data, "fonte": fonte, "valor": fc.fmt_csv(valor),
                                               "conta": a.conta or "", "obs": a.obs or ""}], fc.CAMPOS_RECEITA)
    print(f"{fc.GREEN}✓ Receita {fmt_brl(valor)} de '{fonte}' em {fc.data_br(data)}{fc.RESET}")
    if fonte == "loja":
        print(f"{fc.YELLOW}Lembrete: registre o saque também na tabela de saques do shopee.md.{fc.RESET}")


def cmd_saldo(a) -> None:
    valor = fc.parse_num(a.valor)
    if valor is None:
        sys.exit("Valor inválido.")
    anterior = fc.saldos_mais_recentes().get(a.conta, {})
    tipo = a.tipo or anterior.get("tipo") or "corrente"
    titular = a.titular or anterior.get("titular") or ""
    data = a.data or hoje()
    fc.anexar_csv(fc.DADOS / "saldos.csv", [{"data": data, "conta": a.conta, "titular": titular,
                                             "saldo": fc.fmt_csv(valor), "tipo": tipo, "obs": a.obs or ""}], fc.CAMPOS_SALDO)
    print(f"{fc.GREEN}✓ Saldo de '{a.conta}' ({tipo}) = {fmt_brl(valor)} em {fc.data_br(data)}{fc.RESET}")


def cmd_projeto(a) -> None:
    valor = fc.parse_num(a.valor)
    if valor is None:
        sys.exit("Valor inválido.")
    campos = ["cliente", "descricao", "valor_total", "status", "data_prevista", "valor_recebido", "obs"]
    fc.anexar_csv(fc.DADOS / "projetos_ari.csv", [{
        "cliente": a.cliente, "descricao": a.descricao or "", "valor_total": fc.fmt_csv(valor),
        "status": a.status, "data_prevista": a.previsto or "", "valor_recebido": fc.fmt_csv(fc.parse_num(a.recebido) or fc.ZERO),
        "obs": a.obs or ""}], campos)
    print(f"{fc.GREEN}✓ Projeto '{a.cliente}' ({a.status}) de {fmt_brl(valor)}{fc.RESET}")


def cmd_categorias(_a) -> None:
    for c in fc.carregar_categorias():
        orc = fmt_brl(c.orcamento) if c.orcamento is not None else "sem orçamento"
        print(f"- {c.nome} [{c.entidade}{', essencial' if c.essencial else ''}]: {orc}")


def main():
    fc.preparar_console()
    ap = argparse.ArgumentParser(description="Registro rápido de gastos, receitas, saldos e projetos.")
    sub = ap.add_subparsers(dest="cmd", required=True)

    g = sub.add_parser("gasto", help="Registra um gasto do dia a dia")
    g.add_argument("valor")
    g.add_argument("descricao")
    g.add_argument("--categoria")
    g.add_argument("--quem", help="Bruno, Ari ou Casa")
    g.add_argument("--data", help="AAAA-MM-DD (padrão: hoje)")
    g.add_argument("--conta", help="De onde saiu o dinheiro (ex.: Itaú Bruno, Nubank Ari)")
    g.add_argument("--loja", action="store_true", help="Gasto da Loja Shopee (sai do orçamento da casa)")
    g.add_argument("--ari", action="store_true", help="Gasto profissional da Ari (projetos)")
    g.set_defaults(func=cmd_gasto)

    r = sub.add_parser("receita", help="Registra dinheiro que entrou")
    r.add_argument("fonte", help="bruno, ari, loja ou outros")
    r.add_argument("valor")
    r.add_argument("--data")
    r.add_argument("--conta")
    r.add_argument("--obs")
    r.set_defaults(func=cmd_receita)

    s = sub.add_parser("saldo", help="Registra o saldo atual de uma conta")
    s.add_argument("conta")
    s.add_argument("valor")
    s.add_argument("--tipo", choices=["corrente", "reserva", "caixinha"])
    s.add_argument("--titular")
    s.add_argument("--data")
    s.add_argument("--obs")
    s.set_defaults(func=cmd_saldo)

    p = sub.add_parser("projeto", help="Registra um projeto da Ari")
    p.add_argument("cliente")
    p.add_argument("valor")
    p.add_argument("--status", default="proposta", choices=["proposta", "fechado", "em andamento", "recebido", "perdido"])
    p.add_argument("--previsto", help="Data prevista de recebimento (AAAA-MM-DD)")
    p.add_argument("--recebido", default="0")
    p.add_argument("--descricao")
    p.add_argument("--obs")
    p.set_defaults(func=cmd_projeto)

    c = sub.add_parser("categorias", help="Lista as categorias e orçamentos")
    c.set_defaults(func=cmd_categorias)

    for sp in (g, r, s, p):
        sp.add_argument("--sem-painel", action="store_true", help="Não atualiza o painel depois do registro")

    a = ap.parse_args()
    a.func(a)
    if a.cmd != "categorias" and not getattr(a, "sem_painel", False):
        import painel
        painel.gerar()


if __name__ == "__main__":
    main()
