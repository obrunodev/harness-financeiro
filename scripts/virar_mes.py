#!/usr/bin/env python3
"""
scripts/virar_mes.py - Virada de mês segura.

O que faz, nesta ordem:
1. Lista as contas do checklist que não foram marcadas como pagas e as move para
   contas_atrasadas.md (com vencimento e valor), recalculando o TOTAL EM ATRASO.
2. Calcula a parcela de cada acordo no novo mês a partir de dados/contas.csv
   (mês de início + número de parcelas). Não existe contador: rodar de novo não
   "pula" parcela, e uma parcela errada no checklist é corrigida.
3. Tira do checklist (e portanto do total) as contas que terminaram e registra
   em "Contas Quitadas". Avisa última parcela e destinatário especial (ex.: Carol).
4. Inclui no checklist acordos que começam no novo mês.
5. Desmarca os checkboxes, limpa anotações de pagamento e atualiza os meses nos nomes.
6. Arquiva o mês da loja no histórico do shopee.md e abre as tabelas do novo mês.
7. Atualiza dados/estado.json e roda o painel (scripts/painel.py).

Uso:
    python scripts/virar_mes.py --dry-run        # simula e mostra tudo, sem gravar
    python scripts/virar_mes.py                  # vira para o mês seguinte
    python scripts/virar_mes.py --para 2027-01   # vira para um mês específico
    python scripts/virar_mes.py --nao-mover-atrasadas   # não move as não pagas (só avisa)
    python scripts/virar_mes.py --forcar         # ignora a trava contra virada repetida
"""
from __future__ import annotations

import argparse
import datetime
import re
import sys
from typing import Dict, List, Optional, Tuple

import fincore as fc
from fincore import ZERO, fmt_brl, mes_abrev, mes_nome

RE_MES_NOME = re.compile(r"[A-Za-zÀ-ÿ]+/\d{4}")


# ------------------------------------------------------------------------------
# Checklist
# ------------------------------------------------------------------------------

def reescrever_linha(linha: str, alvo, parcela: Optional[Tuple[int, int]]) -> str:
    nova = re.sub(r"^(\s*-\s*)\[(x|X)\]", r"\1[ ]", linha)
    nova = re.sub(r"\s*\*\([^)]*(?:[Pp]ago|[Qq]uitad|débito aut|antecipad)[^)]*\)\*", "", nova)
    nova = re.sub(r"\s*\[FIM\]", "", nova)
    nova = re.sub(r"\(\s*" + RE_MES_NOME.pattern + r"\s*\)", f"({mes_nome(alvo)})", nova)
    nova = re.sub(r"(-\s*)" + RE_MES_NOME.pattern, lambda m: f"{m.group(1)}{mes_nome(alvo)}", nova)
    if parcela:
        nova = re.sub(r"\(\d+/\d+\)", f"({parcela[0]}/{parcela[1]})", nova, count=1)
    if "[Variável]" in nova and "[Confirmar]" not in nova:
        nova = re.sub(r"(`R\$ [\d\.,]+`)", r"\1 [Confirmar]", nova, count=1)
    return nova.rstrip()


def linha_nova_conta(c: fc.Conta, alvo) -> str:
    nome = c.nome
    if c.variavel:
        nome = f"{c.nome} ({mes_nome(alvo)})"
    partes = [f"- [ ] **{nome}**"]
    n = c.parcela_em(alvo)
    if n:
        partes.append(f"({n}/{c.parcelas})")
    if c.variavel:
        partes.append("[Variável]")
    if c.loja:
        partes.append("🛒 [Loja Shopee]")
    valor = f"`{fmt_brl(c.valor)}`" + (" [Confirmar]" if c.variavel else "")
    dia = f"{c.dia:02d}" if c.dia else "[preencher]"
    return " ".join(partes) + f" — {valor} — Vence dia **{dia}**"


def vencimento_txt(item: fc.ItemChecklist, conta: Optional[fc.Conta], mes) -> str:
    dia = conta.dia if conta and conta.dia else None
    if not dia:
        m = re.search(r"Vence dia \*\*(\d{1,2})\*\*", item.linha)
        dia = int(m.group(1)) if m else None
    if dia:
        return f"{dia:02d}/{mes[1]:02d}/{mes[0]}"
    return f"[{mes_nome(mes)}]"


def nome_atraso(item: fc.ItemChecklist, mes) -> str:
    nome = item.nome
    if not RE_MES_NOME.search(nome):
        nome = f"{nome} ({mes_nome(mes)})"
    if item.parcela and f"({item.parcela[0]}/{item.parcela[1]})" not in nome:
        nome = f"{nome} ({item.parcela[0]}/{item.parcela[1]})"
    return nome


