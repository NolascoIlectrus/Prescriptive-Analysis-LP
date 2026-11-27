"""
Problema 1: Programação Linear — Mix Ótimo de Produção e Torrefação (LusoTorra, S.A.)
Inclui:
- Resolução do Primal e do Dual via scipy.optimize.linprog (HiGHS)
- Verificação de Dualidade Forte e Folga Complementar
- Análise de Sensibilidade exata (intervalos de c_j e b_i) via matriz básica B^{-1}
"""

import numpy as np
from scipy.optimize import linprog


PRODUCT_NAMES = [
    "Blend Clássico (x1)",
    "Arábica Reserva (x2)",
    "Descafeinado Suave (x3)",
    "Edição Barista (x4)",
]

RESOURCE_NAMES = [
    "Torrefação (h/sem)",
    "Embalamento (h/sem)",
    "Grão Arábica Cert. (kg/sem)",
    "Controlo Qualidade (h/sem)",
]


def solve_problema1():
    # Margens unitárias (€/kg)
    c = np.array([6.5, 11.0, 9.0, 12.0], dtype=float)

    # Matriz tecnológica A (4 recursos x 4 produtos)
    A = np.array([
        [0.04, 0.06, 0.05, 0.09],
        [0.03, 0.04, 0.05, 0.07],
        [0.50, 1.00, 0.70, 0.95],
        [0.01, 0.02, 0.04, 0.06],
    ], dtype=float)

    # Disponibilidade semanal dos recursos b
    b = np.array([120.0, 95.0, 1600.0, 60.0], dtype=float)

    # 1. Resolver Primal: max c^T x  <=>  min -c^T x
    res_primal = linprog(-c, A_ub=A, b_ub=b, bounds=(0, None), method="highs")
    if not res_primal.success:
        raise RuntimeError(f"Primal falhou: {res_primal.message}")

    x_opt = res_primal.x
    z_opt = -res_primal.fun
    slacks = res_primal.slack
    shadow_prices = -res_primal.ineqlin.marginals
    reduced_costs = -res_primal.lower.marginals

    # 2. Resolver Dual explicitamente: min b^T y s.a. A^T y >= c, y >= 0
    res_dual = linprog(b, A_ub=-A.T, b_ub=-c, bounds=(0, None), method="highs")
    if not res_dual.success:
        raise RuntimeError(f"Dual falhou: {res_dual.message}")

    y_opt = res_dual.x
    w_opt = res_dual.fun
    dual_slacks = A.T @ y_opt - c

    # 3. Construção da base ótima para Análise de Sensibilidade exata
    # Variáveis na forma aumentada: [x1, x2, x3, x4, s1, s2, s3, s4]
    A_aug = np.hstack([A, np.eye(4)])
    c_aug = np.concatenate([c, np.zeros(4)])

    basic_vars = [j for j in range(4) if x_opt[j] > 1e-9] + [
        4 + i for i in range(4) if slacks[i] > 1e-9
    ]
    nonbasic_vars = [k for k in range(8) if k not in basic_vars]

    B = A_aug[:, basic_vars]
    B_inv = np.linalg.inv(B)
    x_B = B_inv @ b
    c_B = c_aug[basic_vars]
    pi_vec = c_B @ B_inv  # preços sombra

    # Intervalos de sensibilidade para b_i
    rhs_sensitivity = []
    for i in range(4):
        col = B_inv[:, i]
        d_min_candidates = [-x_B[r] / col[r] for r in range(len(x_B)) if col[r] > 1e-12]
        d_max_candidates = [-x_B[r] / col[r] for r in range(len(x_B)) if col[r] < -1e-12]
        d_min = max(d_min_candidates) if d_min_candidates else -np.inf
        d_max = min(d_max_candidates) if d_max_candidates else np.inf
        rhs_sensitivity.append({
            "recurso": RESOURCE_NAMES[i],
            "atual": float(b[i]),
            "utilizado": float(b[i] - slacks[i]),
            "folga": float(slacks[i]),
            "preco_sombra": float(pi_vec[i]),
            "dec_perm": float(-d_min) if np.isfinite(d_min) else np.inf,
            "inc_perm": float(d_max) if np.isfinite(d_max) else np.inf,
            "min_val": float(b[i] + d_min) if np.isfinite(d_min) else -np.inf,
            "max_val": float(b[i] + d_max) if np.isfinite(d_max) else np.inf,
        })

    # Intervalos de sensibilidade para c_j
    obj_sensitivity = []
    for j in range(4):
        if j in nonbasic_vars:
            rc = float(c[j] - pi_vec @ A[:, j])
            obj_sensitivity.append({
                "variavel": PRODUCT_NAMES[j],
                "x_opt": float(x_opt[j]),
                "c_atual": float(c[j]),
                "custo_reduzido": rc,
                "dec_perm": np.inf,
                "inc_perm": float(-rc),
                "min_val": -np.inf,
                "max_val": float(c[j] - rc),
            })
        else:
            p = basic_vars.index(j)
            row_p = B_inv[p, :]
            d_min_candidates = []
            d_max_candidates = []
            for k in nonbasic_vars:
                a_k = A_aug[:, k]
                rc_k = float(c_aug[k] - pi_vec @ a_k)
                coef = float(row_p @ a_k)
                if coef > 1e-12:
                    d_min_candidates.append(rc_k / coef)
                elif coef < -1e-12:
                    d_max_candidates.append(rc_k / coef)
            d_min = max(d_min_candidates) if d_min_candidates else -np.inf
            d_max = min(d_max_candidates) if d_max_candidates else np.inf
            obj_sensitivity.append({
                "variavel": PRODUCT_NAMES[j],
                "x_opt": float(x_opt[j]),
                "c_atual": float(c[j]),
                "custo_reduzido": 0.0,
                "dec_perm": float(-d_min) if np.isfinite(d_min) else np.inf,
                "inc_perm": float(d_max) if np.isfinite(d_max) else np.inf,
                "min_val": float(c[j] + d_min) if np.isfinite(d_min) else -np.inf,
                "max_val": float(c[j] + d_max) if np.isfinite(d_max) else np.inf,
            })

    return {
        "c": c,
        "A": A,
        "b": b,
        "x_opt": x_opt,
        "z_opt": float(z_opt),
        "slacks": slacks,
        "shadow_prices": shadow_prices,
        "reduced_costs": reduced_costs,
        "y_dual": y_opt,
        "w_dual": float(w_opt),
        "dual_slacks": dual_slacks,
        "rhs_sensitivity": rhs_sensitivity,
        "obj_sensitivity": obj_sensitivity,
    }


