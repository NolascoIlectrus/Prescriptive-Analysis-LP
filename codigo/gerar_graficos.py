"""
Geração de gráficos vetoriais (SVG) de alta qualidade para o relatório de Análise Prescritiva.
Não requer bibliotecas externas de plotagem (usa apenas NumPy e módulos nativos).
"""

import os
import numpy as np

from problema1_lp import solve_problema1
from problema2_milp import solve_problema2, HUB_NAMES
from problema3_pnl import solve_problema3, profit, d_profit, P_MIN, P_MAX


OUT_DIR = os.path.join(os.path.dirname(__file__), "..", "relatorio_src", "graficos")

FONT = "Inter, -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"
NAVY = "#1E3A5F"
BLUE = "#2B6CB0"
TEAL = "#0D9488"
AMBER = "#D97706"
RED = "#DC2626"
SLATE = "#475569"
LIGHT_GRID = "#E2E8F0"
BG = "#FFFFFF"


def svg_header(w, h):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" '
        f'width="100%" style="font-family:{FONT}; background:{BG};">\n'
    )


def gerar_fig1_lp(r1):
    w, h = 820, 320
    s = [svg_header(w, h)]

    # --- Painel Esquerdo: Mix Ótimo de Produção ---
    s.append(f'<text x="200" y="24" text-anchor="middle" font-size="13" font-weight="700" fill="{NAVY}">Plano Ótimo de Produção (kg/semana)</text>')
    lx, ly, lw, lh = 55, 45, 320, 215
    s.append(f'<line x1="{lx}" y1="{ly+lh}" x2="{lx+lw}" y2="{ly+lh}" stroke="{SLATE}" stroke-width="1.2"/>')
    s.append(f'<line x1="{lx}" y1="{ly}" x2="{lx}" y2="{ly+lh}" stroke="{SLATE}" stroke-width="1.2"/>')

    y_max = 2250.0
    for tick in [0, 500, 1000, 1500, 2000]:
        yy = ly + lh - (tick / y_max) * lh
        s.append(f'<line x1="{lx}" y1="{yy:.1f}" x2="{lx+lw}" y2="{yy:.1f}" stroke="{LIGHT_GRID}" stroke-width="1"/>')
        s.append(f'<text x="{lx-7}" y="{yy+4:.1f}" text-anchor="end" font-size="10" fill="{SLATE}">{tick}</text>')

    labels = ["Blend\nClássico (x1)", "Arábica\nReserva (x2)", "Descaf.\nSuave (x3)", "Edição\nBarista (x4)"]
    vals = r1["x_opt"]
    colors = [BLUE, TEAL, "#3B82F6", RED]
    bw = 48
    gap = (lw - 4 * bw) / 5
    for i, (lab, val, col) in enumerate(zip(labels, vals, colors)):
        bx = lx + gap + i * (bw + gap)
        bh = (val / y_max) * lh
        by = ly + lh - bh
        if bh > 0:
            s.append(f'<rect x="{bx:.1f}" y="{by:.1f}" width="{bw}" height="{bh:.1f}" rx="3" fill="{col}" opacity="0.9"/>')
            s.append(f'<text x="{bx+bw/2:.1f}" y="{by-6:.1f}" text-anchor="middle" font-size="11" font-weight="700" fill="{NAVY}">{val:.0f} kg</text>')
        else:
            s.append(f'<rect x="{bx:.1f}" y="{ly+lh-2}" width="{bw}" height="2" fill="{RED}"/>')
            s.append(f'<text x="{bx+bw/2:.1f}" y="{ly+lh-10}" text-anchor="middle" font-size="10" font-weight="700" fill="{RED}">0 kg</text>')
            s.append(f'<text x="{bx+bw/2:.1f}" y="{ly+lh-24}" text-anchor="middle" font-size="9" fill="{RED}">(CR: -€1.71)</text>')
        for k, line in enumerate(lab.split("\n")):
            s.append(f'<text x="{bx+bw/2:.1f}" y="{ly+lh+15+k*12}" text-anchor="middle" font-size="10" fill="{SLATE}">{line}</text>')

    # --- Painel Direito: Utilização de Recursos & Preços Sombra ---
    s.append(f'<text x="615" y="24" text-anchor="middle" font-size="13" font-weight="700" fill="{NAVY}">Utilização de Recursos e Preços Sombra (λ*)</text>')
    rx, ry, rw, rh = 445, 55, 250, 195
    res_labels = ["Torrefação", "Embalamento", "Arábica Cert.", "Ctrl. Qualidade"]
    for i, row in enumerate(r1["rhs_sensitivity"]):
        pct = (row["utilizado"] / row["atual"]) * 100.0
        yy = ry + i * 48
        s.append(f'<text x="{rx}" y="{yy+12}" font-size="10.5" font-weight="600" fill="{NAVY}">{res_labels[i]}</text>')
        s.append(f'<text x="{rx+rw}" y="{yy+12}" text-anchor="end" font-size="10" fill="{SLATE}">{row["utilizado"]:.0f} / {row["atual"]:.0f} ({pct:.0f}%)</text>')
        s.append(f'<rect x="{rx}" y="{yy+18}" width="{rw}" height="14" rx="3" fill="#F1F5F9"/>')
        bar_col = BLUE if row["folga"] < 1e-6 else TEAL
        s.append(f'<rect x="{rx}" y="{yy+18}" width="{rw * pct / 100.0:.1f}" height="14" rx="3" fill="{bar_col}"/>')
        sp_txt = f'λ* = €{row["preco_sombra"]:.2f}' if row["preco_sombra"] > 0 else "λ* = €0.00 (folga 15h)"
        sp_col = AMBER if row["preco_sombra"] > 0 else SLATE
        s.append(f'<text x="{rx+rw+8}" y="{yy+29}" font-size="10" font-weight="700" fill="{sp_col}">{sp_txt}</text>')

    s.append("</svg>\n")
    with open(os.path.join(OUT_DIR, "fig1_lp_producao_recursos.svg"), "w", encoding="utf-8") as f:
        f.write("".join(s))


