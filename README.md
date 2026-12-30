# Prescriptive-Analysis-LP

Projeto de grupo da cadeira de **Análise Prescritiva** Mestrado em Data Science - 2026/2027.

Aplica três paradigmas de otimização matemática a problemas reais da empresa fictícia **LusoTorra, S.A.** (torrefadora portuguesa de café):

| Problema | Tipo | Resultado |
|---|---|---|
| Mix de Produção Semanal | Programação Linear (PL) | Z* = €20 250/sem |
| Localização de Centros Logísticos | Programação Inteira Mista (MILP) | Z* = €12 040/sem |
| Preço Ótimo no E-Commerce | Programação Não Linear (PNL) | p* = €24.71/kg, Π* = €2 905/sem |

## Estrutura

```
Análise Prescritiva/
├── Problema1_LP_LusoTorra.xlsx        ← Modelo Excel pronto para Solver
├── Problema2_MILP_LusoTorra.xlsx
├── Problema3_PNL_LusoTorra.xlsx
├── codigo/
│   ├── problema1_lp.py                ← Solver PL + Dual + Sensibilidade
│   ├── problema2_milp.py              ← Solver MILP + Relaxação + Gap
│   ├── problema3_pnl.py               ← 4 métodos numéricos PNL
│   ├── gerar_graficos.py              ← Gráficos SVG
│   ├── gerar_excel.py                 ← Ficheiros Excel formatados
│   ├── gerar_relatorio.py             ← Relatório HTML (8 páginas)
│   └── executar_tudo.py               ← Ponto de entrada único
└── relatorio_src/
    ├── relatorio_lusotorra.html        ← Relatório completo
    └── graficos/*.svg
```

## Como Executar

```bash
# Instalar dependências
pip install scipy numpy openpyxl

# Executar todos os modelos
cd codigo
python3 executar_tudo.py

# Gerar gráficos, Excel e relatório
python3 gerar_graficos.py
python3 gerar_excel.py
python3 gerar_relatorio.py
```

## Dependências

- Python 3.11+
- `scipy` (HiGHS — Simplex LP, Branch-and-Cut MILP, Brent PNL)
- `numpy`
- `openpyxl`

## Métodos Numéricos Implementados (Problema 3)

- **Newton-Raphson** — convergência quadrática (6 iterações)
- **Gradiente Ascendente** — com análise de passo η
- **Bisseção** — aplicada à condição Π'(p) = 0
- **Secção de Ouro** — busca unimodal sem derivadas

