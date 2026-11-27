"""
Problema 2: Programação Linear Inteira Mista (MILP) — Localização de Centros Logísticos
e Distribuição Regional (LusoTorra, S.A.)
Inclui:
- Resolução do modelo MILP via scipy.optimize.milp (HiGHS Branch-and-Cut)
- Resolução da Relaxação Linear (LP Relaxation)
- Comparação com arredondamento ingénuo da relaxação linear
- Cálculo do intervalo de integralidade e gap de integralidade
- Verificação da propriedade de integralidade (Unimodularidade Total)
"""

import numpy as np
from scipy.optimize import milp, LinearConstraint, Bounds


HUB_NAMES = ["Porto", "Coimbra", "Lisboa", "Faro"]
ZONE_NAMES = ["Norte", "Centro", "Lisboa/VT", "Alentejo", "Algarve"]


def solve_problema2():
    # Custos fixos semanais de operação (€/semana)
    F = np.array([2200.0, 1650.0, 2600.0, 1150.0], dtype=float)
    # Capacidades semanais (paletes/semana)
    Cap = np.array([180.0, 130.0, 220.0, 110.0], dtype=float)
    # Procuras regionais semanais (paletes/semana)
    Dem = np.array([115.0, 75.0, 145.0, 45.0, 50.0], dtype=float)

    # Custos unitários de transporte c_ij (€/palete)
    T = np.array([
        [12.0, 22.0, 38.0, 52.0, 68.0],  # Porto
        [24.0, 10.0, 24.0, 36.0, 54.0],  # Coimbra
        [40.0, 24.0, 10.0, 22.0, 38.0],  # Lisboa
        [70.0, 54.0, 36.0, 26.0, 12.0],  # Faro
    ], dtype=float)

    n_hubs = len(HUB_NAMES)
    n_zones = len(ZONE_NAMES)
    n_vars = n_hubs + n_hubs * n_zones  # 4 binárias + 20 fluxos = 24 variáveis

    c_vec = np.concatenate([F, T.flatten()])

    rows = []
    lbs = []
    ubs = []

    # 1. Restrições de satisfação da procura: sum_i x_ij >= Dem[j]
    for j in range(n_zones):
        row = np.zeros(n_vars)
        for i in range(n_hubs):
            row[n_hubs + i * n_zones + j] = 1.0
        rows.append(row)
        lbs.append(Dem[j])
        ubs.append(np.inf)

    # 2. Restrições de capacidade e ativação: sum_j x_ij - Cap[i] * y_i <= 0
    for i in range(n_hubs):
        row = np.zeros(n_vars)
        row[i] = -Cap[i]
        for j in range(n_zones):
            row[n_hubs + i * n_zones + j] = 1.0
        rows.append(row)
        lbs.append(-np.inf)
        ubs.append(0.0)

    A_full = np.array(rows, dtype=float)
    constraints = LinearConstraint(A_full, lbs, ubs)
    bounds = Bounds(
        lb=np.zeros(n_vars),
        ub=np.concatenate([np.ones(n_hubs), np.full(n_hubs * n_zones, np.inf)]),
    )

    # Resolução MILP exata (y_i inteiras binárias, x_ij contínuas/inteiras)
    integrality_milp = np.concatenate([np.ones(n_hubs), np.zeros(n_hubs * n_zones)])
    res_milp = milp(c=c_vec, integrality=integrality_milp, bounds=bounds, constraints=constraints)
    if not res_milp.success:
        raise RuntimeError(f"MILP falhou: {res_milp.message}")

    # Resolução da Relaxação Linear (y_i contínuas em [0, 1])
    integrality_lp = np.zeros(n_vars)
    res_lp = milp(c=c_vec, integrality=integrality_lp, bounds=bounds, constraints=constraints)
    if not res_lp.success:
        raise RuntimeError(f"Relaxação LP falhou: {res_lp.message}")

    y_milp = np.round(res_milp.x[:n_hubs], 6)
    x_milp = np.round(res_milp.x[n_hubs:].reshape(n_hubs, n_zones), 6)
    z_milp = float(res_milp.fun)

    y_lp = res_lp.x[:n_hubs]
    x_lp = res_lp.x[n_hubs:].reshape(n_hubs, n_zones)
    z_lp = float(res_lp.fun)

    # Teste de arredondamento ingénuo da relaxação linear (y_i >= 0.5 -> 1)
    y_round = (y_lp >= 0.5).astype(float)
    # Fixar y = y_round e resolver subproblema de transporte
    bounds_round = Bounds(
        lb=np.concatenate([y_round, np.zeros(n_hubs * n_zones)]),
        ub=np.concatenate([y_round, np.full(n_hubs * n_zones, np.inf)]),
    )
    res_round = milp(c=c_vec, integrality=integrality_lp, bounds=bounds_round, constraints=constraints)

    # Intervalo e Gap de Integralidade
    gap_abs = z_milp - z_lp
    gap_rel_milp = (gap_abs / z_milp) * 100.0
    gap_rel_lp = (gap_abs / z_lp) * 100.0

    # Verificação de Unimodularidade Total (submatriz 2x2 de A_full)
    # Linha 0 (procura Norte): x_{0,0} = 1; Linha 5 (capacidade Porto): y_0 = -180, x_{0,0} = 1
    submatrix_2x2 = A_full[np.ix_([0, 5], [0, n_hubs])]
    det_sub = float(np.linalg.det(submatrix_2x2))

    # Subproblema com y = y_milp fixado (transporte clássico)
    fixed_cost_milp = float(F @ y_milp)
    transp_cost_milp = float(np.sum(T * x_milp))
    fixed_cost_lp = float(F @ y_lp)
    transp_cost_lp = float(np.sum(T * x_lp))

    return {
        "F": F,
        "Cap": Cap,
        "Dem": Dem,
        "T": T,
        "A_full": A_full,
        "z_milp": z_milp,
        "y_milp": y_milp,
        "x_milp": x_milp,
        "fixed_cost_milp": fixed_cost_milp,
        "transp_cost_milp": transp_cost_milp,
        "z_lp": z_lp,
        "y_lp": y_lp,
        "x_lp": x_lp,
        "fixed_cost_lp": fixed_cost_lp,
        "transp_cost_lp": transp_cost_lp,
        "y_round": y_round,
        "z_round": float(res_round.fun) if res_round.success else np.inf,
        "round_feasible": bool(res_round.success),
        "gap_abs": gap_abs,
        "gap_rel_milp": gap_rel_milp,
        "gap_rel_lp": gap_rel_lp,
        "submatrix_2x2": submatrix_2x2,
        "det_submatrix": det_sub,
    }