def gerar_fig2_sensibilidade(r1):
    w, h = 820, 270
    s = [svg_header(w, h)]

    # --- Esquerda: Sensibilidade dos Recursos b_i (variação percentual permitida) ---
    s.append(f'<text x="205" y="22" text-anchor="middle" font-size="13" font-weight="700" fill="{NAVY}">Intervalo Admissível de Recursos bᵢ (% variação)</text>')
    cx, cy, cw, ch = 225, 45, 160, 175
    s.append(f'<line x1="{cx}" y1="{cy}" x2="{cx}" y2="{cy+ch}" stroke="{NAVY}" stroke-width="1.5"/>')
    s.append(f'<text x="{cx}" y="{cy+ch+16}" text-anchor="middle" font-size="10" fill="{NAVY}">0% (Atual)</text>')
    # Escala -30% a +30%
    scale = 140.0 / 30.0  # px por %
    for pct in [-25, -15, 15, 25]:
        xx = cx + pct * scale
        s.append(f'<line x1="{xx:.1f}" y1="{cy}" x2="{xx:.1f}" y2="{cy+ch}" stroke="{LIGHT_GRID}" stroke-width="1"/>')
        s.append(f'<text x="{xx:.1f}" y="{cy+ch+16}" text-anchor="middle" font-size="9.5" fill="{SLATE}">{pct:+d}%</text>')

    r_names = ["Torrefação (b1)", "Embalamento (b2)", "Arábica (b3)", "Qualidade (b4)"]
    for i, row in enumerate(r1["rhs_sensitivity"]):
        yy = cy + 16 + i * 42
        dec_pct = -(row["dec_perm"] / row["atual"]) * 100.0
        inc_pct = (row["inc_perm"] / row["atual"]) * 100.0 if np.isfinite(row["inc_perm"]) else 28.0
        x_left = cx + max(dec_pct, -28.0) * scale
        x_right = cx + min(inc_pct, 28.0) * scale
        s.append(f'<text x="15" y="{yy+11}" font-size="10.5" font-weight="600" fill="{NAVY}">{r_names[i]}</text>')
        s.append(f'<rect x="{x_left:.1f}" y="{yy}" width="{x_right-x_left:.1f}" height="14" rx="3" fill="{BLUE}" opacity="0.28"/>')
        s.append(f'<line x1="{x_left:.1f}" y1="{yy-2}" x2="{x_left:.1f}" y2="{yy+16}" stroke="{BLUE}" stroke-width="2"/>')
        if np.isfinite(row["inc_perm"]):
            s.append(f'<line x1="{x_right:.1f}" y1="{yy-2}" x2="{x_right:.1f}" y2="{yy+16}" stroke="{BLUE}" stroke-width="2"/>')
            lbl_r = f'+{row["inc_perm"]:.1f}'
        else:
            s.append(f'<text x="{x_right+3:.1f}" y="{yy+11}" font-size="11" font-weight="700" fill="{TEAL}">→ +∞</text>')
            lbl_r = "+∞"
        s.append(f'<text x="{x_left-4:.1f}" y="{yy+11}" text-anchor="end" font-size="9" fill="{SLATE}">-{row["dec_perm"]:.1f}</text>')
        if np.isfinite(row["inc_perm"]):
            s.append(f'<text x="{x_right+4:.1f}" y="{yy+11}" font-size="9" fill="{SLATE}">{lbl_r}</text>')

    # --- Direita: Sensibilidade dos Coeficientes c_j (€/kg) ---
    s.append(f'<text x="615" y="22" text-anchor="middle" font-size="13" font-weight="700" fill="{NAVY}">Intervalo Admissível das Margens cⱼ (€/kg)</text>')
    ox, oy, ow, oh = 530, 45, 260, 175
    p_min, p_max = 4.0, 15.0
    def px_c(v):
        return ox + ((v - p_min) / (p_max - p_min)) * ow

    for tick in [4, 6, 8, 10, 12, 14]:
        xx = px_c(tick)
        s.append(f'<line x1="{xx:.1f}" y1="{oy}" x2="{xx:.1f}" y2="{oy+oh}" stroke="{LIGHT_GRID}" stroke-width="1"/>')
        s.append(f'<text x="{xx:.1f}" y="{oy+oh+16}" text-anchor="middle" font-size="9.5" fill="{SLATE}">€{tick}</text>')

    c_names = ["x1 Blend", "x2 Reserva", "x3 Descaf.", "x4 Barista"]
    for j, row in enumerate(r1["obj_sensitivity"]):
        yy = oy + 16 + j * 42
        lo = row["min_val"] if np.isfinite(row["min_val"]) else p_min
        hi = row["max_val"]
        xl, xh, xc = px_c(lo), px_c(hi), px_c(row["c_atual"])
        s.append(f'<text x="435" y="{yy+11}" font-size="10.5" font-weight="600" fill="{NAVY}">{c_names[j]}</text>')
        col = TEAL if row["x_opt"] > 0 else RED
        s.append(f'<rect x="{xl:.1f}" y="{yy}" width="{xh-xl:.1f}" height="14" rx="3" fill="{col}" opacity="0.28"/>')
        if not np.isfinite(row["min_val"]):
            s.append(f'<text x="{xl-3:.1f}" y="{yy+11}" text-anchor="end" font-size="10" font-weight="700" fill="{RED}">-∞ ←</text>')
        else:
            s.append(f'<line x1="{xl:.1f}" y1="{yy-2}" x2="{xl:.1f}" y2="{yy+16}" stroke="{col}" stroke-width="2"/>')
        s.append(f'<line x1="{xh:.1f}" y1="{yy-2}" x2="{xh:.1f}" y2="{yy+16}" stroke="{col}" stroke-width="2"/>')
        s.append(f'<circle cx="{xc:.1f}" cy="{yy+7}" r="4.5" fill="{NAVY}"/>')
        s.append(f'<text x="{xh+4:.1f}" y="{yy+11}" font-size="9" fill="{SLATE}">€{hi:.2f}</text>')

    s.append("</svg>\n")
    with open(os.path.join(OUT_DIR, "fig2_lp_sensibilidade.svg"), "w", encoding="utf-8") as f:
        f.write("".join(s))


