"""
Problema 3: Programação Não Linear — Otimização de Preço no Canal E-Commerce (LusoTorra, S.A.)
Inclui:
- Validação via scipy.optimize.minimize_scalar (Brent limitado)
- Implementação própria de 4 métodos numéricos:
  1. Método de Newton (Newton-Raphson para otimização)
  2. Método do Gradiente Ascendente (com análise de passo η)
  3. Método da Bisseção (aplicado à condição de 1.ª ordem Π'(p) = 0)
  4. Método da Secção de Ouro (busca unimodal sem derivadas)
"""

import numpy as np
from scipy.optimize import minimize_scalar

# Parâmetros do modelo económico
A_DEM = 1500.0
ALPHA = 0.075
CV = 9.50
K_CONG = 0.004
F_FIX = 450.0
P_MIN = 14.0
P_MAX = 36.0


def demand(p):
    return A_DEM * np.exp(-ALPHA * p)


def profit(p):
    q = demand(p)
    return (p - CV) * q - K_CONG * (q ** 2) - F_FIX


def d_profit(p):
    q = demand(p)
    dq = -ALPHA * q
    return q + (p - CV - 2.0 * K_CONG * q) * dq


def dd_profit(p):
    q = demand(p)
    dq = -ALPHA * q
    bracket = 1.0 - ALPHA * (p - CV) + 2.0 * K_CONG * ALPHA * q
    return dq * bracket + q * (-ALPHA + 2.0 * K_CONG * ALPHA * dq)


def golden_section_max(f, a, b, tol=1e-6, max_iter=200):
    phi = (np.sqrt(5.0) - 1.0) / 2.0
    x1 = b - phi * (b - a)
    x2 = a + phi * (b - a)
    f1, f2 = f(x1), f(x2)
    f_evals = 2
    history = []

    for it in range(1, max_iter + 1):
        if f1 < f2:
            a = x1
            x1, f1 = x2, f2
            x2 = a + phi * (b - a)
            f2 = f(x2)
        else:
            b = x2
            x2, f2 = x1, f1
            x1 = b - phi * (b - a)
            f1 = f(x1)
        f_evals += 1
        p_est = 0.5 * (a + b)
        history.append({"iter": it, "p": p_est, "pi": f(p_est), "intervalo": b - a})
        if (b - a) <= tol:
            break

    return {
        "metodo": "Secção de Ouro",
        "p_opt": history[-1]["p"],
        "pi_opt": history[-1]["pi"],
        "iteracoes": len(history),
        "aval_funcao": f_evals,
        "aval_derivada": 0,
        "history": history,
    }


def bisection_root(df, f, a, b, tol=1e-6, max_iter=200):
    dfa = df(a)
    dfb = df(b)
    if dfa * dfb > 0:
        raise ValueError("Derivada não muda de sinal nos extremos do intervalo.")
    df_evals = 2
    history = []

    for it in range(1, max_iter + 1):
        m = 0.5 * (a + b)
        dfm = df(m)
        df_evals += 1
        history.append({"iter": it, "p": m, "pi": f(m), "dpi": dfm, "intervalo": b - a})
        if abs(dfm) < 1e-12 or (b - a) <= tol:
            break
        if dfa * dfm <= 0:
            b = m
        else:
            a = m
            dfa = dfm

    return {
        "metodo": "Bisseção (em Π'=0)",
        "p_opt": history[-1]["p"],
        "pi_opt": history[-1]["pi"],
        "iteracoes": len(history),
        "aval_funcao": 0,
        "aval_derivada": df_evals,
        "history": history,
    }


def gradient_ascent(df, f, p0, eta=0.05, tol=1e-6, max_iter=500):
    p = float(p0)
    history = []
    df_evals = 0

    for it in range(1, max_iter + 1):
        g = df(p)
        df_evals += 1
        p_next = np.clip(p + eta * g, P_MIN, P_MAX)
        history.append({"iter": it, "p": float(p_next), "pi": float(f(p_next)), "dpi": float(g)})
        if abs(p_next - p) <= tol:
            p = float(p_next)
            break
        p = float(p_next)

    return {
        "metodo": f"Gradiente Ascendente (η={eta})",
        "p_opt": p,
        "pi_opt": float(f(p)),
        "iteracoes": len(history),
        "aval_funcao": 0,
        "aval_derivada": df_evals,
        "history": history,
    }


