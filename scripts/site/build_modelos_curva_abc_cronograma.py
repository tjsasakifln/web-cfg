"""Gera os modelos em Excel de curva ABC e de cronograma físico-financeiro.

Os dois arquivos são baixados nos guias de curva ABC e de cronograma
físico-financeiro de obra privada. As fórmulas ficam vivas na planilha para o
visitante trocar os valores ilustrativos pelos da própria obra.

Uso (openpyxl não faz parte do requirements-ci):
    uvx --with openpyxl python scripts/site/build_modelos_curva_abc_cronograma.py
"""

from __future__ import annotations

import datetime as dt
import sys
from pathlib import Path

from openpyxl import Workbook
from openpyxl.chart import LineChart, Reference
from openpyxl.formatting.rule import CellIsRule, FormulaRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.worksheet.datavalidation import DataValidation

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "assets" / "modelos"
FIXED_TIME = dt.datetime(2026, 12, 14, 12, 0, 0)

NAVY = "153C61"
LIGHT = "EAF1F8"
INPUT = "FFF7E0"
WHITE = "FFFFFF"

TITLE = Font(name="Calibri", size=16, bold=True, color=NAVY)
SUB = Font(name="Calibri", size=10, italic=True, color="555555")
HEAD = Font(name="Calibri", size=10, bold=True, color=WHITE)
BOLD = Font(name="Calibri", size=10, bold=True)
NORMAL = Font(name="Calibri", size=10)
HEAD_FILL = PatternFill("solid", fgColor=NAVY)
INPUT_FILL = PatternFill("solid", fgColor=INPUT)
TOTAL_FILL = PatternFill("solid", fgColor=LIGHT)
THIN = Side(style="thin", color="C9D3DE")
BOX = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
BRL = '"R$" #,##0.00'
PCT = "0.0%"


def _fix_properties(wb: Workbook, title: str, subject: str) -> None:
    props = wb.properties
    props.creator = "CONFENGE"
    props.lastModifiedBy = "CONFENGE"
    props.title = title
    props.subject = subject
    props.created = FIXED_TIME
    props.modified = FIXED_TIME


def _header(ws, row: int, labels: list[str], start_col: int = 2) -> None:
    for i, label in enumerate(labels):
        c = ws.cell(row=row, column=start_col + i, value=label)
        c.font = HEAD
        c.fill = HEAD_FILL
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        c.border = BOX
    ws.row_dimensions[row].height = 30


def _box(cell, fmt: str | None = None, fill=None, font=NORMAL) -> None:
    cell.border = BOX
    cell.font = font
    if fmt:
        cell.number_format = fmt
    if fill:
        cell.fill = fill


def _instructions(wb: Workbook, title: str, lines: list[str]) -> None:
    ws = wb.create_sheet("Como usar")
    ws.sheet_view.showGridLines = False
    ws.column_dimensions["A"].width = 2
    ws.column_dimensions["B"].width = 110
    ws["B2"] = title
    ws["B2"].font = TITLE
    for i, line in enumerate(lines, start=4):
        c = ws.cell(row=i, column=2, value=line)
        c.font = NORMAL
        c.alignment = Alignment(wrap_text=True, vertical="top")
    end = 4 + len(lines) + 1
    ws.cell(row=end, column=2, value="Modelo gratuito da CONFENGE · confenge.com.br").font = SUB


# ---------------------------------------------------------------------------
# Curva ABC
# ---------------------------------------------------------------------------