def gerar_fig3_milp(r2):
    w, h = 820, 310
    s = [svg_header(w, h)]

    # --- Esquerda: Comparação de Custos (LP Relaxation vs MILP vs Arredondamento) ---
    s.append(f'<text x="200" y="24" text-anchor="middle" font-size="13" font-weight="700" fill="{NAVY}">Comparação de Custos Semanais (€)</text>')
    lx, ly, lw, lh = 65, 45, 300, 210
    s.append(f'<line x1="{lx}" y1="{ly+lh}" x2="{lx+lw}" y2="{ly+lh}" stroke="{SLATE}" stroke-width="1.2"/>')
    s.append(f'<line x1="{lx}" y1="{ly}" x2="{lx}" y2="{ly+lh}" stroke="{SLATE}" stroke-width="1.2"/>')

    y_max = 15000.0
    for tick in [0, 3000, 6000, 9000, 12000, 15000]:
        yy = ly + lh - (tick / y_max) * lh
        s.append(f'<line x1="{lx}" y1="{yy:.1f}" x2="{lx+lw}" y2="{yy:.1f}" stroke="{LIGHT_GRID}" stroke-width="1"/>')
        s.append(f'<text x="{lx-7}" y="{yy+4:.1f}" text-anchor="end" font-size="9.5" fill="{SLATE}">€{tick//1000}k</text>')

    bars = [
        ("Relaxação\nLinear (LP)", r2["fixed_cost_lp"], r2["transp_cost_lp"], TEAL),
        ("Ótimo Exato\n(MILP)", r2["fixed_cost_milp"], r2["transp_cost_milp"], BLUE),
        ("Arredond.\nIngénuo", 6450.0, r2["z_round"] - 6450.0, AMBER),
    ]
    bw = 56
    gap = (lw - 3 * bw) / 4
    for i, (lab, c_fix, c_tr, col) in enumerate(bars):
        bx = lx + gap + i * (bw + gap)
        h_fix = (c_fix / y_max) * lh
        h_tr = (c_tr / y_max) * lh
        tot = c_fix + c_tr
        y_fix = ly + lh - h_fix
        y_tot = y_fix - h_tr
        s.append(f'<rect x="{bx:.1f}" y="{y_fix:.1f}" width="{bw}" height="{h_fix:.1f}" fill="{col}" opacity="0.92"/>')
        s.append(f'<rect x="{bx:.1f}" y="{y_tot:.1f}" width="{bw}" height="{h_tr:.1f}" fill="{col}" opacity="0.45"/>')
        s.append(f'<text x="{bx+bw/2:.1f}" y="{y_tot-6:.1f}" text-anchor="middle" font-size="10.5" font-weight="700" fill="{NAVY}">€{tot:,.0f}</text>')
        for k, line in enumerate(lab.split("\n")):
            s.append(f'<text x="{bx+bw/2:.1f}" y="{ly+lh+15+k*12}" text-anchor="middle" font-size="10" fill="{SLATE}">{line}</text>')

    # Legenda empilhada
    s.append(f'<rect x="75" y="48" width="10" height="10" fill="{BLUE}" opacity="0.92"/>')
    s.append(f'<text x="89" y="57" font-size="9.5" fill="{SLATE}">Custo Fixo</text>')
    s.append(f'<rect x="155" y="48" width="10" height="10" fill="{BLUE}" opacity="0.45"/>')
    s.append(f'<text x="169" y="57" font-size="9.5" fill="{SLATE}">Transporte</text>')
    s.append(f'<text x="235" y="57" font-size="9.5" font-weight="700" fill="{RED}">Gap: €{r2["gap_abs"]:,.0f} (14.5%)</text>')

    # --- Direita: Decisões y_i (LP Fracionário vs MILP Binário) ---
    s.append(f'<text x="615" y="24" text-anchor="middle" font-size="13" font-weight="700" fill="{NAVY}">Variáveis de Abertura yᵢ: LP vs MILP</text>')
    rx, ry, rw, rh = 460, 45, 320, 210
    s.append(f'<line x1="{rx}" y1="{ry+rh}" x2="{rx+rw}" y2="{ry+rh}" stroke="{SLATE}" stroke-width="1.2"/>')
    s.append(f'<line x1="{rx}" y1="{ry}" x2="{rx}" y2="{ry+rh}" stroke="{SLATE}" stroke-width="1.2"/>')
    for tick in [0.0, 0.25, 0.50, 0.75, 1.0]:
        yy = ry + rh - tick * rh
        dash = ' stroke-dasharray="4,3"' if tick == 0.5 else ''
        col_g = AMBER if tick == 0.5 else LIGHT_GRID
        s.append(f'<line x1="{rx}" y1="{yy:.1f}" x2="{rx+rw}" y2="{yy:.1f}" stroke="{col_g}" stroke-width="1"{dash}/>')
        s.append(f'<text x="{rx-7}" y="{yy+4:.1f}" text-anchor="end" font-size="9.5" fill="{SLATE}">{tick:.2f}</text>')

    grp_w = rw / 4
    for i, hub in enumerate(HUB_NAMES):
        gx = rx + i * grp_w + 14
        bw2 = 22
        h_lp = r2["y_lp"][i] * rh
        h_ip = r2["y_milp"][i] * rh
        s.append(f'<rect x="{gx:.1f}" y="{ry+rh-h_lp:.1f}" width="{bw2}" height="{h_lp:.1f}" rx="2" fill="{TEAL}" opacity="0.85"/>')
        s.append(f'<text x="{gx+bw2/2:.1f}" y="{ry+rh-h_lp-4:.1f}" text-anchor="middle" font-size="9" font-weight="600" fill="{TEAL}">{r2["y_lp"][i]:.2f}</text>')
        if h_ip > 0:
            s.append(f'<rect x="{gx+bw2+4:.1f}" y="{ry+rh-h_ip:.1f}" width="{bw2}" height="{h_ip:.1f}" rx="2" fill="{BLUE}"/>')
            s.append(f'<text x="{gx+bw2+4+bw2/2:.1f}" y="{ry+rh-h_ip-4:.1f}" text-anchor="middle" font-size="9" font-weight="700" fill="{NAVY}">1</text>')
        else:
            s.append(f'<rect x="{gx+bw2+4:.1f}" y="{ry+rh-2}" width="{bw2}" height="2" fill="{RED}"/>')
            s.append(f'<text x="{gx+bw2+4+bw2/2:.1f}" y="{ry+rh-6}" text-anchor="middle" font-size="9" font-weight="700" fill="{RED}">0</text>')
        s.append(f'<text x="{gx+bw2+2:.1f}" y="{ry+rh+16}" text-anchor="middle" font-size="10.5" fill="{NAVY}">{hub}</text>')

    s.append(f'<rect x="640" y="34" width="10" height="10" fill="{TEAL}" opacity="0.85"/>')
    s.append(f'<text x="654" y="43" font-size="9.5" fill="{SLATE}">yᵢ (LP)</text>')
    s.append(f'<rect x="705" y="34" width="10" height="10" fill="{BLUE}"/>')
    s.append(f'<text x="719" y="43" font-size="9.5" fill="{SLATE}">yᵢ (MILP)</text>')

    s.append("</svg>\n")
    with open(os.path.join(OUT_DIR, "fig3_milp_comparacao.svg"), "w", encoding="utf-8") as f:
        f.write("".join(s))


