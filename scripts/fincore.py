#!/usr/bin/env python3
"""
scripts/fincore.py - Núcleo compartilhado do harness financeiro.

Tudo o que mais de um script precisa mora aqui: leitura de valores em reais,
aritmética de meses, os arquivos de dados (dados/*.csv e dados/premissas.json),
o checklist de contas_mensais.md, os blocos gerados nos .md
(<!-- painel:NOME:inicio --> ... <!-- painel:NOME:fim -->) e as métricas
consolidadas (sobra, degrau da escada, parcela fantasma, previsão de dívidas).

Usa só a biblioteca padrão do Python (3.8+), para rodar igual no Windows e no Linux.
"""
from __future__ import annotations

import csv
import json
import os
import re
import sys
import unicodedata
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from pathlib import Path
from typing import Dict, List, Optional, Tuple

REPO_ROOT = Path(__file__).resolve().parent.parent
DADOS = REPO_ROOT / "dados"
LANCAMENTOS_DIR = DADOS / "lancamentos"

ZERO = Decimal("0.00")
Mes = Tuple[int, int]

MESES_PT = ["Janeiro", "Fevereiro", "Março", "Abril", "Maio", "Junho",
            "Julho", "Agosto", "Setembro", "Outubro", "Novembro", "Dezembro"]
MESES_ABREV = ["Jan", "Fev", "Mar", "Abr", "Mai", "Jun", "Jul", "Ago", "Set", "Out", "Nov", "Dez"]

GREEN = "\033[92m"
RED = "\033[91m"
YELLOW = "\033[93m"
CYAN = "\033[96m"
BOLD = "\033[1m"
RESET = "\033[0m"

DEGRAUS = [
    "Apagar incêndios",
    "Mini-reserva",
    "Dívidas com plano",
    "Reserva completa",
    "Objetivos e longo prazo",
]

CAMPOS_LANCAMENTO = ["data", "descricao", "valor", "tipo", "categoria", "quem", "entidade", "conta", "origem", "id"]
CAMPOS_RECEITA = ["data", "fonte", "valor", "conta", "obs"]
CAMPOS_SALDO = ["data", "conta", "titular", "saldo", "tipo", "obs"]


# ==============================================================================
# CONSOLE E TEXTO
# ==============================================================================

def preparar_console() -> None:
    """UTF-8 na saída e cores ANSI no terminal do Windows."""
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
        except Exception:
            pass
    if os.name == "nt":
        os.system("")