# ------------------------------------------------------------------------------
# contas_atrasadas.md
# ------------------------------------------------------------------------------

def adicionar_atrasos(texto: str, linhas_novas: List[str]) -> str:
    linhas = texto.splitlines()
    dentro = False
    idx_total = None
    for i, l in enumerate(linhas):
        if l.startswith("## "):
            dentro = "Painel de Pendências Ativas" in l
            continue
        if dentro and l.strip().startswith("|") and "TOTAL EM ATRASO" in l:
            idx_total = i
            break
    if idx_total is None:
        raise ValueError("Não achei a linha TOTAL EM ATRASO em contas_atrasadas.md")
    linhas[idx_total:idx_total] = linhas_novas
    idx_total += len(linhas_novas)
    total = ZERO
    dentro = False
    for l in linhas[:idx_total]:
        if l.startswith("## "):
            dentro = "Painel de Pendências Ativas" in l
            continue
        if dentro and l.strip().startswith("|"):
            cols = [c.strip() for c in l.strip().strip("|").split("|")]
            if len(cols) >= 3:
                v = fc.parse_brl(cols[2])
                if v is not None:
                    total += v
    linhas[idx_total] = f"| **TOTAL EM ATRASO** | - | **`{fmt_brl(total)}`** | - |"
    return "\n".join(linhas) + "\n"


# ------------------------------------------------------------------------------
# shopee.md
# ------------------------------------------------------------------------------

def _tabela(secao: str) -> List[str]:
    return [l for l in secao.splitlines() if l.strip().startswith("|")]


def _valor_indicador(tabela: List[str], chave_txt: str) -> fc.Decimal:
    for l in tabela:
        if chave_txt in l:
            cols = [c.strip() for c in l.strip().strip("|").split("|")]
            if len(cols) >= 2:
                return fc.parse_brl(cols[1]) or ZERO
    return ZERO


def emoji_categoria(c: fc.Conta) -> str:
    cat = fc.chave(c.categoria)
    if "equip" in cat:
        return "🖨️ Equipamentos"
    if "insumo" in cat:
        return "🧵 Insumos"
    if "acordo" in cat or "divida" in cat:
        return "🛍️ Acordo / Dívida"
    return "📦 Outros"