ABC_ITEMS = [
    ("Estrutura de concreto armado", "vb", 1, 238000),
    ("Cobertura metálica com telha termoacústica", "vb", 1, 156000),
    ("Esquadrias de alumínio e vidro", "vb", 1, 112000),
    ("Revestimento cerâmico de piso", "vb", 1, 94000),
    ("Instalações elétricas", "vb", 1, 83000),
    ("Alvenaria de vedação", "vb", 1, 70000),
    ("Instalações hidrossanitárias", "vb", 1, 58000),
    ("Pintura acrílica", "vb", 1, 46000),
    ("Impermeabilização", "vb", 1, 38000),
    ("Forro de gesso", "vb", 1, 30000),
    ("Louças e metais", "vb", 1, 24000),
]
# Os 29 itens de menor peso do guia, que somam R$ 51.000,00 (classe C).
ABC_ITEMS += [
    ("Rodapés", "vb", 1, 4200),
    ("Soleiras e peitoris", "vb", 1, 3800),
    ("Bancadas de granito", "vb", 1, 3600),
    ("Calçada externa", "vb", 1, 3400),
    ("Paisagismo", "vb", 1, 3200),
    ("Comunicação visual e sinalização", "vb", 1, 2900),
    ("SPDA", "vb", 1, 2800),
    ("Grades e corrimãos", "vb", 1, 2600),
    ("Limpeza final da obra", "vb", 1, 2400),
    ("Ligações de água e esgoto", "vb", 1, 2200),
    ("Entrada de energia", "vb", 1, 2100),
    ("Rede lógica", "vb", 1, 2000),
    ("Extintores", "vb", 1, 1800),
    ("Iluminação de emergência", "vb", 1, 1700),
    ("Divisórias de sanitários", "vb", 1, 1600),
    ("Espelhos", "vb", 1, 1400),
    ("Piso tátil", "vb", 1, 1300),
    ("Barras de apoio", "vb", 1, 1200),
    ("Placa de obra", "vb", 1, 1100),
    ("Bicicletário", "vb", 1, 1000),
    ("Mastros de bandeira", "vb", 1, 900),
    ("Caixas de passagem", "vb", 1, 800),
    ("Tampas de inspeção", "vb", 1, 700),
    ("Ralos e grelhas", "vb", 1, 600),
    ("Quadro de avisos", "vb", 1, 500),
    ("Capachos embutidos", "vb", 1, 400),
    ("Chapins", "vb", 1, 300),
    ("Batentes de porta", "vb", 1, 250),
    ("Ganchos e cabides", "vb", 1, 250),
]
ABC_ROWS = 60  # linhas disponíveis para itens


