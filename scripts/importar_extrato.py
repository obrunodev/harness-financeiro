#!/usr/bin/env python3
"""
scripts/importar_extrato.py - Importa extrato bancário (CSV ou OFX) para dados/lancamentos/.

Cada transação vira um lançamento no arquivo do mês dela, com categoria sugerida pelas
regras de dados/regras_categoria.csv. O que não casar com nenhuma regra fica como
"A classificar". Transações repetidas (mesma data, valor, descrição e conta) são ignoradas,
então dá para importar o mesmo extrato mais de uma vez sem duplicar.

Uso:
    python scripts/importar_extrato.py extrato.ofx --conta "Itaú Bruno" --quem Bruno
    python scripts/importar_extrato.py nubank.csv --conta "Nubank Ari" --quem Ari --cartao
    python scripts/importar_extrato.py extrato.csv --conta "Mercado Pago" --dry-run

CSV: o script procura colunas de data, descrição e valor pelo nome do cabeçalho
(data/date, descrição/histórico/lançamento/title, valor/amount). Se não achar, informe
--col-data, --col-desc e --col-valor. Em extrato de conta, valor negativo = saída.
Em fatura de cartão (--cartao), valor positivo = gasto.
"""
from __future__ import annotations

import argparse
import csv
import io
import re
import sys
from decimal import Decimal
from pathlib import Path
from typing import Dict, List, Optional

import fincore as fc
from fincore import fmt_brl

NOMES_DATA = ["data", "date", "data lancamento", "data do lancamento", "data movimento", "dt"]
NOMES_DESC = ["descricao", "historico", "lancamento", "title", "estabelecimento", "detalhe", "memo", "description"]
NOMES_VALOR = ["valor", "amount", "valor (r$)", "valor r$", "quantia", "montante"]


def ler_arquivo_texto(path: Path) -> str:
    bruto = path.read_bytes()
    for enc in ("utf-8-sig", "cp1252", "latin-1"):
        try:
            return bruto.decode(enc)
        except UnicodeDecodeError:
            continue
    return bruto.decode("utf-8", errors="replace")


def normalizar_data(txt: str) -> Optional[str]:
    txt = (txt or "").strip()
    m = re.match(r"^(\d{4})-(\d{2})-(\d{2})", txt)
    if m:
        return f"{m.group(1)}-{m.group(2)}-{m.group(3)}"
    m = re.match(r"^(\d{1,2})/(\d{1,2})/(\d{2,4})", txt)
    if m:
        ano = m.group(3)
        ano = ("20" + ano) if len(ano) == 2 else ano
        return f"{ano}-{int(m.group(2)):02d}-{int(m.group(1)):02d}"
    m = re.match(r"^(\d{4})(\d{2})(\d{2})", txt)
    if m:
        return f"{m.group(1)}-{m.group(2)}-{m.group(3)}"
    return None


def ler_ofx(texto: str) -> List[Dict]:
    transacoes = []
    for bloco in re.findall(r"<STMTTRN>(.*?)(?:</STMTTRN>|(?=<STMTTRN>)|</BANKTRANLIST>)", texto, re.S | re.I):
        def campo(nome):
            m = re.search(rf"<{nome}>([^<\r\n]*)", bloco, re.I)
            return m.group(1).strip() if m else ""
        valor = fc.parse_num(campo("TRNAMT").replace(",", "."))
        data = normalizar_data(campo("DTPOSTED"))
        desc = campo("MEMO") or campo("NAME")
        if valor is None or not data:
            continue
        transacoes.append({"data": data, "descricao": desc, "valor": valor})
    return transacoes


def achar_coluna(cabecalho: List[str], candidatos: List[str], explicito: Optional[str]) -> Optional[str]:
    if explicito:
        return explicito if explicito in cabecalho else None
    normal = {fc.chave(c): c for c in cabecalho}
    for cand in candidatos:
        if cand in normal:
            return normal[cand]
    for cand in candidatos:
        for k, original in normal.items():
            if k.startswith(cand):
                return original
    return None