def arquivar_shopee(texto: str, atual, alvo, contas: List[fc.Conta]) -> str:
    i_res = texto.index("## 📊 Resultado Financeiro do Mês")
    i_cus = texto.index("## 💸 Tabela de Custos e Despesas da Loja")
    i_saq = texto.index("## 💰 Tabela de Saques Depositados da Shopee")
    i_his = texto.index("## 📜 Histórico de Meses Anteriores")
    res = _tabela(texto[i_res:i_cus])
    cus = _tabela(texto[i_cus:i_saq])
    saq = _tabela(texto[i_saq:i_his])
    saques = _valor_indicador(res, "Saques Depositados")
    custos = (_valor_indicador(res, "Custos Operacionais") + _valor_indicador(res, "Parcelas de Equipamentos")
              + _valor_indicador(res, "Acordos"))
    resultado = _valor_indicador(res, "Resultado Real")
    previstos = ZERO
    for l in cus:
        if "TOTAL" in l:
            cols = [c.strip() for c in l.strip().strip("|").split("|")]
            previstos = fc.parse_brl(cols[3]) if len(cols) > 3 else ZERO
    nome_atual = mes_nome(atual)
    arquivo = "\n".join([
        f"### 📅 {nome_atual}",
        f"* **Resumo:** Saques: `{fmt_brl(saques)}` | Custos pagos: `{fmt_brl(custos)}` | Custos previstos: `{fmt_brl(previstos)}` | Lucro Líquido: **`{fmt_brl(resultado)}`**",
        "",
        "<details>",
        f"<summary>Clique para ver detalhes de {nome_atual}</summary>",
        "",
        "#### Custos e Despesas:",
        *cus,
        "",
        "#### Saques Depositados:",
        *saq,
        "",
        "</details>",
        "",
    ])

    loja = [c for c in contas if c.loja and c.ativa_em(alvo)]
    nome_alvo = mes_nome(alvo)
    pend = lambda filtro: ", ".join(f"{c.nome}" + (f" ({c.parcela_em(alvo)}/{c.parcelas})" if c.parcelas else "")
                                    for c in loja if filtro(c)) or "nada previsto"
    linhas_custos = []
    total_prev = ZERO
    for c in sorted(loja, key=lambda x: (x.dia or 99, x.nome)):
        n = c.parcela_em(alvo)
        desc = f"{c.nome} (Parcela {n}/{c.parcelas})" if n else f"{c.nome} (Parcela {nome_alvo.split('/')[0]})"
        if n and n == c.parcelas:
            desc += " [FIM]"
        if n and n == c.parcelas and c.destinatario_final:
            desc += f" — pagar para {c.destinatario_final}"
        data = f"{c.dia:02d}/{alvo[1]:02d}/{alvo[0]}" if c.dia else "[preencher]"
        linhas_custos.append(f"| {data} | {emoji_categoria(c)} | {desc} | `{fmt_brl(c.valor)}` | [Pendente] |")
        total_prev += c.valor
    novo_mes = "\n".join([
        f"## 📊 Resultado Financeiro do Mês ({nome_alvo})",
        "",
        "| Indicador | Valor | Observações |",
        "| :--- | :---: | :--- |",
        "| **(+) Saques Depositados (Shopee)** | `R$ 0,00` | Total acumulado de saques reais depositados |",
        f"| **(-) Custos Operacionais Aportados** | `R$ 0,00` | Pendente: {pend(lambda c: 'equip' not in fc.chave(c.categoria) and 'acordo' not in fc.chave(c.categoria))} |",
        f"| **(-) Parcelas de Equipamentos (3D)** | `R$ 0,00` | Pendente: {pend(lambda c: 'equip' in fc.chave(c.categoria))} |",
        f"| **(-) Acordos / Dívidas da Loja** | `R$ 0,00` | Pendente: {pend(lambda c: 'acordo' in fc.chave(c.categoria))} |",
        "| **(=) Resultado Real Atual da Loja** | **`R$ 0,00`** | Sem saques ou custos pagos registrados até o momento |",
        "",
        "---",
        "",
        f"## 💸 Tabela de Custos e Despesas da Loja ({nome_alvo})",
        "",
        "| Data | Categoria | Descrição do Item | Valor | Pagador / Origem |",
        "| :---: | :--- | :--- | :---: | :--- |",
        *linhas_custos,
        f"| **TOTAL CUSTOS PREVISTOS** | - | - | **`{fmt_brl(total_prev)}`** | - |",
        "",
        "---",
        "",
        f"## 💰 Tabela de Saques Depositados da Shopee ({nome_alvo})",
        "",
        "| Data | Identificação / Pedidos | Valor Depositado | Conta de Destino | Observações |",
        "| :---: | :--- | :---: | :--- | :--- |",
        "| - | - | `R$ 0,00` | - | Sem saques registrados ainda |",
        "| **TOTAL SAQUES** | - | **`R$ 0,00`** | - | - |",
        "",
        "---",
        "",
        "",
    ])
    cab_hist = "## 📜 Histórico de Meses Anteriores"
    resto = texto[i_his + len(cab_hist):].lstrip("\n")
    return texto[:i_res] + novo_mes + cab_hist + "\n\n" + arquivo + "\n" + resto


# ------------------------------------------------------------------------------

