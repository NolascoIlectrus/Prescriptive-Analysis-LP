"""Script para gerar o relatório HTML completo a partir dos dados calculados pelos 3 módulos."""

import os
import sys
import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
from problema1_lp  import solve_problema1
from problema2_milp import solve_problema2
from problema3_pnl  import solve_problema3

def fmt_eur(v): return f"€{v:,.2f}"
def fmt_n(v, dp=2): return f"{v:,.{dp}f}"

r1 = solve_problema1()
r2 = solve_problema2()
r3 = solve_problema3()

OUT_HTML = os.path.join(
    os.path.dirname(__file__), "..", "relatorio_src", "relatorio_lusotorra.html"
)
os.makedirs(os.path.dirname(OUT_HTML), exist_ok=True)

GRAFICOS = os.path.join(os.path.dirname(OUT_HTML), "graficos")

def svg_inline(fname):
    path = os.path.join(GRAFICOS, fname)
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            return f.read()
    return f"<p style='color:red'>Gráfico não encontrado: {fname}</p>"

HTML = f"""<!DOCTYPE html>
<html lang="pt">
<head>
<meta charset="UTF-8">
<title>Análise Prescritiva — LusoTorra S.A.</title>
<style>
/* ── RESET & TIPOGRAFIA ─────────────────────────── */
*, *::before, *::after {{ box-sizing: border-box; margin: 0; padding: 0; }}
html {{ font-size: 10.5pt; }}
body {{
  font-family: 'Georgia', 'Times New Roman', serif;
  color: #1a2332;
  background: #fff;
  line-height: 1.65;
}}

/* ── LAYOUT DE PÁGINA ───────────────────────────── */
.page {{
  width: 210mm;
  min-height: 297mm;
  margin: 0 auto 12mm;
  padding: 18mm 20mm 16mm 22mm;
  border: 1px solid #cdd5e0;
  box-shadow: 0 2px 16px rgba(0,0,0,.08);
  background: #fff;
  position: relative;
}}
@media print {{
  body {{ margin: 0; }}
  .page {{
    margin: 0; border: none; box-shadow: none;
    page-break-after: always;
  }}
  .no-break {{ page-break-inside: avoid; }}
}}
.page-num {{
  position: absolute; bottom: 12mm; right: 20mm;
  font-size: 8pt; color: #94a3b8;
}}

/* ── CAPA ───────────────────────────────────────── */
.cover {{
  display: flex; flex-direction: column;
  justify-content: center; align-items: center;
  min-height: 265mm; text-align: center; gap: 10mm;
}}
.cover-logo {{
  font-size: 48pt; letter-spacing: -2px;
  font-weight: 900; color: #1E3A5F;
}}
.cover-logo span {{ color: #0D9488; }}
.cover-tagline {{
  font-size: 11pt; color: #64748b;
  letter-spacing: .08em; text-transform: uppercase;
}}
.cover-title {{
  font-size: 20pt; font-weight: 700; color: #1E3A5F;
  line-height: 1.3; max-width: 155mm;
  border-top: 3px solid #0D9488; border-bottom: 3px solid #0D9488;
  padding: 6mm 0;
}}
.cover-subtitle {{
  font-size: 11.5pt; color: #334155;
}}
.cover-meta {{
  margin-top: 14mm; font-size: 9.5pt; color: #64748b;
  line-height: 1.9;
}}
.cover-meta strong {{ color: #1E3A5F; }}

/* ── TÍTULOS DE SECÇÃO ──────────────────────────── */
h1 {{
  font-size: 15pt; color: #1E3A5F; font-weight: 800;
  border-left: 5px solid #0D9488;
  padding: 2.5mm 0 2.5mm 4mm; margin: 7mm 0 4mm;
}}
h2 {{
  font-size: 12.5pt; color: #2B6CB0; font-weight: 700;
  border-bottom: 1.5px solid #BFDBFE;
  padding-bottom: 1.5mm; margin: 5.5mm 0 3mm;
}}
h3 {{
  font-size: 11pt; color: #0D9488; font-weight: 700;
  margin: 4mm 0 2mm;
}}
h4 {{
  font-size: 10pt; color: #475569; font-weight: 700;
  margin: 3mm 0 1.5mm;
}}

/* ── TEXTO ──────────────────────────────────────── */
p {{ margin-bottom: 2.5mm; text-align: justify; }}
ul, ol {{ margin: 2mm 0 2.5mm 7mm; }}
li {{ margin-bottom: 1mm; }}
strong {{ color: #1E3A5F; }}
em {{ color: #0D9488; }}
.highlight {{ background: #ECFDF5; border-left: 3px solid #0D9488;
  padding: 1.5mm 3mm; margin: 2.5mm 0; border-radius: 2px; }}
.warning {{ background: #FFFBEB; border-left: 3px solid #D97706;
  padding: 1.5mm 3mm; margin: 2.5mm 0; border-radius: 2px; }}
.formula {{
  font-family: 'Courier New', monospace; font-size: 9.5pt;
  background: #F1F5F9; padding: 2mm 4mm; margin: 2.5mm 0;
  border-radius: 3px; color: #1E3A5F;
  border: 1px solid #CBD5E1;
}}
.box {{
  border: 1.5px solid #CBD5E1; border-radius: 4px;
  padding: 3mm 5mm; margin: 3mm 0; background: #F8FAFC;
}}

/* ── TABELAS ────────────────────────────────────── */
table {{
  border-collapse: collapse; width: 100%;
  font-size: 9pt; margin: 3mm 0;
}}
th {{
  background: #1E3A5F; color: #fff; padding: 2mm 2.5mm;
  text-align: center; font-size: 8.5pt;
}}
td {{
  padding: 1.5mm 2.5mm; border: 1px solid #CBD5E1;
  text-align: center; vertical-align: middle;
}}
tr:nth-child(even) td {{ background: #F8FAFC; }}
td.left {{ text-align: left; }}
td.opt {{ background: #D1FAE5 !important; font-weight: 700; color: #065F46; }}
td.binding {{ background: #FEF3C7 !important; font-weight: 700; color: #92400E; }}
td.zero {{ background: #FEF2F2 !important; color: #991B1B; }}
td.shadow {{ background: #FEF9C3 !important; font-weight: 700; color: #78350F; }}

/* ── GRÁFICOS ───────────────────────────────────── */
.fig-wrap {{
  margin: 4mm 0 2mm; text-align: center;
}}
.fig-wrap svg {{
  max-width: 100%; height: auto; border-radius: 4px;
  border: 1px solid #E2E8F0;
}}
.fig-caption {{
  font-size: 8.5pt; color: #64748b; margin-top: 1.5mm;
  font-style: italic;
}}

/* ── GRADE 2-COLUNAS ────────────────────────────── */
.cols2 {{
  display: grid; grid-template-columns: 1fr 1fr; gap: 4mm;
  margin: 2.5mm 0;
}}
.cols3 {{
  display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 3mm;
  margin: 2.5mm 0;
}}
.kpi {{
  border: 1.5px solid #CBD5E1; border-radius: 5px;
  padding: 3mm 4mm; background: #F8FAFC; text-align: center;
}}
.kpi .value {{
  font-size: 16pt; font-weight: 800; color: #1E3A5F;
  line-height: 1.1;
}}
.kpi .label {{
  font-size: 8pt; color: #64748b; text-transform: uppercase;
  letter-spacing: .07em;
}}
.kpi.green {{ border-color: #0D9488; background: #ECFDF5; }}
.kpi.green .value {{ color: #0D9488; }}
.kpi.amber {{ border-color: #D97706; background: #FFFBEB; }}
.kpi.amber .value {{ color: #D97706; }}

/* ── SUMÁRIO EXECUTIVO ──────────────────────────── */
.summary-row {{
  display: grid; grid-template-columns: 36mm 1fr; gap: 3mm;
  align-items: start; margin-bottom: 2.5mm;
}}
.summary-label {{
  font-size: 8pt; font-weight: 700; color: #1E3A5F;
  text-transform: uppercase; letter-spacing: .06em;
  padding-top: .5mm;
}}
</style>
</head>
<body>

<!-- ══════════════════════════════════════════════
     PÁGINA 1 — CAPA
════════════════════════════════════════════════ -->
<div class="page">
  <div class="cover">
    <div class="cover-logo">Luso<span>Torra</span></div>
    <div class="cover-tagline">Empresa Portuguesa de Torrefação e Comércio de Café</div>
    <div class="cover-title">
      Análise Prescritiva &amp; Otimização Matemática<br>
      Projeto de Grupo — Modelos de Decisão
    </div>
    <div class="cover-subtitle">
      Programação Linear · Programação Inteira Mista · Programação Não Linear
    </div>
    <div class="cover-meta">
      <strong>Cadeira:</strong> Análise Prescritiva — Mestrado em Data Science<br>
      <strong>Empresa fictícia:</strong> LusoTorra, S.A. (Aveiro, Portugal)<br>
      <strong>Data:</strong> Novembro de 2026<br>
      <strong>Ferramentas:</strong> Python 3.15 · SciPy HiGHS · openpyxl · Excel Solver
    </div>
  </div>
  <div class="page-num">1</div>
</div>

<!-- ══════════════════════════════════════════════
     PÁGINA 2 — SUMÁRIO EXECUTIVO + ENQUADRAMENTO
════════════════════════════════════════════════ -->
<div class="page">
  <h1>Sumário Executivo</h1>
  <p>
    Este relatório documenta a aplicação de três paradigmas de <strong>otimização matemática</strong>
    a problemas reais da empresa fictícia <em>LusoTorra, S.A.</em>, torrefadora portuguesa com
    operações em produção, logística e comércio eletrónico de café.
    Os três modelos — Programação Linear (PL), Programação Inteira Mista (MILP) e Programação
    Não Linear (PNL) — foram resolvidos em Python com SciPy/HiGHS e validados em Excel Solver.
  </p>

  <div class="cols3" style="margin:4mm 0;">
    <div class="kpi green">
      <div class="value">{fmt_eur(r1["z_opt"])}</div>
      <div class="label">Lucro/sem (PL)</div>
    </div>
    <div class="kpi amber">
      <div class="value">{fmt_eur(r2["z_milp"])}</div>
      <div class="label">Custo mín/sem (MILP)</div>
    </div>
    <div class="kpi green">
      <div class="value">{fmt_eur(r3["pi_ref"])}</div>
      <div class="label">Lucro/sem (PNL)</div>
    </div>
  </div>

  <div class="box">
    <div class="summary-row"><span class="summary-label">Problema 1 (PL)</span>
    <span>Mix ótimo de 4 produtos de café com 4 restrições de recursos. Lucro semanal <strong>{fmt_eur(r1["z_opt"])}</strong>:
    2 000 kg Blend Clássico + 250 kg Arábica Reserva + 500 kg Descafeinado.
    Análise de dualidade e sensibilidade completa. Folga nula em 3 de 4 recursos.</span></div>

    <div class="summary-row"><span class="summary-label">Problema 2 (MILP)</span>
    <span>Decisão de localização de centros logísticos entre 4 hubs (Porto, Coimbra, Lisboa, Faro)
    para 5 zonas regionais. Solução ótima: abrir <strong>Porto + Lisboa + Faro</strong>.
    Custo total <strong>{fmt_eur(r2["z_milp"])}/sem</strong>. Gap de integralidade: {r2["gap_rel_milp"]:.1f}%.</span></div>

    <div class="summary-row"><span class="summary-label">Problema 3 (PNL)</span>
    <span>Preço ótimo no canal e-commerce com procura exponencial e custos de congestionamento.
    Preço ótimo <strong>p* = €{r3["p_ref"]:.4f}/kg</strong>, Q* = {r3["q_ref"]:.0f} kg/sem,
    Π* = <strong>{fmt_eur(r3["pi_ref"])}/sem</strong>. Validado por 4 métodos numéricos.</span></div>
  </div>

  <h1>1. Enquadramento Empresarial</h1>
  <p>
    A <strong>LusoTorra, S.A.</strong> é uma empresa de torrefação de café fundada em 1997, com sede
    em Aveiro. Opera três linhas de negócio distintas com problemáticas de otimização independentes:
  </p>
  <ul>
    <li><strong>Produção:</strong> decisão semanal do <em>mix</em> de quatro blends de café torrado,
        sujeito a limitações de torrefação, embalamento, stock de grão arábica certificado e controlo
        de qualidade.</li>
    <li><strong>Logística:</strong> decisão estratégica de localização de centros de distribuição
        regionais, com custos fixos de operação, capacidades máximas e procura regional a satisfazer.</li>
    <li><strong>E-Commerce:</strong> definição do preço ótimo de venda no canal digital, com função
        de procura exponencial e custos de congestionamento logístico quadráticos.</li>
  </ul>
  <p>
    Cada problema foi formulado como um programa matemático, resolvido numericamente e analisado
    em profundidade, incluindo <em>dualidade</em>, <em>análise de sensibilidade</em>,
    <em>gap de integralidade</em> e <em>comparação de métodos numéricos</em>.
  </p>

  <div class="page-num">2</div>
</div>

<!-- ══════════════════════════════════════════════
     PÁGINA 3 — PROBLEMA 1: FORMULAÇÃO + SOLUÇÃO
════════════════════════════════════════════════ -->
<div class="page">
  <h1>2. Problema 1 — Programação Linear: Mix de Produção</h1>

  <h2>2.1 Formulação Matemática</h2>
  <p>
    Seja x<sub>j</sub> a quantidade (kg/semana) do produto j produzido,
    com j ∈ {{1=Blend Clássico, 2=Arábica Reserva, 3=Descafeinado Suave, 4=Edição Barista}}.
  </p>

  <div class="formula">
    max Z = 6.5 x₁ + 11.0 x₂ + 9.0 x₃ + 12.0 x₄<br><br>
    s.a.:<br>
    &nbsp;&nbsp;0.04 x₁ + 0.06 x₂ + 0.05 x₃ + 0.09 x₄ ≤ 120 &nbsp;&nbsp;&nbsp;(Torrefação, h/sem)<br>
    &nbsp;&nbsp;0.03 x₁ + 0.04 x₂ + 0.05 x₃ + 0.07 x₄ ≤  95 &nbsp;&nbsp;&nbsp;(Embalamento, h/sem)<br>
    &nbsp;&nbsp;0.50 x₁ + 1.00 x₂ + 0.70 x₃ + 0.95 x₄ ≤ 1600 &nbsp;&nbsp;(Arábica Certificada, kg)<br>
    &nbsp;&nbsp;0.01 x₁ + 0.02 x₂ + 0.04 x₃ + 0.06 x₄ ≤  60 &nbsp;&nbsp;&nbsp;(Controlo Qualidade, h/sem)<br>
    &nbsp;&nbsp;x₁, x₂, x₃, x₄ ≥ 0
  </div>

  <h2>2.2 Solução Ótima e Plano de Produção</h2>

  <table>
    <tr>
      <th>Produto</th><th>Código</th><th>x* (kg/sem)</th>
      <th>Margem (€/kg)</th><th>Contribuição (€/sem)</th><th>Custo Reduzido</th>
    </tr>
    {"".join(f'''<tr>
      <td class="left">{r["variavel"].split("(")[0].strip()}</td>
      <td>{"x" + str(i+1)}</td>
      <td class="{"opt" if r["x_opt"]>0 else "zero"}">{r["x_opt"]:,.0f}</td>
      <td>€{r["c_atual"]:.2f}</td>
      <td class="{"opt" if r["x_opt"]>0 else ""}">{fmt_eur(r["x_opt"]*r["c_atual"])}</td>
      <td class="{"zero" if r["custo_reduzido"]<0 else ""}">{r["custo_reduzido"]:+.4f}</td>
    </tr>''' for i, r in enumerate(r1["obj_sensitivity"]))}
    <tr style="background:#EBF4FF;">
      <td colspan="4" class="left"><strong>TOTAL (Lucro Ótimo Z*)</strong></td>
      <td class="opt"><strong>{fmt_eur(r1["z_opt"])}</strong></td>
      <td>—</td>
    </tr>
  </table>

  <div class="highlight">
    <strong>Interpretação:</strong> A base ótima é {{x₁, x₂, x₃}} — três produtos no mix.
    A <em>Edição Barista (x₄)</em> não entra no mix porque o seu custo reduzido é
    <strong>RC₄ = −€1.71/kg</strong>: seria necessária uma margem mínima de
    <strong>€13.71/kg</strong> (vs. €12.00 atual) para que fosse competitiva.
    A dualidade forte é verificada: Z* = W* = <strong>{fmt_eur(r1["z_opt"])}</strong>.
  </div>

  <div class="fig-wrap">
    {svg_inline("fig1_lp_producao_recursos.svg")}
    <div class="fig-caption">Fig. 1 — Mix de produção ótimo (esq.) e utilização de recursos com preços sombra (dir.).</div>
  </div>

  <div class="page-num">3</div>
</div>

<!-- ══════════════════════════════════════════════
     PÁGINA 4 — P1: DUAL + SENSIBILIDADE
════════════════════════════════════════════════ -->
<div class="page">
  <h2>2.3 Dualidade</h2>
  <p>
    O <strong>problema dual</strong> associado ao primal é: min W = 120y₁ + 95y₂ + 1600y₃ + 60y₄,
    s.a. Aᵀy ≥ c, y ≥ 0. Pela Dualidade Forte (Z* = W*) e pelas condições de
    <em>Folga Complementar</em>:
  </p>
  <ul>
    <li>Restrições ativas no primal (folga = 0) ↔ y*ᵢ &gt; 0 no dual (preços sombra positivos).</li>
    <li>Variáveis básicas no primal ↔ custo reduzido = 0.</li>
    <li>Variáveis não básicas (x₄ = 0) ↔ folga positiva no dual (RC₄ &lt; 0).</li>
  </ul>

  <table>
    <tr><th>Recurso</th><th>Uso</th><th>Capacidade</th><th>Folga</th><th>Preço Sombra (λ*)</th></tr>
    {"".join(f'''<tr>
      <td class="left">{row["recurso"]}</td>
      <td>{row["utilizado"]:.2f}</td>
      <td>{row["atual"]:.2f}</td>
      <td class="{"binding" if row["folga"]<0.01 else "opt"}">{row["folga"]:.2f}</td>
      <td class="{"shadow" if row["preco_sombra"]>0 else ""}">{fmt_eur(row["preco_sombra"])}</td>
    </tr>''' for row in r1["rhs_sensitivity"])}
  </table>

  <div class="highlight">
    <strong>Preço Sombra da Torrefação (λ₁* = €64.29/h):</strong> cada hora adicional de
    torrefação por semana gera +€64.29 de lucro. O Controlo de Qualidade tem λ₄* = 0
    porque tem folga de 15 horas — não é uma restrição ativa.
  </div>

  <h2>2.4 Análise de Sensibilidade</h2>

  <div class="cols2">
    <div>
      <h3>Sensibilidade dos Recursos (bᵢ)</h3>
      <table>
        <tr><th>Recurso</th><th>Atual</th><th>Min.</th><th>Máx.</th><th>λ*</th></tr>
        {"".join(f'''<tr>
          <td class="left">{row["recurso"].split("(")[0].strip()}</td>
          <td>{row["atual"]:.2f}</td>
          <td>{row["min_val"]:.2f}</td>
          <td>{"∞" if not np.isfinite(row["max_val"]) else f"{row['max_val']:.2f}"}</td>
          <td class="{"shadow" if row["preco_sombra"]>0 else ""}">{row["preco_sombra"]:.4f}</td>
        </tr>''' for row in r1["rhs_sensitivity"])}
      </table>
    </div>
    <div>
      <h3>Sensibilidade das Margens (cⱼ)</h3>
      <table>
        <tr><th>Produto</th><th>Atual</th><th>Min. c</th><th>Máx. c</th></tr>
        {"".join(f'''<tr>
          <td class="left">{row["variavel"].split("(")[0].strip()}</td>
          <td>€{row["c_atual"]:.2f}</td>
          <td>{"−∞" if not np.isfinite(row["min_val"]) else f"€{row['min_val']:.4f}"}</td>
          <td>€{row["max_val"]:.4f}</td>
        </tr>''' for row in r1["obj_sensitivity"])}
      </table>
    </div>
  </div>

  <div class="fig-wrap">
    {svg_inline("fig2_lp_sensibilidade.svg")}
    <div class="fig-caption">Fig. 2 — Intervalos de sensibilidade dos recursos bᵢ (esq.) e das margens cⱼ (dir.).</div>
  </div>

  <p>
    Os intervalos de sensibilidade dos recursos foram calculados exactamente via B⁻¹ a partir da
    base ótima B = [a₁ a₂ a₃ s₄], usando a condição x_B + B⁻¹eᵢ·Δbᵢ ≥ 0. Para os coeficientes
    da função objetivo, aplicou-se a condição de que todos os custos reduzidos das variáveis
    não-básicas se mantêm não-positivos (problema de maximização).
  </p>

  <div class="page-num">4</div>
</div>

<!-- ══════════════════════════════════════════════
     PÁGINA 5 — PROBLEMA 2: MILP
════════════════════════════════════════════════ -->
<div class="page">
  <h1>3. Problema 2 — MILP: Localização de Centros Logísticos</h1>

  <h2>3.1 Formulação Matemática</h2>
  <p>
    Seja yᵢ ∈ {{0,1}} a variável binária de abertura do hub i, e xᵢⱼ ≥ 0 o fluxo de paletes
    do hub i para a zona j (i ∈ {{Porto, Coimbra, Lisboa, Faro}},
    j ∈ {{Norte, Centro, Lisboa/VT, Alentejo, Algarve}}).
  </p>
  <div class="formula">
    min Z = Σᵢ Fᵢyᵢ + Σᵢ Σⱼ cᵢⱼxᵢⱼ<br><br>
    s.a.:<br>
    &nbsp;&nbsp;Σᵢ xᵢⱼ ≥ dⱼ &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;∀j &nbsp;&nbsp;(satisfação da procura)<br>
    &nbsp;&nbsp;Σⱼ xᵢⱼ ≤ Capᵢ · yᵢ &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;∀i &nbsp;&nbsp;(capacidade e ativação)<br>
    &nbsp;&nbsp;yᵢ ∈ {{0,1}}, &nbsp;xᵢⱼ ≥ 0
  </div>

  <div class="cols2">
    <div>
      <h4>Parâmetros — Hubs</h4>
      <table>
        <tr><th>Hub</th><th>Custo Fixo</th><th>Capacidade</th></tr>
        <tr><td class="left">Porto</td><td>€2 200</td><td>180 pal/sem</td></tr>
        <tr><td class="left">Coimbra</td><td>€1 650</td><td>130 pal/sem</td></tr>
        <tr><td class="left">Lisboa</td><td>€2 600</td><td>220 pal/sem</td></tr>
        <tr><td class="left">Faro</td><td>€1 150</td><td>110 pal/sem</td></tr>
      </table>
    </div>
    <div>
      <h4>Parâmetros — Zonas</h4>
      <table>
        <tr><th>Zona</th><th>Procura (pal/sem)</th></tr>
        {"".join(f"<tr><td class='left'>{z}</td><td>{d}</td></tr>" for z,d in zip(["Norte","Centro","Lisboa/VT","Alentejo","Algarve"],[115,75,145,45,50]))}
        <tr style="background:#EBF4FF;"><td class="left"><strong>Total</strong></td><td><strong>430</strong></td></tr>
      </table>
    </div>
  </div>

  <h2>3.2 Solução Ótima MILP</h2>
  <div class="highlight">
    <strong>Hubs abertos:</strong> Porto (y₁=1) · Lisboa (y₃=1) · Faro (y₄=1) · Coimbra fecha (y₂=0)<br>
    <strong>Custo Total:</strong> €{r2["z_milp"]:,.0f}/sem = Fixo €{r2["fixed_cost_milp"]:,.0f} + Transporte €{r2["transp_cost_milp"]:,.0f}
  </div>

  <table>
    <tr><th>Hub \ Zona</th><th>Norte</th><th>Centro</th><th>Lisboa/VT</th><th>Alentejo</th><th>Algarve</th><th>Total</th><th>Capacidade</th></tr>
    {"".join(f'''<tr>
      <td class="left"><strong>{hub}</strong></td>
      {"".join(f'<td class="{"opt" if r2["x_milp"][i,j]>0 else ""}">{ int(r2["x_milp"][i,j]) }</td>' for j in range(5))}
      <td class="{"binding" if int(sum(r2["x_milp"][i,:]))==r2["Cap"][i]*r2["y_milp"][i] else ""}">{ int(sum(r2["x_milp"][i,:])) }</td>
      <td>{ int(r2["Cap"][i]*r2["y_milp"][i]) }</td>
    </tr>''' for i, hub in enumerate(["Porto","Coimbra","Lisboa","Faro"]))}
    <tr style="background:#EBF4FF;">
      <td class="left"><strong>Procura Satisfeita</strong></td>
      {"".join(f'<td class="opt"><strong>{int(sum(r2["x_milp"][:,j]))}</strong></td>' for j in range(5))}
      <td colspan="2"></td>
    </tr>
  </table>

  <h2>3.3 Relaxação Linear e Gap de Integralidade</h2>
  <div class="cols3">
    <div class="kpi">
      <div class="value">{fmt_eur(r2["z_lp"])}</div>
      <div class="label">Relaxação LP (Z_LP)</div>
    </div>
    <div class="kpi green">
      <div class="value">{fmt_eur(r2["z_milp"])}</div>
      <div class="label">Ótimo MILP (Z_IP)</div>
    </div>
    <div class="kpi amber">
      <div class="value">{r2["gap_rel_milp"]:.1f}%</div>
      <div class="label">Gap de Integralidade</div>
    </div>
  </div>

  <p>
    A relaxação linear (y fracionário) dá Z_LP = {fmt_eur(r2["z_lp"])}, que é um limite inferior
    (lower bound) do problema inteiro. O <em>gap de integralidade</em>
    (Z_IP − Z_LP) / Z_IP = <strong>{r2["gap_rel_milp"]:.2f}%</strong>, indicando que a restrição
    de integralidade tem impacto moderado no custo. O arredondamento ingénuo (y ≥ 0.5 → 1)
    abre os 4 hubs e dá {fmt_eur(r2["z_round"])}/sem, sendo <strong>+{(r2["z_round"]-r2["z_milp"])/r2["z_milp"]*100:.1f}%</strong>
    mais caro que o MILP exato. A matriz de restrições não é totalmente unimodular (det de submatriz = 180 ≠ ±1),
    justificando a necessidade de Branch-and-Cut.
  </p>

  <div class="fig-wrap">
    {svg_inline("fig3_milp_comparacao.svg")}
    <div class="fig-caption">Fig. 3 — Comparação de custos LP vs MILP vs arredondamento (esq.) e variáveis de abertura yᵢ (dir.).</div>
  </div>

  <div class="page-num">5</div>
</div>

<!-- ══════════════════════════════════════════════
     PÁGINA 6 — PROBLEMA 3: PNL
════════════════════════════════════════════════ -->
<div class="page">
  <h1>4. Problema 3 — Programação Não Linear: Pricing E-Commerce</h1>

  <h2>4.1 Formulação Matemática</h2>
  <p>
    A procura semanal é modelada por uma função exponencial decrescente:
    Q(p) = A·exp(−α·p), com A = 1 500 kg e α = 0.075 €⁻¹.
    O lucro semanal inclui receita, custo variável, custo de congestionamento (quadrático) e custo fixo:
  </p>
  <div class="formula">
    max Π(p) = (p − cv)·Q(p) − k·Q(p)² − F<br>
    s.a.: &nbsp;p_min ≤ p ≤ p_max &nbsp;(14 ≤ p ≤ 36 €/kg)<br><br>
    onde: Q(p) = 1500·exp(−0.075p), cv = €9.50/kg, k = 0.004 €/kg², F = €450/sem
  </div>

  <p>
    Calculando as condições de 1.ª e 2.ª ordem:
  </p>
  <div class="formula">
    Π'(p) = Q(p)·[1 − α·(p − cv) + 2k·α·Q(p)] = 0 &nbsp;&nbsp;&nbsp;&nbsp;(condição necessária)<br>
    Π''(p) = dΠ'/dp &lt; 0 &nbsp;∀p ∈ [14, 36] &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;(concavidade global)
  </div>

  <div class="warning">
    <strong>Concavidade:</strong> Π''(p) ∈ [−90.25, −1.01] &lt; 0 em todo o domínio, logo Π(p)
    é <em>estritamente côncava</em> em [14, 36]. Qualquer ótimo local é o ótimo global — todos
    os métodos numéricos convergem para o mesmo p*.
  </div>

  <h2>4.2 Solução Ótima</h2>
  <div class="cols3">
    <div class="kpi green">
      <div class="value">€{r3["p_ref"]:.4f}</div>
      <div class="label">Preço Ótimo p*</div>
    </div>
    <div class="kpi">
      <div class="value">{r3["q_ref"]:.1f} kg</div>
      <div class="label">Procura Q(p*)/sem</div>
    </div>
    <div class="kpi green">
      <div class="value">{fmt_eur(r3["pi_ref"])}</div>
      <div class="label">Lucro Π(p*)/sem</div>
    </div>
  </div>

  <h2>4.3 Comparação dos Métodos Numéricos</h2>
  <table>
    <tr>
      <th>Método</th><th>It.</th><th>p* encontrado</th>
      <th>Π(p*) (€/sem)</th><th>|p−p*|</th><th>Avaliações Π'</th>
    </tr>
    {"".join(f'''<tr>
      <td class="left">{m["metodo"]}</td>
      <td>{m["iteracoes"]}</td>
      <td class="opt">€{m["p_opt"]:.6f}</td>
      <td>{m["pi_opt"]:,.4f}</td>
      <td>{m["erro_p"]:.2e}</td>
      <td>{m["aval_derivada"]}</td>
    </tr>''' for m in r3["methods"])}
  </table>

  <p>
    O <strong>Método de Newton</strong> converge em apenas <strong>6 iterações</strong> —
    convergência quadrática típica de métodos de 2.ª ordem. O <strong>Gradiente Ascendente</strong>
    com η = 0.05 converge em 8 iterações, mas é sensível ao passo: η = 0.12 causa oscilação
    (500 iterações sem convergência). A <strong>Bisseção</strong> e a <strong>Secção de Ouro</strong>
    convergem linearmente, necessitando de 25–36 iterações para atingir tolerância 10⁻⁶.
  </p>

  <div class="fig-wrap">
    {svg_inline("fig4_pnl_convergencia.svg")}
    <div class="fig-caption">Fig. 4 — Curva de lucro Π(p) com p* assinalado (esq.) e convergência log₁₀|pₖ−p*| de cada método (dir.).</div>
  </div>

  <div class="page-num">6</div>
</div>

<!-- ══════════════════════════════════════════════
     PÁGINA 7 — ANÁLISE COMPARATIVA + CONCLUSÕES
════════════════════════════════════════════════ -->
<div class="page">
  <h1>5. Análise Comparativa dos Modelos</h1>

  <table>
    <tr>
      <th>Dimensão</th>
      <th>Prob. 1 — PL</th>
      <th>Prob. 2 — MILP</th>
      <th>Prob. 3 — PNL</th>
    </tr>
    <tr>
      <td class="left"><strong>Tipo de variáveis</strong></td>
      <td>Contínuas ≥ 0</td>
      <td>Binárias y + Cont. x</td>
      <td>Contínua (p)</td>
    </tr>
    <tr>
      <td class="left"><strong>Função objetivo</strong></td>
      <td>Linear (max)</td>
      <td>Linear (min)</td>
      <td>Não linear (max)</td>
    </tr>
    <tr>
      <td class="left"><strong>Restrições</strong></td>
      <td>4 lineares de ≤</td>
      <td>9 lineares mistas</td>
      <td>2 bound constraints</td>
    </tr>
    <tr>
      <td class="left"><strong>Solver utilizado</strong></td>
      <td>HiGHS Simplex</td>
      <td>HiGHS Branch-and-Cut</td>
      <td>SciPy Brent + 4 métodos</td>
    </tr>
    <tr>
      <td class="left"><strong>Garantia de ótimo global</strong></td>
      <td class="opt">Sim (problema convexo)</td>
      <td class="opt">Sim (B&C exato)</td>
      <td class="opt">Sim (Π côncava)</td>
    </tr>
    <tr>
      <td class="left"><strong>Dualidade</strong></td>
      <td>Forte (Z* = W*)</td>
      <td>Gap = 14.5%</td>
      <td>KKT satisfeitas</td>
    </tr>
    <tr>
      <td class="left"><strong>Sensibilidade</strong></td>
      <td>Intervalos exatos (B⁻¹)</td>
      <td>Gap de integralidade</td>
      <td>Elasticidade −1.85</td>
    </tr>
    <tr>
      <td class="left"><strong>Resultado ótimo</strong></td>
      <td class="opt">{fmt_eur(r1["z_opt"])}/sem</td>
      <td class="opt">{fmt_eur(r2["z_milp"])}/sem</td>
      <td class="opt">{fmt_eur(r3["pi_ref"])}/sem</td>
    </tr>
  </table>

  <h2>5.1 Valor Conjunto dos Modelos</h2>
  <p>
    Os três modelos endereçam decisões a horizontes temporais distintos:
    o <strong>PL</strong> é operacional (semana a semana), o <strong>MILP</strong>
    é tático/estratégico (decisões de infraestrutura com impacto plurianual), e o
    <strong>PNL de pricing</strong> é comercial (ajuste de preços periódico).
    A sua integração numa cadeia de valor única — produção → distribuição → preço online —
    constitui um ciclo completo de <em>Análise Prescritiva</em>.
  </p>

  <h1>6. Conclusões</h1>

  <div class="box no-break">
    <h3>6.1 Programação Linear (Problema 1)</h3>
    <p>O mix ótimo (2 000 kg Blend Clássico + 250 kg Arábica Reserva + 500 kg Descafeinado)
    gera <strong>€20 250/semana</strong>. Torrefação e embalamento são os recursos críticos
    (folga nula, preços sombra de €64.29 e €35.71/h). O controlo de qualidade tem 15 h de
    folga e λ₄* = 0, pelo que investir neste recurso não melhora o lucro. A <em>Edição Barista</em>
    necessita de margem ≥ €13.71/kg para entrar no mix.</p>
  </div>

  <div class="box no-break">
    <h3>6.2 Programação Inteira Mista (Problema 2)</h3>
    <p>A rede ótima de distribuição abre <strong>Porto, Lisboa e Faro</strong>. Coimbra fecha
    porque os seus custos de transporte médios para as zonas não cobrem o custo fixo marginal.
    O gap de integralidade de <strong>14.49%</strong> demonstra que arredondar a relaxação linear
    é subótimo (+{(r2["z_round"]-r2["z_milp"])/r2["z_milp"]*100:.1f}% de custo). O método
    Branch-and-Cut do HiGHS resolve o problema exatamente em tempo nulo.</p>
  </div>

  <div class="box no-break">
    <h3>6.3 Programação Não Linear (Problema 3)</h3>
    <p>O preço ótimo de <strong>€24.71/kg</strong> posiciona o café premium acima do custo
    variável de €9.50/kg (markup de 160%), gerando procura de 235 kg/sem e lucro de
    <strong>€2 905/sem</strong>. A elasticidade-preço no ótimo é <strong>−1.85</strong>
    (procura elástica): uma redução de 1% no preço aumenta a procura 1.85%.
    Newton-Raphson é o método mais eficiente (6 iterações com convergência quadrática).</p>
  </div>

  <div class="page-num">7</div>
</div>

<!-- ══════════════════════════════════════════════
     PÁGINA 8 — REFERÊNCIAS + APÊNDICE TÉCNICO
════════════════════════════════════════════════ -->
<div class="page">
  <h1>7. Referências Bibliográficas</h1>
  <ol style="line-height: 2.1;">
    <li>Hillier, F.S. &amp; Lieberman, G.J. (2015). <em>Introduction to Operations Research</em> (10.ª ed.). McGraw-Hill.</li>
    <li>Bazaraa, M.S., Jarvis, J.J. &amp; Sherali, H.D. (2010). <em>Linear Programming and Network Flows</em> (4.ª ed.). Wiley.</li>
    <li>Nemhauser, G.L. &amp; Wolsey, L.A. (1988). <em>Integer and Combinatorial Optimization</em>. Wiley.</li>
    <li>Nocedal, J. &amp; Wright, S.J. (2006). <em>Numerical Optimization</em> (2.ª ed.). Springer.</li>
    <li>Virtanen, P. et al. (2020). SciPy 1.0: Fundamental Algorithms for Scientific Computing in Python. <em>Nature Methods</em>, 17, 261–272.</li>
    <li>Huangfu, Q. &amp; Hall, J.A.J. (2018). Parallelizing the dual revised simplex method. <em>Mathematical Programming Computation</em>, 10, 119–142. (HiGHS)</li>
  </ol>

  <h1>8. Apêndice Técnico — Implementação Computacional</h1>
  <h2>8.1 Estrutura de Ficheiros</h2>
  <div class="formula">
    Análise Prescritiva/<br>
    ├── Analise_Prescritiva_trabalhogrupo.pdf &nbsp;&nbsp;&nbsp;← Enunciado<br>
    ├── Problema1_LP_LusoTorra.xlsx &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;← Modelo Excel pronto p/ Solver<br>
    ├── Problema2_MILP_LusoTorra.xlsx<br>
    ├── Problema3_PNL_LusoTorra.xlsx<br>
    ├── codigo/<br>
    │&nbsp;&nbsp;&nbsp;├── problema1_lp.py &nbsp;&nbsp;&nbsp;← Solver PL + dual + sensibilidade<br>
    │&nbsp;&nbsp;&nbsp;├── problema2_milp.py &nbsp;← Solver MILP + relaxação + gap<br>
    │&nbsp;&nbsp;&nbsp;├── problema3_pnl.py &nbsp;&nbsp;← 4 métodos numéricos PNL<br>
    │&nbsp;&nbsp;&nbsp;├── gerar_graficos.py &nbsp;← Gráficos SVG sem dependências<br>
    │&nbsp;&nbsp;&nbsp;├── gerar_excel.py &nbsp;&nbsp;&nbsp;&nbsp;← Ficheiros Excel formatados<br>
    │&nbsp;&nbsp;&nbsp;└── executar_tudo.py &nbsp;&nbsp;← Ponto de entrada único<br>
    └── relatorio_src/<br>
    &nbsp;&nbsp;&nbsp;&nbsp;├── relatorio_lusotorra.html &nbsp;← Este relatório (imprimir PDF)<br>
    &nbsp;&nbsp;&nbsp;&nbsp;└── graficos/*.svg
  </div>

  <h2>8.2 Dependências Python</h2>
  <table>
    <tr><th>Biblioteca</th><th>Versão</th><th>Uso</th></tr>
    <tr><td>Python</td><td>3.15</td><td>Linguagem base</td></tr>
    <tr><td>scipy</td><td>1.18+</td><td>linprog (HiGHS Simplex), milp (Branch-and-Cut), minimize_scalar (Brent)</td></tr>
    <tr><td>numpy</td><td>2.5+</td><td>Álgebra linear, cálculo de B⁻¹, arrays</td></tr>
    <tr><td>openpyxl</td><td>3.1+</td><td>Geração dos ficheiros Excel (.xlsx)</td></tr>
  </table>

  <h2>8.3 Como Executar</h2>
  <div class="formula">
    # Executar todos os modelos e ver resultados no terminal:<br>
    cd "Análise Prescritiva/codigo"<br>
    python3 executar_tudo.py<br><br>
    # Gerar gráficos SVG:<br>
    python3 gerar_graficos.py<br><br>
    # Gerar ficheiros Excel:<br>
    python3 gerar_excel.py<br><br>
    # Gerar este relatório HTML:<br>
    python3 gerar_relatorio.py
  </div>

  <h2>8.4 Instruções Excel Solver</h2>
  <ul>
    <li><strong>P1 (LP):</strong> Dados → Solver | Objetivo: D12 Máx | Variáveis: D6:D9 | Restrições: F16:F19 ≤ G16:G19 AND D6:D9 ≥ 0 | Método: Simplex LP</li>
    <li><strong>P2 (MILP):</strong> Objetivo: H35 Mín | Var. binárias: B20:B23 ∈ {{0,1}} | Var. contínuas: B27:F30 ≥ 0 | Restrições procura e capacidade | Método: Evolutionary ou Branch-and-Bound</li>
    <li><strong>P3 (PNL):</strong> Objetivo: B24 Máx | Variável: B15 | Restrições: B15 ≥ 14 AND B15 ≤ 36 | Método: GRG Nonlinear | Precisão: 1e-6</li>
  </ul>

  <div class="page-num">8</div>
</div>

</body>
</html>
"""

with open(OUT_HTML, "w", encoding="utf-8") as f:
    f.write(HTML)
print(f"✓ Relatório HTML gerado: {os.path.abspath(OUT_HTML)}")