def print_summary(res):
    print("=" * 68)
    print("PROBLEMA 2 — PROGRAMAÇÃO LINEAR INTEIRA MISTA (Centros Logísticos)")
    print("=" * 68)
    print(f"Custo ótimo MILP:          € {res['z_milp']:,.2f} / semana "
          f"(Fixo: €{res['fixed_cost_milp']:,.2f} + Transp.: €{res['transp_cost_milp']:,.2f})")
    print(f"Custo Relaxação Linear:    € {res['z_lp']:,.2f} / semana "
          f"(Fixo: €{res['fixed_cost_lp']:,.2f} + Transp.: €{res['transp_cost_lp']:,.2f})")
    print(f"Intervalo de integralidade: [€ {res['z_lp']:,.2f}, € {res['z_milp']:,.2f}]")
    print(f"Gap de integralidade:      € {res['gap_abs']:,.2f} "
          f"({res['gap_rel_milp']:.2f}% sobre Z_IP | {res['gap_rel_lp']:.2f}% sobre Z_LP)")
    if res["round_feasible"]:
        print(f"Arredondamento ingénuo:    y={res['y_round'].astype(int).tolist()} -> € {res['z_round']:,.2f}")
    else:
        print(f"Arredondamento ingénuo:    y={res['y_round'].astype(int).tolist()} -> INVIÁVEL")
    print("\nDecisões de abertura (y_i):")
    for i, hub in enumerate(HUB_NAMES):
        util = np.sum(res["x_milp"][i, :])
        print(f"  {hub:<10}: y_MILP={int(res['y_milp'][i])} (util={util:5.0f}/{res['Cap'][i]:.0f} pal.) | "
              f"y_LP={res['y_lp'][i]:.4f}")
    print(f"\nDeterminante da submatriz 2x2 de teste (TUM): {res['det_submatrix']:.1f} != {{0, ±1}}")


if __name__ == "__main__":
    results = solve_problema2()
    print_summary(results)
