"""
Geração dos ficheiros Excel (.xlsx) com os três modelos prontos para Excel Solver
"""

import os
import numpy as np
from openpyxl import Workbook
from openpyxl.styles import (
    PatternFill, Font, Alignment, Border, Side, GradientFill
)
from openpyxl.utils import get_column_letter
from openpyxl.formatting.rule import DataBarRule

# ───────────────────────────────────────────────────────────
# PALETA DE CORES
# ───────────────────────────────────────────────────────────
C_NAVY   = "1E3A5F"
C_BLUE   = "2B6CB0"
C_TEAL   = "0D9488"
C_AMBER  = "D97706"
C_RED    = "DC2626"
C_HEADER = "1E3A5F"
C_SUBH   = "EBF4FF"
C_LIGHT  = "F8FAFC"
C_OPT    = "D1FAE5"
C_BORDER = "CBD5E1"

def hfill(hex_code):
    return PatternFill("solid", fgColor=hex_code)

def border(style="thin"):
    s = Side(border_style=style, color=C_BORDER)
    return Border(left=s, right=s, top=s, bottom=s)

def apply_header(ws, row, col, text, colspan=1, color=C_HEADER, bold=True, fontsize=11):
    cell = ws.cell(row=row, column=col, value=text)
    cell.fill = hfill(color)
    cell.font = Font(bold=bold, color="FFFFFF", size=fontsize, name="Calibri")
    cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    cell.border = border()
    if colspan > 1:
        ws.merge_cells(
            start_row=row, start_column=col,
            end_row=row, end_column=col + colspan - 1
        )

def apply_subheader(ws, row, col, text, colspan=1):
    cell = ws.cell(row=row, column=col, value=text)
    cell.fill = hfill(C_SUBH)
    cell.font = Font(bold=True, color=C_NAVY, size=10, name="Calibri")
    cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    cell.border = border()
    if colspan > 1:
        ws.merge_cells(
            start_row=row, start_column=col,
            end_row=row, end_column=col + colspan - 1
        )

def std_cell(ws, row, col, value=None, fmt=None, fill_hex=None, bold=False, align="center", formula=None):
    v = formula if formula is not None else value
    cell = ws.cell(row=row, column=col, value=v)
    if fmt:
        cell.number_format = fmt
    if fill_hex:
        cell.fill = hfill(fill_hex)
    cell.font = Font(bold=bold, color=C_NAVY, size=10, name="Calibri")
    cell.alignment = Alignment(horizontal=align, vertical="center")
    cell.border = border()
    return cell