def print_summary(res):
    print("=" * 68)
    print("PROBLEMA 1 — PROGRAMAÇÃO LINEAR (LusoTorra: Mix de Produção)")
    print("=" * 68)
    print(f"Lucro ótimo Primal (Z*): € {res['z_opt']:,.2f} / semana")
    print(f"Custo ótimo Dual   (W*): € {res['w_dual']:,.2f} / semana")
    print("\nPlano de Produção Ótimo:")
    for row in res["obj_sensitivity"]:
        print(
            f"  {row['variavel']:<25} x* = {row['x_opt']:7.2f} kg | "
            f"c = €{row['c_atual']:5.2f} | RC = €{row['custo_reduzido']:7.4f} | "
            f"Int. c: [{row['min_val']:.4f}, {row['max_val']:.4f}]"
        )
    print("\nRecursos, Folgas, Preços Sombra e Intervalos de Sensibilidade:")
    for row in res["rhs_sensitivity"]:
        print(
            f"  {row['recurso']:<28} {row['utilizado']:7.2f}/{row['atual']:7.2f} | "
            f"Folga={row['folga']:6.2f} | λ*={row['preco_sombra']:7.4f} | "
            f"Int. b: [{row['min_val']:.2f}, {row['max_val']:.2f}]"
        )


if __name__ == "__main__":
    results = solve_problema1()
    print_summary(results)