def newton_opt(df, ddf, f, p0, tol=1e-6, max_iter=100, clip_bounds=True):
    p = float(p0)
    history = []
    evals = 0

    for it in range(1, max_iter + 1):
        g = df(p)
        h = ddf(p)
        evals += 1
        if abs(h) < 1e-12:
            break
        p_next = p - g / h
        if clip_bounds:
            p_next = float(np.clip(p_next, P_MIN, P_MAX))
        history.append({"iter": it, "p": float(p_next), "pi": float(f(p_next)), "dpi": float(g), "ddpi": float(h)})
        if abs(p_next - p) <= tol:
            p = float(p_next)
            break
        p = float(p_next)

    return {
        "metodo": f"Newton-Raphson (p0={p0})",
        "p_opt": p,
        "pi_opt": float(f(p)),
        "iteracoes": len(history),
        "aval_funcao": 0,
        "aval_derivada": evals * 2,  # Π' e Π''
        "history": history,
    }


def solve_problema3():
    # Referência de alta precisão via SciPy
    res_scipy = minimize_scalar(
        lambda p: -profit(p),
        bounds=(P_MIN, P_MAX),
        method="bounded",
        options={"xatol": 1e-12},
    )
    p_ref = float(res_scipy.x)
    pi_ref = float(-res_scipy.fun)
    q_ref = float(demand(p_ref))

    # Concavidade no domínio [14, 36]
    grid_p = np.linspace(P_MIN, P_MAX, 200)
    max_ddpi = float(np.max(dd_profit(grid_p)))
    min_ddpi = float(np.min(dd_profit(grid_p)))

    # Ponto de inflexão (onde Π''(p) = 0, fora de [14, 36])
    res_gs = golden_section_max(profit, P_MIN, P_MAX, tol=1e-6)
    res_bis = bisection_root(d_profit, profit, P_MIN, P_MAX, tol=1e-6)
    res_grad_002 = gradient_ascent(d_profit, profit, p0=16.0, eta=0.02, tol=1e-6)
    res_grad_005 = gradient_ascent(d_profit, profit, p0=16.0, eta=0.05, tol=1e-6)
    res_grad_012 = gradient_ascent(d_profit, profit, p0=16.0, eta=0.12, tol=1e-6)
    res_newton = newton_opt(d_profit, dd_profit, profit, p0=16.0, tol=1e-6)
    res_newton_bad = newton_opt(d_profit, dd_profit, profit, p0=42.0, tol=1e-6, max_iter=10, clip_bounds=False)

    # Elasticidade preço-procura no ótimo: E = (dQ/dp)*(p/Q) = -alpha * p*
    elasticidade_opt = -ALPHA * p_ref

    methods = [res_newton, res_grad_005, res_grad_002, res_bis, res_gs]
    for m in methods:
        m["erro_p"] = abs(m["p_opt"] - p_ref)
        m["erro_pi"] = abs(m["pi_opt"] - pi_ref)

    return {
        "p_ref": p_ref,
        "pi_ref": pi_ref,
        "q_ref": q_ref,
        "receita_ref": p_ref * q_ref,
        "custo_var_ref": CV * q_ref,
        "custo_cong_ref": K_CONG * (q_ref ** 2),
        "elasticidade_opt": float(elasticidade_opt),
        "max_ddpi_domain": max_ddpi,
        "min_ddpi_domain": min_ddpi,
        "scipy_nfev": int(res_scipy.nfev),
        "methods": methods,
        "grad_012": res_grad_012,
        "newton_bad": res_newton_bad,
    }


def print_summary(res):
    print("=" * 68)
    print("PROBLEMA 3 — PROGRAMAÇÃO NÃO LINEAR (Pricing E-Commerce)")
    print("=" * 68)
    print(f"Ótimo global (SciPy): p* = € {res['p_ref']:.6f}/kg | "
          f"Q(p*) = {res['q_ref']:.2f} kg/sem | Π(p*) = € {res['pi_ref']:,.2f}/sem")
    print(f"Concavidade em [14, 36]: Π''(p) ∈ [{res['min_ddpi_domain']:.2f}, {res['max_ddpi_domain']:.2f}] < 0")
    print(f"Elasticidade-preço no ótimo: {res['elasticidade_opt']:.4f}")
    print("\nComparação dos Métodos Numéricos (tol = 1e-6):")
    for m in res["methods"]:
        print(
            f"  {m['metodo']:<28} | it={m['iteracoes']:2d} | p*={m['p_opt']:10.6f} | "
            f"Π*={m['pi_opt']:9.4f} | |p-p*|={m['erro_p']:.2e}"
        )
    print(f"\nTeste Gradiente com passo excessivo (η=0.12): {res['grad_012']['iteracoes']} it, "
          f"p={res['grad_012']['p_opt']:.4f} (oscilação/divergência)")
    print(f"Teste Newton fora da região côncava (p0=42.0): p_final={res['newton_bad']['p_opt']:.2f} (divergente)")


if __name__ == "__main__":
    results = solve_problema3()
    print_summary(results)