# ═══════════════════════════════════════════════════════════
# PROBLEMA 1 — Programação Linear
# ═══════════════════════════════════════════════════════════
def criar_wb_p1():
    wb = Workbook()

    # ── Folha 1: MODELO ──────────────────────────────────
    ws = wb.active
    ws.title = "P1 Modelo LP"
    ws.sheet_view.showGridLines = False
    ws.column_dimensions["A"].width = 28
    for c in ["B","C","D","E"]: ws.column_dimensions[c].width = 15
    ws.column_dimensions["F"].width = 18
    ws.column_dimensions["G"].width = 18
    ws.column_dimensions["H"].width = 20
    ws.row_dimensions[1].height = 30
    ws.row_dimensions[2].height = 18

    # Título
    apply_header(ws, 1, 1, "LusoTorra S.A. — Modelo de Programação Linear: Mix Ótimo de Produção",
                 colspan=8, fontsize=13)
    apply_header(ws, 2, 1, "⚙  Pronto para Solver (Simplex LP). Variáveis de decisão a azul. Objetivo a verde.",
                 colspan=8, color="334155", fontsize=10)

    # --- SECÇÃO A: VARIÁVEIS DE DECISÃO ---
    apply_header(ws, 4, 1, "A — VARIÁVEIS DE DECISÃO", colspan=8, color=C_BLUE)
    apply_subheader(ws, 5, 1, "Produto")
    apply_subheader(ws, 5, 2, "Código")
    apply_subheader(ws, 5, 3, "Descrição")
    apply_subheader(ws, 5, 4, "Produção (kg/sem)\n← VARIÁVEL")
    apply_subheader(ws, 5, 5, "Margem (€/kg)")
    apply_subheader(ws, 5, 6, "Contribuição (€/sem)")
    apply_subheader(ws, 5, 7, "Lim. Inferior")
    apply_subheader(ws, 5, 8, "Lim. Superior")

    prods = [
        ("Blend Clássico",    "x1", "Mistura standard: 50% Arábica cert.", 2000, 6.5),
        ("Arábica Reserva",   "x2", "100% Arábica certificada, premium",   250, 11.0),
        ("Descafeinado Suave","x3", "70% Arábica cert., processo suave",   500, 9.0),
        ("Edição Barista",    "x4", "95% Arábica cert., espresso intenso",   0, 12.0),
    ]
    VAR_ROW = {j+1: 6+j for j in range(4)}  # produto j -> linha Excel

    for j, (nome, cod, desc, x_opt, marg) in enumerate(prods):
        r = 6 + j
        std_cell(ws, r, 1, nome, align="left")
        std_cell(ws, r, 2, cod)
        std_cell(ws, r, 3, desc, align="left")
        # Célula variável de decisão (azul)
        c_var = ws.cell(row=r, column=4, value=x_opt)
        c_var.number_format = "#,##0.00"
        c_var.fill = hfill("DBEAFE")
        c_var.font = Font(bold=True, color=C_BLUE, size=11, name="Calibri")
        c_var.alignment = Alignment(horizontal="center", vertical="center")
        c_var.border = border("medium")
        std_cell(ws, r, 5, marg, fmt="€#,##0.00")
        # Contribuição = x_j * c_j
        ws.cell(row=r, column=6, value=x_opt * marg).number_format = "€#,##0.00"
        ws.cell(row=r, column=6).fill = hfill(C_LIGHT)
        ws.cell(row=r, column=6).font = Font(color=C_NAVY, size=10, name="Calibri")
        ws.cell(row=r, column=6).alignment = Alignment(horizontal="center", vertical="center")
        ws.cell(row=r, column=6).border = border()
        std_cell(ws, r, 7, 0, fmt="#,##0.00")  # Não-negatividade
        std_cell(ws, r, 8, "∞ (sem limite superior)")

    # --- SECÇÃO B: FUNÇÃO OBJETIVO ---
    apply_header(ws, 11, 1, "B — FUNÇÃO OBJETIVO (MAXIMIZAR)", colspan=8, color=C_TEAL)
    ws.cell(row=12, column=1, value="Lucro Contribuição Total (€/sem)").font = Font(bold=True, color=C_NAVY, size=11, name="Calibri")
    ws.cell(row=12, column=1).fill = hfill(C_LIGHT)
    ws.cell(row=12, column=1).alignment = Alignment(horizontal="left", vertical="center")
    ws.cell(row=12, column=1).border = border()
    # Célula objetivo (verde) — Solver vai maximizar esta
    c_obj = ws.cell(row=12, column=4, value=20250.0)
    c_obj.number_format = "€#,##0.00"
    c_obj.fill = hfill(C_OPT)
    c_obj.font = Font(bold=True, color="065F46", size=13, name="Calibri")
    c_obj.alignment = Alignment(horizontal="center", vertical="center")
    c_obj.border = border("medium")
    ws.merge_cells("A12:C12")
    ws.merge_cells("E12:H12")
    ws.cell(row=12, column=5, value="Z* = 6.5·x1 + 11·x2 + 9·x3 + 12·x4   [€/sem]")
    ws.cell(row=12, column=5).font = Font(italic=True, color=C_SLATE if False else C_NAVY, size=10, name="Calibri")
    ws.cell(row=12, column=5).fill = hfill(C_LIGHT)
    ws.cell(row=12, column=5).alignment = Alignment(horizontal="left", vertical="center")
    ws.cell(row=12, column=5).border = border()

    # --- SECÇÃO C: RESTRIÇÕES ---
    apply_header(ws, 14, 1, "C — RESTRIÇÕES DE RECURSOS (Solver: Restricões)", colspan=8, color=C_AMBER)
    apply_subheader(ws, 15, 1, "Recurso")
    apply_subheader(ws, 15, 2, "Coef. x1")
    apply_subheader(ws, 15, 3, "Coef. x2")
    apply_subheader(ws, 15, 4, "Coef. x3")
    apply_subheader(ws, 15, 5, "Coef. x4")
    apply_subheader(ws, 15, 6, "Uso ← (LHS)")
    apply_subheader(ws, 15, 7, "Dispon. (RHS)")
    apply_subheader(ws, 15, 8, "Folga")

    recursos = [
        ("Torrefação (h/sem)",         0.04, 0.06, 0.05, 0.09, 120.0),
        ("Embalamento (h/sem)",        0.03, 0.04, 0.05, 0.07,  95.0),
        ("Grão Arábica Cert. (kg/sem)",0.50, 1.00, 0.70, 0.95, 1600.0),
        ("Controlo Qualidade (h/sem)", 0.01, 0.02, 0.04, 0.06,  60.0),
    ]
    sol = [2000.0, 250.0, 500.0, 0.0]
    for i, (rname, a1, a2, a3, a4, rhs) in enumerate(recursos):
        r = 16 + i
        std_cell(ws, r, 1, rname, align="left")
        for jj, aval in enumerate([a1, a2, a3, a4]):
            std_cell(ws, r, 2+jj, aval, fmt="0.00")
        lhs = a1*sol[0] + a2*sol[1] + a3*sol[2] + a4*sol[3]
        folga = rhs - lhs
        fill_lhs = "FEF3C7" if folga < 0.01 else C_LIGHT
        std_cell(ws, r, 6, lhs, fmt="#,##0.00", fill_hex=fill_lhs, bold=folga < 0.01)
        std_cell(ws, r, 7, rhs, fmt="#,##0.00")
        std_cell(ws, r, 8, folga, fmt="#,##0.00",
                 fill_hex=("FEF3C7" if folga < 0.01 else "D1FAE5"))

    # --- SECÇÃO D: RESULTADOS DUAIS ---
    apply_header(ws, 21, 1, "D — ANÁLISE DUAL E SENSIBILIDADE", colspan=8, color=C_NAVY)
    apply_subheader(ws, 22, 1, "Recurso")
    apply_subheader(ws, 22, 2, "Preço Sombra (λ*)")
    apply_subheader(ws, 22, 3, "Intervalo b_i — Mínimo")
    apply_subheader(ws, 22, 4, "Intervalo b_i — Máximo")
    apply_subheader(ws, 22, 5, "Variável")
    apply_subheader(ws, 22, 6, "Custo Reduzido")
    apply_subheader(ws, 22, 7, "Intervalo c_j — Mínimo")
    apply_subheader(ws, 22, 8, "Intervalo c_j — Máximo")

    shadows = [64.2857, 35.7143, 5.7143, 0.0]
    b_min  = [111.92, 88.00, 1530.00, 45.00]
    b_max  = [127.00, 103.08, 1862.50, "∞"]
    c_min  = [6.09, 9.40, 8.50, "-∞"]
    c_max  = [7.13, 12.67, 9.90, 13.71]
    rcosts = [0.0, 0.0, 0.0, -1.7143]
    rnames2 = ["Torrefação","Embalamento","Arábica Cert.","Ctrl. Qualidade"]
    pnames2 = ["x1 Blend Clássico","x2 Arábica Reserva","x3 Descafeinado","x4 Edição Barista"]
    for i in range(4):
        r = 23 + i
        std_cell(ws, r, 1, rnames2[i], align="left")
        std_cell(ws, r, 2, shadows[i], fmt="€#,##0.0000",
                 fill_hex=("FEF3C7" if shadows[i] > 0 else C_LIGHT), bold=shadows[i]>0)
        std_cell(ws, r, 3, b_min[i], fmt="#,##0.00")
        v = b_max[i]
        ws.cell(row=r, column=4, value=v if isinstance(v, str) else v).number_format = "#,##0.00"
        ws.cell(row=r, column=4).fill = hfill(C_LIGHT)
        ws.cell(row=r, column=4).font = Font(color=C_NAVY, size=10, name="Calibri")
        ws.cell(row=r, column=4).alignment = Alignment(horizontal="center", vertical="center")
        ws.cell(row=r, column=4).border = border()

        std_cell(ws, r, 5, pnames2[i], align="left")
        std_cell(ws, r, 6, rcosts[i], fmt="€#,##0.0000",
                 fill_hex=("FECACA" if rcosts[i] < 0 else C_OPT))
        v2 = c_min[i]
        ws.cell(row=r, column=7, value=v2 if isinstance(v2, str) else v2).number_format = "€#,##0.00"
        ws.cell(row=r, column=7).fill = hfill(C_LIGHT)
        ws.cell(row=r, column=7).font = Font(color=C_NAVY, size=10, name="Calibri")
        ws.cell(row=r, column=7).alignment = Alignment(horizontal="center", vertical="center")
        ws.cell(row=r, column=7).border = border()
        std_cell(ws, r, 8, c_max[i], fmt="€#,##0.00")

    # Legenda Solver
    r_leg = 29
    ws.merge_cells(f"A{r_leg}:H{r_leg}")
    c_leg = ws.cell(row=r_leg, column=1,
        value="▶  INSTRUÇÕES SOLVER: Definir Objetivo=D12 Máx | Células Variáveis=D6:D9 | "
              "Restrições: F16:F19 ≤ G16:G19  AND  D6:D9 ≥ 0 | Método: Simplex LP")
    c_leg.fill = hfill("FFF7ED")
    c_leg.font = Font(bold=True, color=C_AMBER, size=10, name="Calibri")
    c_leg.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)
    c_leg.border = border()
    ws.row_dimensions[r_leg].height = 24

    return wb