def ler_csv_extrato(texto: str, a) -> List[Dict]:
    amostra = texto[:4096]
    try:
        dialeto = csv.Sniffer().sniff(amostra, delimiters=",;\t")
    except csv.Error:
        dialeto = csv.excel
        dialeto.delimiter = ";" if amostra.count(";") > amostra.count(",") else ","
    leitor = csv.DictReader(io.StringIO(texto), dialect=dialeto)
    cab = [c for c in (leitor.fieldnames or []) if c]
    c_data = achar_coluna(cab, NOMES_DATA, a.col_data)
    c_desc = achar_coluna(cab, NOMES_DESC, a.col_desc)
    c_valor = achar_coluna(cab, NOMES_VALOR, a.col_valor)
    if not (c_data and c_desc and c_valor):
        sys.exit(f"Não identifiquei as colunas (data={c_data}, descrição={c_desc}, valor={c_valor}). "
                 f"Cabeçalho encontrado: {cab}. Use --col-data, --col-desc e --col-valor.")
    transacoes = []
    for row in leitor:
        data = normalizar_data(row.get(c_data, ""))
        valor = fc.parse_num(row.get(c_valor, ""))
        if not data or valor is None:
            continue
        transacoes.append({"data": data, "descricao": (row.get(c_desc) or "").strip(), "valor": valor})
    return transacoes


def main():
    fc.preparar_console()
    ap = argparse.ArgumentParser(description="Importa extrato (CSV/OFX) para dados/lancamentos/.")
    ap.add_argument("arquivo")
    ap.add_argument("--conta", required=True, help="Nome da conta de origem (ex.: 'Itaú Bruno')")
    ap.add_argument("--quem", default="", help="Bruno, Ari ou Casa")
    ap.add_argument("--cartao", action="store_true", help="Fatura de cartão: valor positivo = gasto")
    ap.add_argument("--formato", choices=["auto", "csv", "ofx"], default="auto")
    ap.add_argument("--col-data")
    ap.add_argument("--col-desc")
    ap.add_argument("--col-valor")
    ap.add_argument("--dry-run", action="store_true", help="Mostra o que seria importado sem gravar")
    ap.add_argument("--sem-painel", action="store_true")
    a = ap.parse_args()

    path = Path(a.arquivo)
    if not path.exists():
        sys.exit(f"Arquivo não encontrado: {path}")
    texto = ler_arquivo_texto(path)
    formato = a.formato
    if formato == "auto":
        formato = "ofx" if ("<OFX>" in texto.upper() or path.suffix.lower() == ".ofx") else "csv"
    transacoes = ler_ofx(texto) if formato == "ofx" else ler_csv_extrato(texto, a)
    if not transacoes:
        sys.exit("Nenhuma transação encontrada no arquivo.")

    regras = fc.carregar_regras()
    novos = []
    for t in transacoes:
        valor: Decimal = t["valor"]
        if a.cartao:
            tipo = "saida" if valor > 0 else "entrada"
        else:
            tipo = "saida" if valor < 0 else "entrada"
        categoria, entidade = fc.classificar(t["descricao"], regras)
        if tipo == "entrada" and categoria not in ("Transferências internas",):
            categoria = "Receitas"
        valor_abs = abs(valor)
        novos.append({
            "data": t["data"], "descricao": t["descricao"], "valor": fc.fmt_csv(valor_abs), "tipo": tipo,
            "categoria": categoria, "quem": a.quem, "entidade": entidade, "conta": a.conta,
            "origem": f"extrato:{path.name}", "id": fc.id_lancamento(t["data"], valor if not a.cartao else -valor, t["descricao"], a.conta),
        })

    a_classificar = [n for n in novos if n["categoria"] == "A classificar"]
    saidas = sum((fc.parse_num(n["valor"]) for n in novos if n["tipo"] == "saida"), fc.ZERO)
    entradas = sum((fc.parse_num(n["valor"]) for n in novos if n["tipo"] == "entrada"), fc.ZERO)
    print(f"{len(novos)} transações lidas ({formato}): saídas {fmt_brl(saidas)}, entradas {fmt_brl(entradas)}")
    print(f"{len(a_classificar)} ficaram como 'A classificar'.")
    if a.dry_run:
        for n in novos[:40]:
            print(f"  {n['data']}  {n['tipo']:<7} {fmt_brl(fc.parse_num(n['valor'])):>14}  {n['categoria']:<26} {n['descricao'][:50]}")
        print("[DRY-RUN] Nada gravado.")
        return
    gravados, dup = fc.gravar_lancamentos(novos)
    print(f"{fc.GREEN}✓ {gravados} lançamentos gravados; {dup} já existiam e foram ignorados.{fc.RESET}")
    if entradas:
        print(f"{fc.YELLOW}Entradas importadas ficam na categoria 'Receitas'. Salário, projeto e saque da loja devem ir também "
              f"para dados/receitas.csv (python scripts/lancar.py receita ...).{fc.RESET}")
    if a_classificar:
        print("Para classificar: edite a coluna 'categoria' no CSV do mês ou crie uma regra em dados/regras_categoria.csv.")
    if not a.sem_painel:
        import painel
        painel.gerar()


if __name__ == "__main__":
    main()
