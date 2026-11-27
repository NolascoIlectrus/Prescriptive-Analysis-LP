"""
Script principal — Execução completa dos 3 modelos de Análise Prescritiva (LusoTorra, S.A.)
"""

from problema1_lp import solve_problema1, print_summary as print_p1
from problema2_milp import solve_problema2, print_summary as print_p2
from problema3_pnl import solve_problema3, print_summary as print_p3


def main():
    r1 = solve_problema1()
    print_p1(r1)
    print()

    r2 = solve_problema2()
    print_p2(r2)
    print()

    r3 = solve_problema3()
    print_p3(r3)


if __name__ == "__main__":
    main()