def main():
    fc.preparar_console()
    ap = argparse.ArgumentParser(description="Virada de mês segura do harness financeiro.")
    ap.add_argument("--para", help="Mês de destino AAAA-MM (padrão: mês seguinte)")
    ap.add_argument("--mes", help="(legado) nome do mês de destino, ex.: Dezembro")
    ap.add_argument("--ano", type=int, help="(legado) ano do mês de destino")
    ap.add_argument("--dry-run", action="store_true", help="Simula sem gravar")
    ap.add_argument("--nao-mover-atrasadas", action="store_true", help="Não move as não pagas para contas_atrasadas.md")
    ap.add_argument("--forcar", action="store_true", help="Ignora a trava contra virada repetida")
    a = ap.parse_args()

    raiz = fc.REPO_ROOT
    texto_cm = fc.ler_texto(raiz / "contas_mensais.md")
    atual = fc.mes_contas_mensais(texto_cm)
    if a.para:
        alvo = fc.mes_de_str(a.para)
    elif a.mes and a.ano:
        alvo = fc.mes_de_nome(f"{a.mes}/{a.ano}")
    else:
        alvo = fc.mes_add(atual, 1)
    if not alvo:
        sys.exit("Mês de destino inválido.")
    modo = "SIMULAÇÃO (--dry-run)" if a.dry_run else "APLICAR"
    print(f"{fc.BOLD}📅 Mês atual: {mes_nome(atual)}  →  🚀 Destino: {mes_nome(alvo)}  [{modo}]{fc.RESET}\n")

    if alvo <= atual and not a.forcar:
        sys.exit(f"{fc.RED}O destino ({mes_nome(alvo)}) não é posterior ao mês atual. Use --forcar se for intencional.{fc.RESET}")
    estado = fc.ler_json(fc.DADOS / "estado.json", {}) or {}
    ultima = (estado.get("ultima_virada") or {}).get("em")
    if ultima and not a.forcar and not a.dry_run:
        dias = (datetime.date.today() - datetime.date.fromisoformat(ultima)).days
        if dias < 15:
            sys.exit(f"{fc.RED}A última virada foi há {dias} dia(s) ({ultima}). Para evitar virar duas vezes, "
                     f"confira e use --forcar se for mesmo o caso.{fc.RESET}")

    contas = fc.carregar_contas()
    checklist = fc.ler_checklist(texto_cm)
    linhas = texto_cm.splitlines()
    remover = set()
    atrasos: List[str] = []
    quitadas: List[str] = []
    alertas: List[str] = []
    avisos: List[str] = []
    presentes = set()

    for item in checklist:
        conta = fc.achar_conta(contas, item.nome)
        if conta:
            presentes.add(conta.id)
        if not item.pago:
            conf = " [Confirmar]" if "[Confirmar]" in item.linha else ""
            atrasos.append(f"| **{nome_atraso(item, atual)}** | {vencimento_txt(item, conta, atual)} | `{fmt_brl(item.valor)}`{conf} | "
                           f"Não marcada como paga até a virada para {mes_nome(alvo)} |")
        if conta:
            if not conta.ativa_em(alvo):
                remover.add(item.idx)
                ultima_p = f"({conta.parcelas}/{conta.parcelas})" if conta.parcelas else "fim do prazo"
                obs = "Quitado" if item.pago else "Última parcela não paga: foi para contas_atrasadas.md"
                quitadas.append(f"| {conta.nome} | {mes_abrev(atual)} | `{fmt_brl(conta.valor)}` | {obs} {ultima_p} |")
                alertas.append(f"🎉 {conta.nome} terminou em {mes_abrev(atual)} e sai do checklist (−{fmt_brl(conta.valor)}/mês).")
                continue
            n = conta.parcela_em(alvo)
            parcela = (n, conta.parcelas) if n else None
            if parcela and item.parcela and item.parcela[0] + 1 != n:
                avisos.append(f"{conta.nome}: o checklist dizia ({item.parcela[0]}/{item.parcela[1]}); pelo início em "
                              f"dados/contas.csv a parcela de {mes_abrev(alvo)} é ({n}/{conta.parcelas}). Corrigido.")
            if n and n == conta.parcelas:
                alertas.append(f"⚠️ ÚLTIMA PARCELA em {mes_abrev(alvo)}: {conta.nome} ({n}/{conta.parcelas}).")
                if conta.destinatario_final:
                    alertas.append(f"🚨 {conta.nome}: a última parcela deve ser paga para {conta.destinatario_final.upper()}.")
            elif not n and conta.fim_efetivo == alvo:
                alertas.append(f"⚠️ ÚLTIMO MÊS de {conta.nome} em {mes_abrev(alvo)}.")
            linhas[item.idx] = reescrever_linha(item.linha, alvo, parcela)
        else:
            avisos.append(f"{item.nome}: sem cadastro em dados/contas.csv (parcela avançada pelo checklist).")
            parcela = None
            if item.parcela:
                n, m = item.parcela[0] + 1, item.parcela[1]
                if n > m:
                    remover.add(item.idx)
                    quitadas.append(f"| {fc.nome_base(item.nome)} | {mes_abrev(atual)} | `{fmt_brl(item.valor)}` | Quitado ({m}/{m}) |")
                    alertas.append(f"🎉 {item.nome} terminou e sai do checklist.")
                    continue
                parcela = (n, m)
            linhas[item.idx] = reescrever_linha(item.linha, alvo, parcela)

    novas_parceladas = []
    novas_fixas = []
    for c in contas:
        if c.id in presentes or not c.ativa_em(alvo):
            continue
        if c.inicio == alvo or (c.eh_parcelada and c.inicio and c.inicio <= alvo):
            (novas_parceladas if c.eh_parcelada else novas_fixas).append(linha_nova_conta(c, alvo))
            alertas.append(f"➕ {c.nome} entra no checklist em {mes_abrev(alvo)}.")
        elif not c.eh_parcelada:
            avisos.append(f"{c.nome} está em dados/contas.csv mas não no checklist. Se foi cancelada, coloque fim no CSV.")

    print(f"{fc.CYAN}{fc.BOLD}--- Contas não marcadas como pagas em {mes_nome(atual)} ---{fc.RESET}")
    if atrasos:
        for l in atrasos:
            print("  • " + l.split("|")[1].strip().replace("**", "") + " — " + l.split("|")[3].strip())
        destino = "serão movidas para contas_atrasadas.md" if not a.nao_mover_atrasadas else "NÃO serão movidas (--nao-mover-atrasadas)"
        print(f"  → {len(atrasos)} contas {destino}. Se alguma foi paga, marque [x] no checklist antes de aplicar.")
    else:
        print("  ✓ Todas pagas.")
    print(f"\n{fc.CYAN}{fc.BOLD}--- Alertas ---{fc.RESET}")
    for l in alertas or ["✓ Nenhum alerta."]:
        print("  • " + l)
    if avisos:
        print(f"\n{fc.YELLOW}{fc.BOLD}--- Avisos ---{fc.RESET}")
        for l in avisos:
            print("  • " + l)

    if a.dry_run:
        print(f"\n{fc.YELLOW}[DRY-RUN] Nada foi gravado.{fc.RESET}")
        return

    # contas_mensais.md
    for idx in sorted(remover, reverse=True):
        del linhas[idx]
    texto_novo = "\n".join(linhas) + "\n"
    texto_novo = re.sub(r"## 📈 Contas de [A-Za-zÀ-ÿ]+/\d{4}", f"## 📈 Contas de {mes_nome(alvo)}", texto_novo, count=1)

    def inserir_na_secao(texto: str, prefixo_secao: str, novas: List[str]) -> str:
        if not novas:
            return texto
        ls = texto.splitlines()
        ini = next((i for i, l in enumerate(ls) if l.startswith(prefixo_secao)), None)
        if ini is None:
            return texto
        fim = ini + 1
        while fim < len(ls) and (fc.RE_ITEM.match(ls[fim]) or not ls[fim].strip() and fim + 1 < len(ls) and fc.RE_ITEM.match(ls[fim + 1])):
            fim += 1
        ls[fim:fim] = novas
        return "\n".join(ls) + "\n"

    texto_novo = inserir_na_secao(texto_novo, "### ⏳ 2.", novas_parceladas)
    texto_novo = inserir_na_secao(texto_novo, "### 🔄 1.", novas_fixas)
    if quitadas and "## 🏁 Contas Quitadas" in texto_novo:
        texto_novo = texto_novo.rstrip("\n") + "\n" + "\n".join(quitadas) + "\n"
    fc.escrever_texto(raiz / "contas_mensais.md", texto_novo)
    print(f"\n{fc.GREEN}✓ contas_mensais.md virado para {mes_nome(alvo)}{fc.RESET}")

    if atrasos and not a.nao_mover_atrasadas:
        ca = fc.ler_texto(raiz / "contas_atrasadas.md")
        fc.escrever_texto(raiz / "contas_atrasadas.md", adicionar_atrasos(ca, atrasos))
        print(f"{fc.GREEN}✓ {len(atrasos)} contas movidas para contas_atrasadas.md{fc.RESET}")

    sh = fc.ler_texto(raiz / "shopee.md")
    fc.escrever_texto(raiz / "shopee.md", arquivar_shopee(sh, atual, alvo, contas))
    print(f"{fc.GREEN}✓ shopee.md: {mes_nome(atual)} arquivado, {mes_nome(alvo)} aberto{fc.RESET}")

    estado["ultima_virada"] = {"de": fc.mes_str(atual), "para": fc.mes_str(alvo), "em": datetime.date.today().isoformat()}
    fc.escrever_json(fc.DADOS / "estado.json", estado)

    import painel
    painel.gerar()

    print(f"\n{fc.BOLD}🏁 Virada mecânica concluída.{fc.RESET} Próximos passos:")
    print("  1. Conferir as contas variáveis do novo mês (água, energia, DAS) e trocar as estimativas pelo valor da fatura.")
    print("  2. Reescrever o diagnóstico e os alertas em planejamento.md (o cabeçalho de mês de lá é atualizado à mão, de propósito).")
    print("  3. Rodar: python scripts/audit.py")


if __name__ == "__main__":
    main()