def gerar_fig4_pnl(r3):
    w, h = 820, 310
    s = [svg_header(w, h)]

    # --- Esquerda: Curva de Lucro Π(p) ---
    s.append(f'<text x="200" y="24" text-anchor="middle" font-size="13" font-weight="700" fill="{NAVY}">Lucro Semanal Π(p) no Canal E-Commerce</text>')
    lx, ly, lw, lh = 60, 45, 315, 210
    s.append(f'<line x1="{lx}" y1="{ly+lh}" x2="{lx+lw}" y2="{ly+lh}" stroke="{SLATE}" stroke-width="1.2"/>')
    s.append(f'<line x1="{lx}" y1="{ly}" x2="{lx}" y2="{ly+lh}" stroke="{SLATE}" stroke-width="1.2"/>')

    y_min_pi, y_max_pi = 500.0, 3200.0
    def px_p(p):
        return lx + ((p - P_MIN) / (P_MAX - P_MIN)) * lw
    def py_pi(v):
        return ly + lh - ((v - y_min_pi) / (y_max_pi - y_min_pi)) * lh

    for tick in [1000, 1500, 2000, 2500, 3000]:
        yy = py_pi(tick)
        s.append(f'<line x1="{lx}" y1="{yy:.1f}" x2="{lx+lw}" y2="{yy:.1f}" stroke="{LIGHT_GRID}" stroke-width="1"/>')
        s.append(f'<text x="{lx-7}" y="{yy+4:.1f}" text-anchor="end" font-size="9.5" fill="{SLATE}">€{tick}</text>')
    for p_tick in [14, 18, 22, 26, 30, 34]:
        xx = px_p(p_tick)
        s.append(f'<line x1="{xx:.1f}" y1="{ly}" x2="{xx:.1f}" y2="{ly+lh}" stroke="{LIGHT_GRID}" stroke-width="1"/>')
        s.append(f'<text x="{xx:.1f}" y="{ly+lh+16}" text-anchor="middle" font-size="9.5" fill="{SLATE}">€{p_tick}</text>')
    s.append(f'<text x="{lx+lw/2}" y="{ly+lh+34}" text-anchor="middle" font-size="10.5" fill="{NAVY}">Preço p (€/kg)</text>')

    ps = np.linspace(P_MIN, P_MAX, 120)
    pts = " ".join(f"{px_p(p):.1f},{py_pi(profit(p)):.1f}" for p in ps)
    s.append(f'<polyline fill="none" stroke="{BLUE}" stroke-width="2.5" points="{pts}"/>')

    # Ótimo marcado
    x_opt, y_opt = px_p(r3["p_ref"]), py_pi(r3["pi_ref"])
    s.append(f'<line x1="{x_opt:.1f}" y1="{y_opt:.1f}" x2="{x_opt:.1f}" y2="{ly+lh}" stroke="{RED}" stroke-width="1.2" stroke-dasharray="4,3"/>')
    s.append(f'<line x1="{lx}" y1="{y_opt:.1f}" x2="{x_opt:.1f}" y2="{y_opt:.1f}" stroke="{RED}" stroke-width="1.2" stroke-dasharray="4,3"/>')
    s.append(f'<circle cx="{x_opt:.1f}" cy="{y_opt:.1f}" r="5" fill="{RED}"/>')
    s.append(f'<text x="{x_opt+8:.1f}" y="{y_opt+18:.1f}" font-size="10" font-weight="700" fill="{RED}">p* = €{r3["p_ref"]:.2f}</text>')
    s.append(f'<text x="{x_opt+8:.1f}" y="{y_opt+31:.1f}" font-size="10" font-weight="700" fill="{NAVY}">Π* = €{r3["pi_ref"]:,.2f}</text>')

    # --- Direita: Convergência Log10|p_k - p*| vs Iteração ---
    s.append(f'<text x="615" y="24" text-anchor="middle" font-size="13" font-weight="700" fill="{NAVY}">Convergência Numérica: log₁₀|pₖ − p*|</text>')
    rx, ry, rw, rh = 455, 45, 335, 210
    s.append(f'<line x1="{rx}" y1="{ry+rh}" x2="{rx+rw}" y2="{ry+rh}" stroke="{SLATE}" stroke-width="1.2"/>')
    s.append(f'<line x1="{rx}" y1="{ry}" x2="{rx}" y2="{ry+rh}" stroke="{SLATE}" stroke-width="1.2"/>')

    it_max = 37.0
    e_min, e_max = -10.0, 1.5
    def px_it(k):
        return rx + (k / it_max) * rw
    def py_err(le):
        le_c = max(e_min, min(e_max, le))
        return ry + rh - ((le_c - e_min) / (e_max - e_min)) * rh

    for et in [-10, -8, -6, -4, -2, 0]:
        yy = py_err(et)
        s.append(f'<line x1="{rx}" y1="{yy:.1f}" x2="{rx+rw}" y2="{yy:.1f}" stroke="{LIGHT_GRID}" stroke-width="1"/>')
        s.append(f'<text x="{rx-7}" y="{yy+4:.1f}" text-anchor="end" font-size="9.5" fill="{SLATE}">10^{et}</text>')
    for kt in [0, 5, 10, 15, 20, 25, 30, 35]:
        xx = px_it(kt)
        s.append(f'<line x1="{xx:.1f}" y1="{ry}" x2="{xx:.1f}" y2="{ry+rh}" stroke="{LIGHT_GRID}" stroke-width="1"/>')
        s.append(f'<text x="{xx:.1f}" y="{ry+rh+16}" text-anchor="middle" font-size="9.5" fill="{SLATE}">{kt}</text>')
    s.append(f'<text x="{rx+rw/2}" y="{ry+rh+34}" text-anchor="middle" font-size="10.5" fill="{NAVY}">Iteração (k)</text>')

    styles = [
        ("Newton-Raphson (p0=16.0)", RED, "Newton (6 it)"),
        ("Gradiente Ascendente (η=0.05)", TEAL, "Gradiente η=0.05 (8 it)"),
        ("Gradiente Ascendente (η=0.02)", AMBER, "Gradiente η=0.02 (28 it)"),
        ("Bisseção (em Π'=0)", BLUE, "Bisseção (26 it)"),
        ("Secção de Ouro", "#7C3AED", "Secção de Ouro (36 it)"),
    ]
    p_ref = r3["p_ref"]
    for idx, (m_name, col, leg) in enumerate(styles):
        m_obj = next(m for m in r3["methods"] if m["metodo"] == m_name)
        pts_m = []
        for h_row in m_obj["history"]:
            err = max(abs(h_row["p"] - p_ref), 1e-10)
            pts_m.append(f"{px_it(h_row['iter']):.1f},{py_err(np.log10(err)):.1f}")
        s.append(f'<polyline fill="none" stroke="{col}" stroke-width="2" points="{" ".join(pts_m)}"/>')
        # Legenda compacta no canto superior direito
        ly_leg = ry + 12 + idx * 16
        s.append(f'<line x1="{rx+175}" y1="{ly_leg}" x2="{rx+195}" y2="{ly_leg}" stroke="{col}" stroke-width="2.5"/>')
        s.append(f'<text x="{rx+200}" y="{ly_leg+3.5}" font-size="9.5" fill="{NAVY}">{leg}</text>')

    s.append("</svg>\n")
    with open(os.path.join(OUT_DIR, "fig4_pnl_convergencia.svg"), "w", encoding="utf-8") as f:
        f.write("".join(s))


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    r1 = solve_problema1()
    r2 = solve_problema2()
    r3 = solve_problema3()
    gerar_fig1_lp(r1)
    gerar_fig2_sensibilidade(r1)
    gerar_fig3_milp(r2)
    gerar_fig4_pnl(r3)
    print(f"Gráficos SVG gerados com sucesso em: {os.path.abspath(OUT_DIR)}")


if __name__ == "__main__":
    main()