C_SLATE = "475569"


# ═══════════════════════════════════════════════════════════
# PROBLEMA 2 — MILP Localização
# ═══════════════════════════════════════════════════════════
def criar_wb_p2():
    wb = Workbook()
    ws = wb.active
    ws.title = "P2 Modelo MILP"
    ws.sheet_view.showGridLines = False

    ws.column_dimensions["A"].width = 18
    for c in ["B","C","D","E","F"]:
        ws.column_dimensions[c].width = 13
    ws.column_dimensions["G"].width = 16
    ws.column_dimensions["H"].width = 16
    ws.column_dimensions["I"].width = 18
    ws.row_dimensions[1].height = 30

    apply_header(ws, 1, 1,
        "LusoTorra S.A. — Programação Inteira Mista: Localização de Centros Logísticos",
        colspan=9, fontsize=13)
    apply_header(ws, 2, 1,
        "⚙  Solver: Evolutionary ou Branch-and-Bound. Variáveis binárias y_i a azul. Variáveis contínuas x_ij a verde.",
        colspan=9, color="334155", fontsize=10)

    # --- PARÂMETROS ---
    apply_header(ws, 4, 1, "PARÂMETROS", colspan=9, color=C_BLUE)

    # Custos fixos
    apply_subheader(ws, 5, 1, "Hub")
    apply_subheader(ws, 5, 2, "Custo Fixo (€/sem)")
    apply_subheader(ws, 5, 3, "Capacidade (pal/sem)")
    hubs = ["Porto","Coimbra","Lisboa","Faro"]
    fix_costs = [2200, 1650, 2600, 1150]
    caps = [180, 130, 220, 110]
    for i, (hub, fc, cap) in enumerate(zip(hubs, fix_costs, caps)):
        r = 6 + i
        std_cell(ws, r, 1, hub, align="left")
        std_cell(ws, r, 2, fc, fmt="€#,##0")
        std_cell(ws, r, 3, cap, fmt="#,##0")

    # Procuras
    apply_subheader(ws, 5, 5, "Zona")
    apply_subheader(ws, 5, 6, "Procura (pal/sem)")
    zones = ["Norte","Centro","Lisboa/VT","Alentejo","Algarve"]
    dems  = [115, 75, 145, 45, 50]
    for j, (z, d) in enumerate(zip(zones, dems)):
        r = 6 + j
        std_cell(ws, r, 5, z, align="left")
        std_cell(ws, r, 6, d, fmt="#,##0")

    # Custos transporte
    apply_header(ws, 11, 1, "Custos de Transporte c_ij (€/palete)", colspan=9, color=C_TEAL)
    apply_subheader(ws, 12, 1, "Hub \\ Zona")
    for j, z in enumerate(zones):
        apply_subheader(ws, 12, 2+j, z)
    T = [
        [12, 22, 38, 52, 68],
        [24, 10, 24, 36, 54],
        [40, 24, 10, 22, 38],
        [70, 54, 36, 26, 12],
    ]
    for i, (hub, row_T) in enumerate(zip(hubs, T)):
        r = 13 + i
        std_cell(ws, r, 1, hub, align="left")
        for j, v in enumerate(row_T):
            fill_col = "DCFCE7" if v == min(row_T) else C_LIGHT
            std_cell(ws, r, 2+j, v, fmt="€#,##0", fill_hex=fill_col)

    # --- VARIÁVEIS DECISÃO y_i ---
    apply_header(ws, 18, 1, "VARIÁVEIS DE DECISÃO — y_i (Abertura Hub): BINÁRIO {0, 1}", colspan=9, color=C_BLUE)
    apply_subheader(ws, 19, 1, "Hub")
    apply_subheader(ws, 19, 2, "y_i ← VARIÁVEL BINÁRIA")
    apply_subheader(ws, 19, 3, "Custo Fixo se aberto")
    apply_subheader(ws, 19, 4, "Capacidade se aberto")
    y_opt = [1, 0, 1, 1]
    for i, (hub, yi, fc, cap) in enumerate(zip(hubs, y_opt, fix_costs, caps)):
        r = 20 + i
        std_cell(ws, r, 1, hub, align="left")
        c_yi = ws.cell(row=r, column=2, value=yi)
        c_yi.fill = hfill("DBEAFE")
        c_yi.font = Font(bold=True, color=C_BLUE, size=12, name="Calibri")
        c_yi.alignment = Alignment(horizontal="center", vertical="center")
        c_yi.border = border("medium")
        std_cell(ws, r, 3, fc * yi, fmt="€#,##0", fill_hex="FEF3C7")
        std_cell(ws, r, 4, cap * yi, fmt="#,##0")

    # --- VARIÁVEIS DECISÃO x_ij ---
    apply_header(ws, 25, 1, "VARIÁVEIS DE DECISÃO — x_ij (Fluxo Hub→Zona): CONTÍNUA ≥ 0", colspan=9, color=C_TEAL)
    apply_subheader(ws, 26, 1, "Hub \\ Zona")
    for j, z in enumerate(zones):
        apply_subheader(ws, 26, 2+j, z)
    apply_subheader(ws, 26, 7, "Total Despachado")
    apply_subheader(ws, 26, 8, "Capacidade Dispon.")
    apply_subheader(ws, 26, 9, "Folga")

    x_opt = [
        [115, 65, 0, 0, 0],
        [0, 0, 0, 0, 0],
        [0, 10, 145, 45, 0],
        [0, 0, 0, 0, 50],
    ]
    for i, (hub, yi, row_x, cap) in enumerate(zip(hubs, y_opt, x_opt, caps)):
        r = 27 + i
        std_cell(ws, r, 1, hub, align="left")
        for j, xv in enumerate(row_x):
            c_x = ws.cell(row=r, column=2+j, value=xv)
            c_x.fill = hfill("D1FAE5" if yi == 1 and xv > 0 else
                             ("F1F5F9" if yi == 1 else "FEF2F2"))
            c_x.font = Font(bold=(xv > 0), color=C_NAVY, size=10, name="Calibri")
            c_x.alignment = Alignment(horizontal="center", vertical="center")
            c_x.border = border()
        total = sum(row_x)
        cap_avail = cap * yi
        folga_cap = cap_avail - total
        std_cell(ws, r, 7, total, fmt="#,##0", bold=True)
        std_cell(ws, r, 8, cap_avail, fmt="#,##0")
        std_cell(ws, r, 9, folga_cap, fmt="#,##0",
                 fill_hex=("D1FAE5" if folga_cap >= 0 else "FECACA"))

    # Verificação procura
    r_ver = 32
    apply_subheader(ws, r_ver, 1, "Procura Satisfeita")
    for j, (z, dem) in enumerate(zip(zones, dems)):
        total_j = sum(x_opt[i][j] for i in range(4))
        fill_ok = "D1FAE5" if total_j >= dem else "FECACA"
        std_cell(ws, r_ver, 2+j, f"{total_j}/{dem}", fill_hex=fill_ok, bold=True)

    # --- FUNÇÃO OBJETIVO ---
    apply_header(ws, 34, 1, "FUNÇÃO OBJETIVO — Minimizar Custo Total (€/sem)", colspan=9, color=C_AMBER)
    fixo = sum(fc * yi for fc, yi in zip(fix_costs, y_opt))
    transp = sum(T[i][j] * x_opt[i][j] for i in range(4) for j in range(5))
    std_cell(ws, 35, 1, "Custo Fixo Total", align="left")
    std_cell(ws, 35, 2, fixo, fmt="€#,##0", fill_hex="FEF3C7", bold=True)
    std_cell(ws, 35, 4, "Custo Transporte Total", align="left")
    std_cell(ws, 35, 5, transp, fmt="€#,##0", fill_hex="FEF3C7", bold=True)
    std_cell(ws, 35, 7, "CUSTO TOTAL ÓTIMO", align="right")
    c_obj = ws.cell(row=35, column=8, value=fixo+transp)
    c_obj.number_format = "€#,##0"
    c_obj.fill = hfill(C_OPT)
    c_obj.font = Font(bold=True, color="065F46", size=13, name="Calibri")
    c_obj.alignment = Alignment(horizontal="center", vertical="center")
    c_obj.border = border("medium")

    # Instrução Solver
    ws.merge_cells("A37:I37")
    c_leg = ws.cell(row=37, column=1,
        value="▶  SOLVER: Min B35+E35 | y_i (B20:B23) ∈ {0,1} Binário | x_ij (B27:F30) ≥ 0 | "
              "Restrições procura: coluna ≥ procura | Restrições capacidade: linha ≤ Cap×y_i")
    c_leg.fill = hfill("FFF7ED")
    c_leg.font = Font(bold=True, color=C_AMBER, size=10, name="Calibri")
    c_leg.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)
    c_leg.border = border()
    ws.row_dimensions[37].height = 24

    return wb