def build_curva_abc(path: Path) -> None:
    wb = Workbook()
    ws = wb.active
    ws.title = "Orçamento"
    ws.sheet_view.showGridLines = False
    widths = {"A": 2, "B": 7, "C": 48, "D": 8, "E": 12, "F": 16, "G": 18, "H": 14}
    for col, w in widths.items():
        ws.column_dimensions[col].width = w

    ws["B2"] = "Curva ABC do orçamento de obra"
    ws["B2"].font = TITLE
    ws["B3"] = (
        "1. Preencha as células amarelas com os itens da sua planilha (serviços ou insumos). "
        "2. A aba Curva ABC ordena, acumula e classifica sozinha."
    )
    ws["B3"].font = SUB
    ws["B4"] = "Valores de exemplo ilustrativos (obra hipotética de R$ 1.000.000,00), sem origem em orçamento real."
    ws["B4"].font = SUB

    _header(ws, 6, ["Nº", "Item", "Un.", "Quantidade", "Custo unitário", "Custo total", "Chave (não editar)"])
    first, last = 7, 7 + ABC_ROWS - 1
    for i in range(ABC_ROWS):
        r = first + i
        item = ABC_ITEMS[i] if i < len(ABC_ITEMS) else (None, None, None, None)
        ws.cell(row=r, column=2, value=i + 1)
        _box(ws.cell(row=r, column=2))
        for col, value in zip((3, 4, 5, 6), item):
            c = ws.cell(row=r, column=col, value=value)
            _box(c, fill=INPUT_FILL, fmt=BRL if col == 6 else ("#,##0.00" if col == 5 else None))
        total = ws.cell(row=r, column=7, value=f'=IF(OR(E{r}="",F{r}=""),"",E{r}*F{r})')
        _box(total, fmt=BRL)
        # chave de ordenação: desempata custos iguais pela ordem de digitação
        key = ws.cell(row=r, column=8, value=f'=IF(G{r}="","",G{r}-ROW()/1E9)')
        key.font = Font(name="Calibri", size=8, color="999999")
    tr = last + 1
    ws.cell(row=tr, column=3, value="Total da planilha")
    ws.cell(row=tr, column=7, value=f"=SUM(G{first}:G{last})")
    for col in range(2, 8):
        _box(ws.cell(row=tr, column=col), fmt=BRL if col == 7 else None, fill=TOTAL_FILL, font=BOLD)
    ws.freeze_panes = "B7"

    # Aba da curva
    cv = wb.create_sheet("Curva ABC")
    cv.sheet_view.showGridLines = False
    for col, w in {"A": 2, "B": 9, "C": 48, "D": 18, "E": 12, "F": 13, "G": 9}.items():
        cv.column_dimensions[col].width = w
    cv["B2"] = "Curva ABC ordenada"
    cv["B2"].font = TITLE
    cv["B4"] = "Limite da classe A (acumulado até)"
    cv["E4"] = 0.80
    cv["B5"] = "Limite da classe B (acumulado até)"
    cv["E5"] = 0.95
    for ref in ("E4", "E5"):
        _box(cv[ref], fmt="0%", fill=INPUT_FILL, font=BOLD)
    cv["F4"] = "Cortes de mercado; ajuste se o edital ou a sua análise pedir outro critério."
    cv["F4"].font = SUB

    _header(cv, 7, ["Posição", "Item", "Custo total", "% do total", "% acumulado", "Classe"])
    o = "Orçamento"
    rng = f"'{o}'!$G${first}:$G${last}"
    for i in range(ABC_ROWS):
        r = 8 + i
        k = i + 1
        # k-ésimo maior custo; desempate pela ordem de digitação
        cv.cell(row=r, column=2, value=f'=IF(COUNT({rng})>={k},{k},"")')
        keys = f"'{o}'!$H${first}:$H${last}"
        pos = f"MATCH(LARGE({keys},{k}),{keys},0)"
        cv.cell(row=r, column=3, value=f"=IF(B{r}=\"\",\"\",INDEX('{o}'!$C${first}:$C${last},{pos}))")
        cv.cell(row=r, column=4, value=f"=IF(B{r}=\"\",\"\",INDEX({rng},{pos}))")
        cv.cell(row=r, column=5, value=f"=IF(B{r}=\"\",\"\",D{r}/SUM({rng}))")
        cv.cell(row=r, column=6, value=f'=IF(B{r}="","",SUM($E$8:E{r}))')
        cv.cell(row=r, column=7, value=f'=IF(B{r}="","",IF(F{r}<=$E$4+1E-9,"A",IF(F{r}<=$E$5+1E-9,"B","C")))')
        for col, fmt in ((2, "0"), (3, None), (4, BRL), (5, PCT), (6, PCT), (7, None)):
            _box(cv.cell(row=r, column=col), fmt=fmt)
        cv.cell(row=r, column=7).alignment = Alignment(horizontal="center")
    end = 8 + ABC_ROWS - 1
    cv.conditional_formatting.add(
        f"G8:G{end}", CellIsRule(operator="equal", formula=['"A"'], fill=PatternFill("solid", fgColor="F8D7DA"))
    )
    cv.conditional_formatting.add(
        f"G8:G{end}", CellIsRule(operator="equal", formula=['"B"'], fill=PatternFill("solid", fgColor="FFF3CD"))
    )
    cv.conditional_formatting.add(
        f"G8:G{end}", CellIsRule(operator="equal", formula=['"C"'], fill=PatternFill("solid", fgColor="D1E7DD"))
    )

    sr = end + 2
    cv.cell(row=sr, column=3, value="Resumo por classe").font = BOLD
    _header(cv, sr + 1, ["Classe", "Nº de itens", "Custo total", "% do total"], start_col=3)
    for j, cls in enumerate(("A", "B", "C")):
        r = sr + 2 + j
        cv.cell(row=r, column=3, value=cls)
        cv.cell(row=r, column=4, value=f'=COUNTIF($G$8:$G${end},"{cls}")')
        cv.cell(row=r, column=5, value=f'=SUMIF($G$8:$G${end},"{cls}",$D$8:$D${end})')
        cv.cell(row=r, column=6, value=f"=IF(SUM($D$8:$D${end})=0,\"\",E{r}/SUM($D$8:$D${end}))")
        for col, fmt in ((3, None), (4, "0"), (5, BRL), (6, PCT)):
            _box(cv.cell(row=r, column=col), fmt=fmt, font=BOLD if col == 3 else NORMAL)
    chk = sr + 6
    cv.cell(row=chk, column=3, value="Conferência: total da curva igual ao total da planilha")
    cv.cell(row=chk, column=6, value=f"=IF(ABS(SUM($D$8:$D${end})-'{o}'!G{tr})<0.01,\"OK\",\"Revisar\")")
    _box(cv.cell(row=chk, column=6), font=BOLD)
    cv.conditional_formatting.add(
        f"F{chk}", FormulaRule(formula=[f'F{chk}="Revisar"'], fill=PatternFill("solid", fgColor="F8D7DA"))
    )

    chart = LineChart()
    chart.title = "Curva ABC: % acumulado do custo"
    chart.y_axis.title = "% acumulado"
    chart.x_axis.title = "Posição do item"
    chart.y_axis.number_format = "0%"
    chart.y_axis.scaling.min = 0
    chart.y_axis.scaling.max = 1
    chart.height = 8
    chart.width = 16
    chart.legend = None
    chart.add_data(Reference(cv, min_col=6, min_row=7, max_row=7 + len(ABC_ITEMS)), titles_from_data=True)
    chart.set_categories(Reference(cv, min_col=2, min_row=8, max_row=7 + len(ABC_ITEMS)))
    cv.add_chart(chart, "I7")
    cv.freeze_panes = "B8"

    _instructions(
        wb,
        "Como usar o modelo de curva ABC",
        [
            "1. Na aba Orçamento, substitua os itens de exemplo pelos itens da sua planilha, na mesma data-base. "
            "Use custo direto ou preço com BDI, mas o mesmo critério em todas as linhas. Há espaço para 60 itens; "
            "para planilhas maiores, insira linhas antes da linha de total e estenda as fórmulas das duas abas.",
            "2. Para a curva de insumos, lance em cada linha um insumo (aço, concreto usinado, servente...) com o valor "
            "já somado de todas as composições: quantidade do serviço × coeficiente × preço do insumo.",
            "3. A aba Curva ABC ordena do maior para o menor custo, calcula o % de cada item e o % acumulado e "
            "classifica em A, B e C pelos limites das células amarelas (80% e 95% por padrão).",
            "4. Confira a linha de conferência: o total da curva precisa ser igual ao total da planilha.",
            "5. Itens logo acima do corte da classe A merecem o mesmo cuidado da classe A.",
            "Guia completo com o passo a passo e a leitura para revisão, compra, proposta e reequilíbrio: "
            "https://confenge.com.br/conteudos/curva-abc-orcamento-obra/",
        ],
    )
    _fix_properties(wb, "Curva ABC do orçamento de obra", "Modelo CONFENGE de curva ABC")
    wb.save(path)