def sem_acento(texto: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", texto) if unicodedata.category(c) != "Mn")


def chave(texto: str) -> str:
    """Forma normalizada para comparar nomes (sem acento, minúsculas, espaços simples)."""
    return re.sub(r"\s+", " ", sem_acento(texto or "")).casefold().strip()


def ler_texto(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def escrever_texto(path: Path, texto: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(texto)


# ==============================================================================
# DINHEIRO
# ==============================================================================

def parse_brl(texto: Optional[str]) -> Optional[Decimal]:
    """Lê 'R$ 1.840,00', '- R$ 429,88' ou '1.840,00' (formato dos .md)."""
    if not texto:
        return None
    m = re.search(r"(-\s*)?R\$\s*([\d\.,]+)", texto)
    if m:
        try:
            val = Decimal(m.group(2).replace(".", "").replace(",", "."))
            return -val if m.group(1) else val
        except InvalidOperation:
            return None
    m = re.search(r"(-\s*)?(\d+(?:\.\d{3})*,\d{2}|\d+,\d{2})", texto)
    if m:
        try:
            val = Decimal(m.group(2).replace(".", "").replace(",", "."))
            return -val if m.group(1) else val
        except InvalidOperation:
            return None
    return None


def parse_num(texto: Optional[str]) -> Optional[Decimal]:
    """Lê números dos CSV: '1840', '1840.00', '1840,00', '1.840,00', '-25.90'. Vazio -> None."""
    if texto is None:
        return None
    s = str(texto).strip().replace("R$", "").replace(" ", "").replace(" ", "")
    if not s:
        return None
    neg = s.startswith("-")
    s = s.lstrip("-+")
    if "," in s and "." in s:
        if s.rfind(",") > s.rfind("."):
            s = s.replace(".", "").replace(",", ".")
        else:
            s = s.replace(",", "")
    elif "," in s:
        s = s.replace(",", ".")
    try:
        val = Decimal(s)
    except InvalidOperation:
        return None
    return -val if neg else val


def q2(valor: Decimal) -> Decimal:
    return valor.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def fmt_brl(valor: Optional[Decimal]) -> str:
    """Decimal -> 'R$ 1.234,56' (negativo: '- R$ 1.234,56')."""
    if valor is None:
        return "R$ 0,00"
    valor = q2(valor)
    sinal = "- " if valor < 0 else ""
    inteiro, dec = f"{abs(valor):.2f}".split(".")
    grupos = []
    while len(inteiro) > 3:
        grupos.insert(0, inteiro[-3:])
        inteiro = inteiro[:-3]
    grupos.insert(0, inteiro)
    return f"{sinal}R$ {'.'.join(grupos)},{dec}"


def fmt_csv(valor: Decimal) -> str:
    return f"{q2(valor):.2f}"


# ==============================================================================
# MESES
# ==============================================================================

def mes_de_str(texto: Optional[str]) -> Optional[Mes]:
    """'2026-11', '2026-11-05' ou '11/2026' -> (2026, 11)."""
    if not texto:
        return None
    texto = texto.strip()
    m = re.match(r"^(\d{4})-(\d{1,2})", texto)
    if m:
        return int(m.group(1)), int(m.group(2))
    m = re.match(r"^(\d{1,2})/(\d{4})$", texto)
    if m:
        return int(m.group(2)), int(m.group(1))
    m = re.match(r"^\d{1,2}/(\d{1,2})/(\d{4})$", texto)
    if m:
        return int(m.group(2)), int(m.group(1))
    return None


def mes_str(mes: Mes) -> str:
    return f"{mes[0]:04d}-{mes[1]:02d}"


def mes_add(mes: Mes, n: int) -> Mes:
    total = mes[0] * 12 + (mes[1] - 1) + n
    return total // 12, total % 12 + 1


def mes_diff(a: Mes, b: Mes) -> int:
    """Quantos meses de a até b."""
    return (b[0] - a[0]) * 12 + (b[1] - a[1])


def mes_nome(mes: Mes) -> str:
    return f"{MESES_PT[mes[1] - 1]}/{mes[0]}"


def mes_abrev(mes: Mes) -> str:
    return f"{MESES_ABREV[mes[1] - 1]}/{str(mes[0])[2:]}"


def mes_de_nome(texto: str) -> Optional[Mes]:
    """'Novembro/2026' -> (2026, 11)."""
    m = re.match(r"\s*([A-Za-zÀ-ÿ]+)\s*/\s*(\d{4})", texto or "")
    if not m:
        return None
    alvo = chave(m.group(1))
    for i, nome in enumerate(MESES_PT):
        if chave(nome) == alvo:
            return int(m.group(2)), i + 1
    return None


def data_br(iso: str) -> str:
    m = re.match(r"^(\d{4})-(\d{2})-(\d{2})", iso or "")
    return f"{m.group(3)}/{m.group(2)}/{m.group(1)}" if m else (iso or "")


# ==============================================================================
# ARQUIVOS DE DADOS
# ==============================================================================

def ler_csv(path: Path) -> List[Dict[str, str]]:
    if not path.exists():
        return []
    with open(path, encoding="utf-8-sig", newline="") as f:
        linhas = []
        for row in csv.DictReader(f):
            limpa = {(k or "").strip(): (v or "").strip() for k, v in row.items() if k is not None}
            if any(limpa.values()):
                linhas.append(limpa)
        return linhas


def escrever_csv(path: Path, linhas: List[Dict[str, str]], campos: List[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=campos, lineterminator="\n", extrasaction="ignore")
        w.writeheader()
        for linha in linhas:
            w.writerow({k: linha.get(k, "") for k in campos})


def anexar_csv(path: Path, linhas: List[Dict[str, str]], campos: List[str]) -> None:
    existentes = ler_csv(path)
    escrever_csv(path, existentes + linhas, campos)


def ler_json(path: Path, padrao=None):
    if not path.exists():
        return padrao
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def escrever_json(path: Path, dados) -> None:
    escrever_texto(path, json.dumps(dados, ensure_ascii=False, indent=2) + "\n")


def eh_sim(texto: Optional[str]) -> bool:
    return chave(texto or "") in ("s", "sim", "y", "yes", "true", "1", "x")


# ------------------------------------------------------------------------------
# Contas (dados/contas.csv)
# ------------------------------------------------------------------------------

@dataclass
class Conta:
    id: str
    nome: str
    tipo: str              # fixa | variavel | parcelada | temporaria
    valor: Decimal
    dia: Optional[int]
    inicio: Optional[Mes]
    parcelas: Optional[int]
    fim: Optional[Mes]
    categoria: str
    entidade: str          # casa | loja | ari
    essencial: bool
    destinatario_final: str
    obs: str

    @property
    def eh_parcelada(self) -> bool:
        return self.tipo in ("parcelada", "temporaria")

    @property
    def variavel(self) -> bool:
        return self.tipo == "variavel"

    @property
    def loja(self) -> bool:
        return self.entidade == "loja"

    @property
    def fim_efetivo(self) -> Optional[Mes]:
        if self.fim:
            return self.fim
        if self.inicio and self.parcelas:
            return mes_add(self.inicio, self.parcelas - 1)
        return None

    def ativa_em(self, mes: Mes) -> bool:
        if self.inicio and mes < self.inicio:
            return False
        fe = self.fim_efetivo
        if fe and mes > fe:
            return False
        return True

    def parcela_em(self, mes: Mes) -> Optional[int]:
        if self.inicio and self.parcelas:
            return mes_diff(self.inicio, mes) + 1
        return None


def carregar_contas() -> List[Conta]:
    contas = []
    for r in ler_csv(DADOS / "contas.csv"):
        dia = r.get("dia", "")
        parcelas = r.get("parcelas", "")
        contas.append(Conta(
            id=r.get("id", ""),
            nome=r.get("nome", ""),
            tipo=chave(r.get("tipo", "fixa")),
            valor=parse_num(r.get("valor")) or ZERO,
            dia=int(dia) if dia.isdigit() else None,
            inicio=mes_de_str(r.get("inicio")),
            parcelas=int(parcelas) if parcelas.isdigit() else None,
            fim=mes_de_str(r.get("fim")),
            categoria=r.get("categoria", ""),
            entidade=chave(r.get("entidade", "casa")) or "casa",
            essencial=eh_sim(r.get("essencial")),
            destinatario_final=r.get("destinatario_final", ""),
            obs=r.get("obs", ""),
        ))
    return contas


RE_MES_NO_NOME = re.compile(r"\s*[\(\-–]\s*[A-Za-zÀ-ÿ]+/\d{4}\s*\)?")


def nome_base(nome: str) -> str:
    """'Água DAE (Novembro/2026)' -> 'Água DAE'; 'DAS (MEI) - Novembro/2026' -> 'DAS (MEI)'."""
    nome = RE_MES_NO_NOME.sub("", nome or "")
    nome = re.sub(r"\(\d+/\d+\)", "", nome)
    return re.sub(r"\s+", " ", nome).strip(" -")


def achar_conta(contas: List[Conta], nome: str) -> Optional[Conta]:
    k = chave(nome_base(nome))
    for c in contas:
        if k in (chave(c.nome), chave(c.id)):
            return c
    for c in contas:
        kc = chave(c.nome)
        if k.startswith(kc) or kc.startswith(k):
            return c
    return None


# ------------------------------------------------------------------------------
# Categorias, premissas, lançamentos, receitas, saldos, sazonais, planos de dívida
# ------------------------------------------------------------------------------

@dataclass
class Categoria:
    nome: str
    orcamento: Optional[Decimal]
    essencial: bool
    entidade: str
    obs: str


def carregar_categorias() -> List[Categoria]:
    return [Categoria(
        nome=r.get("categoria", ""),
        orcamento=parse_num(r.get("orcamento")),
        essencial=eh_sim(r.get("essencial")),
        entidade=chave(r.get("entidade", "casa")) or "casa",
        obs=r.get("obs", ""),
    ) for r in ler_csv(DADOS / "categorias.csv")]


PREMISSAS_PADRAO = {
    "renda": {},
    "das_regularizado": False,
    "parcela_fantasma_desde": None,
    "mini_reserva_meses": 1,
    "meta_reserva_meses": 6,
    "regra_alocacao": {"dividas": 0.5, "reserva": 0.3, "sonhos": 0.2},
    "limite_compra_espera_48h": 300,
}


def carregar_premissas() -> dict:
    dados = dict(PREMISSAS_PADRAO)
    dados.update(ler_json(DADOS / "premissas.json", {}) or {})
    return dados


def renda_por_cenario(premissas: dict, cenario: str) -> Decimal:
    total = ZERO
    for fonte in premissas.get("renda", {}).values():
        total += Decimal(str(fonte.get(cenario, fonte.get("base", 0))))
    return total


def renda_fixa(premissas: dict) -> Decimal:
    total = ZERO
    for fonte in premissas.get("renda", {}).values():
        if fonte.get("tipo") == "fixa":
            total += Decimal(str(fonte.get("base", 0)))
    return total


@dataclass
class Lancamento:
    data: str
    descricao: str
    valor: Decimal
    tipo: str
    categoria: str
    quem: str
    entidade: str
    conta: str
    origem: str
    id: str


def arquivo_lancamentos(mes: Mes) -> Path:
    return LANCAMENTOS_DIR / f"{mes_str(mes)}.csv"


def carregar_lancamentos(mes: Mes) -> List[Lancamento]:
    saida = []
    for r in ler_csv(arquivo_lancamentos(mes)):
        valor = parse_num(r.get("valor")) or ZERO
        tipo = chave(r.get("tipo", "")) or ("entrada" if valor < 0 else "saida")
        saida.append(Lancamento(
            data=r.get("data", ""), descricao=r.get("descricao", ""), valor=abs(valor), tipo=tipo,
            categoria=r.get("categoria", "") or "A classificar", quem=r.get("quem", ""),
            entidade=chave(r.get("entidade", "casa")) or "casa", conta=r.get("conta", ""),
            origem=r.get("origem", ""), id=r.get("id", ""),
        ))
    return saida


def carregar_receitas() -> List[Dict]:
    saida = []
    for r in ler_csv(DADOS / "receitas.csv"):
        mes = mes_de_str(r.get("data"))
        valor = parse_num(r.get("valor"))
        if mes and valor is not None:
            saida.append({"data": r.get("data", ""), "mes": mes, "fonte": chave(r.get("fonte", "outros")),
                          "valor": valor, "conta": r.get("conta", ""), "obs": r.get("obs", "")})
    return saida


def receitas_por_mes_e_fonte() -> Dict[Tuple[Mes, str], Decimal]:
    acum: Dict[Tuple[Mes, str], Decimal] = {}
    for r in carregar_receitas():
        k = (r["mes"], r["fonte"])
        acum[k] = acum.get(k, ZERO) + r["valor"]
    return acum


def carregar_saldos() -> List[Dict]:
    saida = []
    for r in ler_csv(DADOS / "saldos.csv"):
        valor = parse_num(r.get("saldo"))
        if valor is None:
            continue
        saida.append({"data": r.get("data", ""), "conta": r.get("conta", ""), "titular": r.get("titular", ""),
                      "saldo": valor, "tipo": chave(r.get("tipo", "corrente")) or "corrente", "obs": r.get("obs", "")})
    return saida


def saldos_mais_recentes(ate: Optional[str] = None) -> Dict[str, Dict]:
    """Último saldo de cada conta (opcionalmente até uma data ISO, inclusive)."""
    ultimos: Dict[str, Dict] = {}
    for r in sorted(carregar_saldos(), key=lambda x: x["data"]):
        if ate and r["data"] > ate:
            continue
        ultimos[r["conta"]] = r
    return ultimos


def carregar_sazonais() -> List[Dict]:
    saida = []
    for r in ler_csv(DADOS / "sazonais.csv"):
        mes_txt = r.get("mes", "")
        saida.append({
            "mes": mes_txt,
            "descricao": r.get("descricao", ""),
            "valor": parse_num(r.get("valor")),
            "tipo": chave(r.get("tipo", "saida")) or "saida",
            "confirmado": eh_sim(r.get("confirmado")),
            "obs": r.get("obs", ""),
        })
    return saida


def sazonais_do_mes(mes: Mes) -> List[Dict]:
    """Sazonal com mes='12' vale todo dezembro; com mes='2026-12' só naquele ano."""
    saida = []
    for s in carregar_sazonais():
        txt = s["mes"].strip()
        if re.match(r"^\d{4}-\d{1,2}$", txt):
            if mes_de_str(txt) == mes:
                saida.append(s)
        elif txt.isdigit() and int(txt) == mes[1]:
            saida.append(s)
    return saida


def carregar_planos_divida() -> List[Dict]:
    saida = []
    for r in ler_csv(DADOS / "dividas_plano.csv"):
        saida.append({"credor": r.get("credor", ""), "valor_mensal": parse_num(r.get("valor_mensal")) or ZERO,
                      "inicio": mes_de_str(r.get("inicio")), "fim": mes_de_str(r.get("fim")), "obs": r.get("obs", "")})
    return saida


def previsao_quitacao(credor: str, saldo: Decimal, mes_inicial: Mes, limite_meses: int = 240) -> Optional[Mes]:
    """Simula os planos de pagamento (dividas_plano.csv) e devolve o mês em que o saldo zera."""
    planos = [p for p in carregar_planos_divida() if chave(p["credor"]) == chave(credor) and p["valor_mensal"] > 0]
    if saldo <= 0:
        return mes_inicial
    restante = saldo
    for i in range(limite_meses):
        mes = mes_add(mes_inicial, i)
        pago = ZERO
        for p in planos:
            if p["inicio"] and mes < p["inicio"]:
                continue
            if p["fim"] and mes > p["fim"]:
                continue
            pago += p["valor_mensal"]
        restante -= pago
        if restante <= 0:
            return mes
    return None


# ==============================================================================
# ARQUIVOS .MD (fontes)
# ==============================================================================

RE_ITEM = re.compile(r"^\s*-\s*\[( |x|X)\]\s*(.*)$")


@dataclass
class ItemChecklist:
    idx: int
    linha: str
    pago: bool
    nome: str
    valor: Optional[Decimal]
    variavel: bool
    loja: bool
    parcela: Optional[Tuple[int, int]]
    fim: bool
    secao: str


def mes_contas_mensais(texto: Optional[str] = None) -> Mes:
    texto = texto if texto is not None else ler_texto(REPO_ROOT / "contas_mensais.md")
    m = re.search(r"## 📈 Contas de ([A-Za-zÀ-ÿ]+/\d{4})", texto)
    mes = mes_de_nome(m.group(1)) if m else None
    if not mes:
        raise ValueError("Não encontrei o cabeçalho '## 📈 Contas de Mês/Ano' em contas_mensais.md")
    return mes


def ler_checklist(texto: str) -> List[ItemChecklist]:
    itens = []
    dentro = False
    secao = ""
    for idx, linha in enumerate(texto.splitlines()):
        if linha.startswith("## "):
            dentro = linha.startswith("## 📈 Contas de")
            continue
        if not dentro:
            continue
        if linha.startswith("### "):
            secao = linha[4:].strip()
            continue
        m = RE_ITEM.match(linha)
        if not m:
            continue
        nome_m = re.search(r"\*\*(.*?)\*\*", linha)
        parc_m = re.search(r"\((\d+)/(\d+)\)", linha)
        itens.append(ItemChecklist(
            idx=idx, linha=linha, pago=m.group(1).lower() == "x",
            nome=nome_m.group(1) if nome_m else m.group(2).strip(),
            valor=parse_brl(linha), variavel="[Variável]" in linha,
            loja=("🛒" in linha or "[Loja Shopee]" in linha),
            parcela=(int(parc_m.group(1)), int(parc_m.group(2))) if parc_m else None,
            fim="[FIM]" in linha, secao=secao,
        ))
    return itens


def ler_tabela(texto: str, titulo_secao: str) -> List[List[str]]:
    """Linhas (colunas já limpas) da primeira tabela da seção cujo título contém titulo_secao."""
    linhas = []
    dentro = False
    for linha in texto.splitlines():
        if linha.startswith("## "):
            dentro = titulo_secao in linha
            continue
        if dentro and linha.strip().startswith("|"):
            cols = [c.strip() for c in linha.strip().strip("|").split("|")]
            if cols and (set(cols[0]) <= set(":- ") or not cols[0] and len(cols) == 1):
                continue
            linhas.append(cols)
    return linhas[1:] if linhas else []


def itens_atrasados() -> List[Dict]:
    texto = ler_texto(REPO_ROOT / "contas_atrasadas.md")
    itens = []
    for cols in ler_tabela(texto, "Painel de Pendências Ativas"):
        if len(cols) < 3 or "TOTAL" in cols[0]:
            continue
        valor = parse_brl(cols[2])
        if valor is not None:
            itens.append({"conta": cols[0].replace("**", ""), "vencimento": cols[1], "valor": valor,
                          "status": cols[3] if len(cols) > 3 else "", "confirmar": "[Confirmar]" in cols[2]})
    return itens


def saldos_credores() -> Dict[str, Decimal]:
    texto = ler_texto(REPO_ROOT / "emprestimos.md")
    saida = {}
    for cols in ler_tabela(texto, "Resumo de Dívidas Ativas"):
        if len(cols) < 2 or "TOTAL" in cols[0]:
            continue
        valor = parse_brl(cols[1])
        if valor is not None:
            saida[cols[0].replace("*", "").strip()] = valor
    return saida


# ==============================================================================
# BLOCOS GERADOS
# ==============================================================================

def marcadores(nome: str) -> Tuple[str, str]:
    return f"<!-- painel:{nome}:inicio -->", f"<!-- painel:{nome}:fim -->"


def substituir_bloco(texto: str, nome: str, conteudo: str) -> Tuple[str, bool]:
    ini, fim = marcadores(nome)
    padrao = re.compile(re.escape(ini) + r".*?" + re.escape(fim), re.S)
    if not padrao.search(texto):
        return texto, False
    novo = f"{ini}\n{conteudo.strip()}\n{fim}"
    return padrao.sub(lambda _m: novo, texto, count=1), True


# ==============================================================================
# MÉTRICAS CONSOLIDADAS
# ==============================================================================

def custo_essencial(contas: List[Conta], categorias: List[Categoria]) -> Tuple[Decimal, List[str]]:
    """Custo mensal essencial estável (sem parcelas temporárias). Devolve (valor, categorias sem orçamento)."""
    total = ZERO
    for c in contas:
        if c.essencial and not c.eh_parcelada:
            total += c.valor
    faltando = []
    for cat in categorias:
        if cat.essencial and cat.entidade == "casa":
            if cat.orcamento is None:
                faltando.append(cat.nome)
            else:
                total += cat.orcamento
    return total, faltando


def parcela_fantasma(contas: List[Conta], mes: Mes, desde: Optional[Mes]) -> Tuple[Decimal, List[Conta]]:
    """Soma das parcelas que terminaram entre 'desde' e o mês anterior a 'mes'."""
    if not desde:
        return ZERO, []
    liberadas = [c for c in contas if c.eh_parcelada and c.fim_efetivo
                 and desde <= mes_add(c.fim_efetivo, 1) <= mes]
    return sum((c.valor for c in liberadas), ZERO), liberadas


def calcular_metricas(mes: Optional[Mes] = None) -> dict:
    texto_cm = ler_texto(REPO_ROOT / "contas_mensais.md")
    mes = mes or mes_contas_mensais(texto_cm)
    contas = carregar_contas()
    categorias = carregar_categorias()
    premissas = carregar_premissas()
    checklist = ler_checklist(texto_cm)

    nao_variaveis = sum((i.valor or ZERO for i in checklist if not i.variavel), ZERO)
    variaveis = sum((i.valor or ZERO for i in checklist if i.variavel), ZERO)
    dia_a_dia = sum((c.orcamento for c in categorias if c.orcamento is not None and c.entidade in ("casa", "loja")), ZERO)
    sem_orcamento = [c.nome for c in categorias if c.orcamento is None and c.entidade == "casa" and c.essencial]

    renda = {cen: renda_por_cenario(premissas, cen) for cen in ("conservador", "base", "otimista")}
    fixa = renda_fixa(premissas)
    compromissos = nao_variaveis + variaveis + dia_a_dia

    atrasados = itens_atrasados()
    total_atrasados = sum((a["valor"] for a in atrasados), ZERO)
    credores = saldos_credores()
    total_dividas = sum(credores.values(), ZERO)

    parcelas_mes = sum((c.valor for c in contas if c.eh_parcelada and c.ativa_em(mes)), ZERO)

    quitacoes: Dict[Mes, List[Conta]] = {}
    for c in contas:
        fe = c.fim_efetivo
        if c.eh_parcelada and fe and fe >= mes:
            quitacoes.setdefault(mes_add(fe, 1), []).append(c)

    saldos = saldos_mais_recentes()
    reserva = sum((s["saldo"] for s in saldos.values() if s["tipo"] == "reserva"), ZERO)
    em_conta = sum((s["saldo"] for s in saldos.values()), ZERO)
    essencial, essencial_faltando = custo_essencial(contas, categorias)

    desde = mes_de_str(premissas.get("parcela_fantasma_desde"))
    fantasma, fantasma_contas = parcela_fantasma(contas, mes, desde)

    previsoes = {cred: previsao_quitacao(cred, saldo, mes) for cred, saldo in credores.items()}

    mini = essencial * Decimal(str(premissas.get("mini_reserva_meses", 1)))
    meta = essencial * Decimal(str(premissas.get("meta_reserva_meses", 6)))
    criterios = [
        (0, "Nenhuma conta em atraso", total_atrasados == 0),
        (0, "DAS do MEI regularizado ou parcelado", bool(premissas.get("das_regularizado"))),
        (1, f"Mini-reserva de {premissas.get('mini_reserva_meses', 1)} mês de custo essencial ({fmt_brl(mini)})", reserva >= mini and mini > 0),
        (2, "Plano de quitação definido para cada credor", all(previsoes.get(c) for c, s in credores.items() if s > 0)),
        (3, f"Reserva de {premissas.get('meta_reserva_meses', 6)} meses de custo essencial ({fmt_brl(meta)})", reserva >= meta and meta > 0),
    ]
    degrau = 4
    for nivel, _txt, ok in criterios:
        if not ok:
            degrau = nivel
            break

    lancamentos = carregar_lancamentos(mes)
    saidas_mes = sum((l.valor for l in lancamentos if l.tipo == "saida"), ZERO)
    receitas_mes = {f: v for (m, f), v in receitas_por_mes_e_fonte().items() if m == mes}

    return {
        "mes": mes, "contas": contas, "categorias": categorias, "premissas": premissas, "checklist": checklist,
        "nao_variaveis": nao_variaveis, "variaveis": variaveis, "dia_a_dia": dia_a_dia, "sem_orcamento": sem_orcamento,
        "renda": renda, "renda_fixa": fixa, "compromissos": compromissos,
        "saldo_apos_fixas": renda["base"] - nao_variaveis,
        "sobra_antes_custo_vida": renda["base"] - compromissos,
        "atrasados": atrasados, "total_atrasados": total_atrasados,
        "credores": credores, "total_dividas": total_dividas, "previsoes": previsoes,
        "parcelas_mes": parcelas_mes, "quitacoes": dict(sorted(quitacoes.items())),
        "saldos": saldos, "reserva": reserva, "em_conta": em_conta,
        "custo_essencial": essencial, "essencial_faltando": essencial_faltando,
        "mini_reserva": mini, "meta_reserva": meta,
        "fantasma": fantasma, "fantasma_contas": fantasma_contas,
        "degrau": degrau, "criterios": criterios,
        "lancamentos": lancamentos, "saidas_mes": saidas_mes, "receitas_mes": receitas_mes,
    }


# ==============================================================================
# CLASSIFICAÇÃO E LANÇAMENTOS
# ==============================================================================

def carregar_regras() -> List[Tuple["re.Pattern", str, str]]:
    regras = []
    for r in ler_csv(DADOS / "regras_categoria.csv"):
        try:
            regras.append((re.compile(r.get("padrao", ""), re.I), r.get("categoria", ""), chave(r.get("entidade", "casa")) or "casa"))
        except re.error as e:
            print(f"{YELLOW}⚠ Regra inválida em regras_categoria.csv ({r.get('padrao')}): {e}{RESET}")
    return regras


def classificar(descricao: str, regras=None) -> Tuple[str, str]:
    """Devolve (categoria, entidade) pela primeira regra que casar com a descrição."""
    regras = regras if regras is not None else carregar_regras()
    alvo = sem_acento(descricao or "").upper()
    for padrao, categoria, entidade in regras:
        if padrao.search(alvo) or padrao.search(descricao or ""):
            return categoria, entidade
    return "A classificar", "casa"


def resolver_categoria(nome: str, categorias: Optional[List[Categoria]] = None) -> Optional[str]:
    categorias = categorias if categorias is not None else carregar_categorias()
    k = chave(nome)
    for c in categorias:
        if chave(c.nome) == k:
            return c.nome
    candidatas = [c.nome for c in categorias if chave(c.nome).startswith(k) or k in chave(c.nome)]
    return candidatas[0] if len(candidatas) == 1 else None


def id_lancamento(data: str, valor: Decimal, descricao: str, conta: str) -> str:
    import hashlib
    base = f"{data}|{q2(valor)}|{chave(descricao)}|{chave(conta)}"
    return hashlib.sha1(base.encode("utf-8")).hexdigest()[:10]


def gravar_lancamentos(novos: List[Dict[str, str]]) -> Tuple[int, int]:
    """Anexa lançamentos ao arquivo do mês de cada um, ignorando ids repetidos. Devolve (gravados, duplicados)."""
    por_mes: Dict[str, List[Dict[str, str]]] = {}
    for l in novos:
        mes = mes_de_str(l["data"])
        if not mes:
            raise ValueError(f"Data inválida no lançamento: {l}")
        por_mes.setdefault(mes_str(mes), []).append(l)
    gravados = duplicados = 0
    for mes_txt, linhas in por_mes.items():
        path = LANCAMENTOS_DIR / f"{mes_txt}.csv"
        existentes = ler_csv(path)
        ids = {e.get("id") for e in existentes}
        aceitos = []
        for l in linhas:
            if l.get("id") in ids:
                duplicados += 1
                continue
            ids.add(l.get("id"))
            aceitos.append(l)
        if aceitos:
            escrever_csv(path, existentes + aceitos, CAMPOS_LANCAMENTO)
            gravados += len(aceitos)
    return gravados, duplicados