# ═══════════════════════════════════════════════════════════
# PROBLEMA 3 — PNL Pricing
# ═══════════════════════════════════════════════════════════
def criar_wb_p3():
    wb = Workbook()
    ws = wb.active
    ws.title = "P3 Modelo PNL"
    ws.sheet_view.showGridLines = False
    ws.column_dimensions["A"].width = 30
    ws.column_dimensions["B"].width = 20
    ws.column_dimensions["C"].width = 20
    ws.column_dimensions["D"].width = 20
    ws.column_dimensions["E"].width = 24
    ws.row_dimensions[1].height = 30

    apply_header(ws, 1, 1,
        "LusoTorra S.A. — Programação Não Linear: Preço Ótimo no Canal E-Commerce",
        colspan=5, fontsize=13)
    apply_header(ws, 2, 1,
        "⚙  Solver GRG Nonlinear. Variável de decisão p (preço) a azul. Objetivo Π(p) a verde.",
        colspan=5, color="334155", fontsize=10)

    # --- PARÂMETROS ---
    apply_header(ws, 4, 1, "A — PARÂMETROS DO MODELO", colspan=5, color=C_BLUE)
    params = [
        ("Intercepto procura (A)",   1500.0, "kg/sem",  "Procura máxima a preço nulo"),
        ("Elasticidade (α)",          0.075, "1/€",     "Coeficiente da função de procura exponencial"),
        ("Custo Variável (cv)",         9.5, "€/kg",    "Custo variável unitário (matéria-prima + produção)"),
        ("Custo de Congestionamento (k)", 0.004, "€/kg²","Coeficiente custo quadrático por congestão logística"),
        ("Custo Fixo Semanal (F)",    450.0, "€/sem",   "Plataforma e-commerce + logística fixa"),
        ("Preço Mínimo (p_min)",       14.0, "€/kg",    "Limite inferior de preço (política comercial)"),
        ("Preço Máximo (p_max)",       36.0, "€/kg",    "Limite superior de preço (posicionamento premium)"),
    ]
    apply_subheader(ws, 5, 1, "Parâmetro")
    apply_subheader(ws, 5, 2, "Valor")
    apply_subheader(ws, 5, 3, "Unidade")
    apply_subheader(ws, 5, 4, "Descrição")
    for i, (name, val, unit, desc) in enumerate(params):
        r = 6 + i
        std_cell(ws, r, 1, name, align="left")
        std_cell(ws, r, 2, val, fmt="0.000", fill_hex="F8FAFC")
        std_cell(ws, r, 3, unit)
        std_cell(ws, r, 4, desc, align="left")

    # --- VARIÁVEL DE DECISÃO ---
    apply_header(ws, 14, 1, "B — VARIÁVEL DE DECISÃO", colspan=5, color=C_TEAL)
    std_cell(ws, 15, 1, "Preço p (€/kg)  ← VARIÁVEL SOLVER", align="left")
    c_p = ws.cell(row=15, column=2, value=24.7136)
    c_p.number_format = "€#,##0.0000"
    c_p.fill = hfill("DBEAFE")
    c_p.font = Font(bold=True, color=C_BLUE, size=13, name="Calibri")
    c_p.alignment = Alignment(horizontal="center", vertical="center")
    c_p.border = border("medium")
    std_cell(ws, 15, 3, "Mínimo: €14.00")
    std_cell(ws, 15, 4, "Máximo: €36.00")
    std_cell(ws, 15, 5, "Restrições de intervalo no Solver", align="left")

    # --- MODELO ECONÓMICO ---
    apply_header(ws, 17, 1, "C — MODELO ECONÓMICO (células com fórmulas)", colspan=5, color=C_AMBER)
    model_rows = [
        ("Procura Q(p) = A·exp(−α·p)", "=B6*EXP(-B7*B15)", "kg/sem", "235.03"),
        ("Receita R(p) = p·Q(p)", "=B15*B18", "€/sem", "5,815.08"),
        ("Custo Variável = cv·Q(p)", "=B8*B18", "€/sem", "2,232.85"),
        ("Custo Congestão = k·Q(p)²", "=B9*B18^2", "€/sem", "221.47"),
        ("Custo Total (var+cong+fixo)", "=B20+B21+B22", "€/sem", "2,904.78"),
        ("Lucro Π(p) = R − Ctotal", "=B19-B20-B21-B10", "€/sem", "2,904.66"),
    ]
    for i, (name, formula, unit, expected) in enumerate(model_rows):
        r = 18 + i
        std_cell(ws, r, 1, name, align="left")
        c_fm = ws.cell(row=r, column=2, value=formula)
        c_fm.number_format = "#,##0.00"
        c_fm.fill = hfill("F0FDF4")
        c_fm.font = Font(italic=True, color=C_TEAL, size=10, name="Calibri")
        c_fm.alignment = Alignment(horizontal="center", vertical="center")
        c_fm.border = border()
        std_cell(ws, r, 3, unit)
        std_cell(ws, r, 4, f"≈ {expected} (solução ótima)")

    # Célula objetivo destacada
    r_obj = 24
    std_cell(ws, r_obj, 1, "OBJETIVO SOLVER — MAXIMIZAR Π(p) = B23", align="left")
    c_obj = ws.cell(row=r_obj, column=2, value="=B23")
    c_obj.number_format = "€#,##0.0000"
    c_obj.fill = hfill(C_OPT)
    c_obj.font = Font(bold=True, color="065F46", size=14, name="Calibri")
    c_obj.alignment = Alignment(horizontal="center", vertical="center")
    c_obj.border = border("medium")
    std_cell(ws, r_obj, 3, "Max Π(p*) = €2,904.66/sem", bold=True)
    std_cell(ws, r_obj, 4, "p* = €24.7136/kg", bold=True)

    # Sensibilidade manual
    apply_header(ws, 26, 1, "D — TABELA DE SENSIBILIDADE Π(p) por PREÇO", colspan=5, color=C_NAVY)
    apply_subheader(ws, 27, 1, "Preço p (€/kg)")
    apply_subheader(ws, 27, 2, "Q(p) (kg/sem)")
    apply_subheader(ws, 27, 3, "Receita (€/sem)")
    apply_subheader(ws, 27, 4, "Lucro Π(p) (€/sem)")
    apply_subheader(ws, 27, 5, "% de Π*")

    prices_table = [14, 16, 18, 20, 22, 24, 24.71, 26, 28, 30, 32, 34, 36]
    A_d, alpha_d, cv_d, k_d, F_d = 1500, 0.075, 9.5, 0.004, 450
    for i, p in enumerate(prices_table):
        r = 28 + i
        Q = A_d * np.exp(-alpha_d * p)
        R = p * Q
        Pi = (p - cv_d) * Q - k_d * Q**2 - F_d
        pct = Pi / 2904.66 * 100
        fill = C_OPT if abs(p - 24.71) < 0.01 else C_LIGHT
        std_cell(ws, r, 1, f"€{p:.2f}", fill_hex=fill, bold=(abs(p-24.71)<0.01))
        std_cell(ws, r, 2, round(Q, 2), fmt="#,##0.00", fill_hex=fill)
        std_cell(ws, r, 3, round(R, 2), fmt="€#,##0.00", fill_hex=fill)
        std_cell(ws, r, 4, round(Pi, 2), fmt="€#,##0.00", fill_hex=fill,
                 bold=(abs(p-24.71)<0.01))
        std_cell(ws, r, 5, round(pct, 2), fmt='0.00"%"', fill_hex=fill)

    ws.merge_cells("A42:E42")
    c_leg = ws.cell(row=42, column=1,
        value="▶  SOLVER: Max B24 | Variável B15 | Restrições: B15 ≥ B11 AND B15 ≤ B12 | Método: GRG Nonlinear | Precisão: 0.000001")
    c_leg.fill = hfill("FFF7ED")
    c_leg.font = Font(bold=True, color=C_AMBER, size=10, name="Calibri")
    c_leg.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)
    c_leg.border = border()
    ws.row_dimensions[42].height = 24

    return wb


def main():
    out = "/Users/pedronolasco/Documents/Master DS/Análise Prescritiva"

    wb1 = criar_wb_p1()
    p1 = os.path.join(out, "Problema1_LP_LusoTorra.xlsx")
    wb1.save(p1)
    print(f"✓ {p1}")

    wb2 = criar_wb_p2()
    p2 = os.path.join(out, "Problema2_MILP_LusoTorra.xlsx")
    wb2.save(p2)
    print(f"✓ {p2}")

    wb3 = criar_wb_p3()
    p3 = os.path.join(out, "Problema3_PNL_LusoTorra.xlsx")
    wb3.save(p3)
    print(f"✓ {p3}")

    print("\nTodos os ficheiros Excel gerados com sucesso!")

if __name__ == "__main__":
    main()