# ---------------------------------------------------------------------------
# Cronograma físico-financeiro
# ---------------------------------------------------------------------------

CRONO_STAGES = [
    ("Preliminares e fundação", 45000, [30000, 15000]),
    ("Estrutura", 75000, [0, 30000, 45000]),
    ("Alvenaria e cobertura", 60000, [0, 0, 15000, 45000]),
    ("Instalações", 45000, [0, 0, 9000, 18000, 18000]),
    ("Revestimentos e esquadrias", 54000, [0, 0, 0, 0, 36000, 18000]),
    ("Pintura e limpeza", 21000, [0, 0, 0, 0, 0, 21000]),
]
CRONO_MONTHS = 12
CRONO_ROWS = 20
MEASURED_EXAMPLE = [30000, 75000, 136500]  # acumulado medido do guia, meses 1 a 3


def _col(n: int) -> str:
    from openpyxl.utils import get_column_letter

    return get_column_letter(n)


def build_cronograma(path: Path) -> None:
    wb = Workbook()
    ws = wb.active
    ws.title = "Cronograma"
    ws.sheet_view.showGridLines = False
    ws.column_dimensions["A"].width = 2
    ws.column_dimensions["B"].width = 34
    ws.column_dimensions["C"].width = 15
    first_m = 4  # coluna D = mês 1
    last_m = first_m + CRONO_MONTHS - 1
    chk_col = last_m + 1
    pct_col = last_m + 2
    for c in range(first_m, last_m + 1):
        ws.column_dimensions[_col(c)].width = 12
    ws.column_dimensions[_col(chk_col)].width = 14
    ws.column_dimensions[_col(pct_col)].width = 11

    ws["B2"] = "Cronograma físico-financeiro de obra"
    ws["B2"].font = TITLE
    ws["B3"] = (
        "Preencha as células amarelas: etapas e valores do orçamento e quanto de cada etapa é executado em cada mês. "
        "Totais, acumulado, avanço e curva S são calculados."
    )
    ws["B3"].font = SUB
    ws["B4"] = "Exemplo ilustrativo: casa de R$ 300 mil em 6 meses, o mesmo do guia de cronograma de obra privada."
    ws["B4"].font = SUB

    hr = 6
    _header(
        ws,
        hr,
        ["Etapa", "Valor da etapa"]
        + [f"Mês {m}" for m in range(1, CRONO_MONTHS + 1)]
        + ["Distribuído", "% da obra"],
    )
    r0 = hr + 1
    r_last = r0 + CRONO_ROWS - 1
    for i in range(CRONO_ROWS):
        r = r0 + i
        stage = CRONO_STAGES[i] if i < len(CRONO_STAGES) else (None, None, [])
        name, value, months = stage
        _box(ws.cell(row=r, column=2, value=name), fill=INPUT_FILL)
        _box(ws.cell(row=r, column=3, value=value), fmt=BRL, fill=INPUT_FILL)
        for m in range(CRONO_MONTHS):
            v = months[m] if m < len(months) and months[m] else None
            _box(ws.cell(row=r, column=first_m + m, value=v), fmt=BRL, fill=INPUT_FILL)
        span = f"{_col(first_m)}{r}:{_col(last_m)}{r}"
        ws.cell(
            row=r,
            column=chk_col,
            value=f'=IF(C{r}="","",IF(ABS(SUM({span})-C{r})<0.01,"OK","Falta "&TEXT(C{r}-SUM({span}),"#,##0.00")))',
        )
        _box(ws.cell(row=r, column=chk_col))
        ws.cell(row=r, column=pct_col, value=f'=IF(OR(C{r}="",$C${r_last + 1}=0),"",C{r}/$C${r_last + 1})')
        _box(ws.cell(row=r, column=pct_col), fmt=PCT)
    ws.conditional_formatting.add(
        f"{_col(chk_col)}{r0}:{_col(chk_col)}{r_last}",
        FormulaRule(formula=[f'LEFT({_col(chk_col)}{r0},5)="Falta"'], fill=PatternFill("solid", fgColor="F8D7DA")),
    )

    tot = r_last + 1
    acc = tot + 1
    prog = tot + 2
    meas = tot + 4
    meas_prog = meas + 1
    dev = meas + 2
    rows = [
        (tot, "Desembolso do mês", BRL),
        (acc, "Acumulado previsto", BRL),
        (prog, "Avanço previsto", PCT),
    ]
    for r, label, fmt in rows:
        _box(ws.cell(row=r, column=2, value=label), fill=TOTAL_FILL, font=BOLD)
        _box(ws.cell(row=r, column=3), fmt=BRL, fill=TOTAL_FILL, font=BOLD)
    ws.cell(row=tot, column=3, value=f"=SUM(C{r0}:C{r_last})")
    for m in range(CRONO_MONTHS):
        c = first_m + m
        L = _col(c)
        ws.cell(row=tot, column=c, value=f"=SUM({L}{r0}:{L}{r_last})")
        ws.cell(row=acc, column=c, value=f"=SUM(${_col(first_m)}{tot}:{L}{tot})")
        ws.cell(row=prog, column=c, value=f"=IF($C${tot}=0,\"\",{L}{acc}/$C${tot})")
        for r, _, fmt in rows:
            _box(ws.cell(row=r, column=c), fmt=fmt, fill=TOTAL_FILL, font=BOLD)

    ws.cell(row=meas - 1, column=2, value="Acompanhamento: lance o acumulado medido no fim de cada mês").font = SUB
    _box(ws.cell(row=meas, column=2, value="Acumulado medido"), font=BOLD)
    _box(ws.cell(row=meas_prog, column=2, value="Avanço medido"), font=BOLD)
    _box(ws.cell(row=dev, column=2, value="Diferença medido − previsto"), font=BOLD)
    for r in (meas, meas_prog, dev):
        _box(ws.cell(row=r, column=3))
    for m in range(CRONO_MONTHS):
        c = first_m + m
        L = _col(c)
        v = MEASURED_EXAMPLE[m] if m < len(MEASURED_EXAMPLE) else None
        _box(ws.cell(row=meas, column=c, value=v), fmt=BRL, fill=INPUT_FILL)
        ws.cell(row=meas_prog, column=c, value=f'=IF(OR({L}{meas}="",$C${tot}=0),"",{L}{meas}/$C${tot})')
        _box(ws.cell(row=meas_prog, column=c), fmt=PCT)
        ws.cell(row=dev, column=c, value=f'=IF({L}{meas}="","",{L}{meas}-{L}{acc})')
        _box(ws.cell(row=dev, column=c), fmt=BRL)
    ws.conditional_formatting.add(
        f"{_col(first_m)}{dev}:{_col(last_m)}{dev}",
        CellIsRule(operator="lessThan", formula=["0"], fill=PatternFill("solid", fgColor="F8D7DA")),
    )

    peak = dev + 2
    ws.cell(row=peak, column=2, value="Maior desembolso mensal").font = BOLD
    ws.cell(row=peak, column=3, value=f"=MAX({_col(first_m)}{tot}:{_col(last_m)}{tot})")
    _box(ws.cell(row=peak, column=3), fmt=BRL, font=BOLD)
    ws.cell(row=peak + 1, column=2, value="Mês do maior desembolso").font = BOLD
    ws.cell(
        row=peak + 1,
        column=3,
        value=f"=IF(C{peak}=0,\"\",MATCH(C{peak},{_col(first_m)}{tot}:{_col(last_m)}{tot},0))",
    )
    _box(ws.cell(row=peak + 1, column=3), fmt="0", font=BOLD)

    chart = LineChart()
    chart.title = "Curva S: avanço previsto e medido"
    chart.y_axis.title = "Avanço acumulado"
    chart.x_axis.title = "Mês"
    chart.y_axis.number_format = "0%"
    chart.y_axis.scaling.min = 0
    chart.y_axis.scaling.max = 1
    chart.height = 8
    chart.width = 18
    chart.add_data(Reference(ws, min_col=2, max_col=last_m, min_row=prog), from_rows=True, titles_from_data=True)
    chart.add_data(Reference(ws, min_col=2, max_col=last_m, min_row=meas_prog), from_rows=True, titles_from_data=True)
    cats = Reference(ws, min_col=first_m, max_col=last_m, min_row=hr)
    chart.set_categories(cats)
    ws.add_chart(chart, f"B{peak + 3}")
    ws.freeze_panes = ws.cell(row=r0, column=first_m)

    dv = DataValidation(type="decimal", operator="greaterThanOrEqual", formula1="0", allow_blank=True)
    dv.error = "Use valores em reais maiores ou iguais a zero."
    ws.add_data_validation(dv)
    dv.add(f"C{r0}:{_col(last_m)}{r_last}")

    _instructions(
        wb,
        "Como usar o modelo de cronograma físico-financeiro",
        [
            "1. Em Etapa e Valor da etapa, use as etapas e os valores do orçamento da obra (há espaço para 20 etapas).",
            "2. Em cada mês, lance o valor da etapa executado naquele mês. A coluna Distribuído mostra OK quando a soma "
            "dos meses fecha o valor da etapa, ou quanto falta distribuir.",
            "3. As linhas de total mostram o desembolso de cada mês, o acumulado e o avanço previsto. O maior desembolso "
            "mostra quando o caixa ou a parcela do financiamento precisa estar disponível.",
            "4. A cada fim de mês, lance o acumulado medido. A diferença negativa indica atraso: procure a etapa que "
            "ficou para trás e reprograme as seguintes, guardando a versão original.",
            "5. O gráfico desenha a curva S prevista e a medida.",
            "Em obra pública, o cronograma do edital tem regras próprias de medição e pagamento: "
            "https://confenge.com.br/conteudos/cronograma-fisico-financeiro-obra-publica/",
            "Guia com o exemplo passo a passo: "
            "https://confenge.com.br/conteudos/cronograma-fisico-financeiro-obra-privada/",
        ],
    )
    _fix_properties(wb, "Cronograma físico-financeiro de obra", "Modelo CONFENGE de cronograma físico-financeiro")
    wb.save(path)


def _normalize_zip(path: Path) -> None:
    """Fixa as datas internas do zip para o arquivo sair igual a cada geração."""
    import zipfile

    tmp = path.with_suffix(".tmp")
    with zipfile.ZipFile(path) as src, zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as dst:
        for info in sorted(src.infolist(), key=lambda i: i.filename):
            data = src.read(info.filename)
            zi = zipfile.ZipInfo(info.filename, date_time=FIXED_TIME.timetuple()[:6])
            zi.compress_type = zipfile.ZIP_DEFLATED
            zi.external_attr = 0o644 << 16
            dst.writestr(zi, data)
    tmp.replace(path)


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    targets = {
        "curva-abc-orcamento-confenge.xlsx": build_curva_abc,
        "cronograma-fisico-financeiro-confenge.xlsx": build_cronograma,
    }
    for name, builder in targets.items():
        path = OUT / name
        builder(path)
        _normalize_zip(path)
        print(f"{path.relative_to(ROOT)} {path.stat().st_size} bytes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
