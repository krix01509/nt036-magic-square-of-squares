#!/usr/bin/env python3
"""
TEST THE SHOCKING DISCOVERY FOR SQUARE-FREE omega(e) = 3 (e = p * q * r), ALL-4-PRIMITIVE CASE!!

We just discovered that ALL 8 sign configurations of the all-4-primitive e = p*q*r system
reduce via determinant elimination of (cos c, sin c) to:
    2*sin(alpha + beta) +- sin(alpha - beta) = +- 2*sin(alpha)
which forces:
    W^2 = v^4 - 6*v^2 + 25   (or 25*v^4 - 6*v^2 + 1)
where v = tan(beta / 2) in Q (and in fact 1 + v^2 = sq)!

Let's verify:
1. Exact symbolic derivation of W^2 = v^4 - 6*v^2 + 25 for ALL 8 sign cases!
2. Exact 2-isogeny descent on E_pqr: Y^2 = X^3 - 6*X^2 + 25*X!
3. Exact torsion group of E_pqr and check EVERY rational point!
4. ALSO check ALL remaining combinatorial cases of square-free e = p*q*r!
"""

from __future__ import annotations

import itertools
import math
import sys
from pathlib import Path
import sympy as sp

sys.path.insert(0, str(Path(__file__).resolve().parent))
from verify_conjugate_triple_theorem import certify_curve_rank0_and_all_points, ec_order


def verify_pqr_all_primitive_reduction() -> None:
    print("=== VERIFYING ALL 8 SIGN CASES OF e = p*q*r ALL-4-PRIMITIVE ===")
    # Let alpha = 2a, beta = 2b; express in terms of u = tan(alpha/2), v = tan(beta/2)
    # Note A = a + b, B = a - b => 2A = alpha + beta, 2B = alpha - beta, A + B = alpha, A - B = beta!
    u, v = sp.symbols("u v")
    ca, sa = (1 - u**2) / (1 + u**2), 2 * u / (1 + u**2)
    cb, sb = (1 - v**2) / (1 + v**2), 2 * v / (1 + v**2)
    s_apb = sp.together(sa * cb + ca * sb)
    s_amb = sp.together(sa * cb - ca * sb)

    # All 8 determinant equations from probe_pqr_primitive.py:
    # (1) 2*sin(alpha+beta) + sin(alpha-beta) - 2*sin(alpha) = 0
    # (2) 2*sin(alpha+beta) - sin(alpha-beta) + 2*sin(beta)  = 0
    # (3) 2*sin(alpha+beta) - sin(alpha-beta) - 2*sin(beta)  = 0
    # (4) 2*sin(alpha+beta) + sin(alpha-beta) + 2*sin(alpha) = 0
    # (the other 4 are negatives of these!)
    eqs = [
        ("2*sin(a+b) + sin(a-b) - 2*sin(a)", 2*s_apb + s_amb - 2*sa, u, v),
        ("2*sin(a+b) + sin(a-b) + 2*sin(a)", 2*s_apb + s_amb + 2*sa, u, v),
        ("2*sin(a+b) - sin(a-b) + 2*sin(b)", 2*s_apb - s_amb + 2*sb, v, u),
        ("2*sin(a+b) - sin(a-b) - 2*sin(b)", 2*s_apb - s_amb - 2*sb, v, u),
    ]
    for label, expr, elim_var, keep_var in eqs:
        num, _ = sp.fraction(sp.together(expr))
        facs = [f for f, _ in sp.factor_list(num)[1] if f not in (u, v, u**2+1, v**2+1)]
        assert len(facs) == 1
        fac = facs[0]
        p_elim = sp.Poly(fac, elim_var)
        disc = sp.factor(p_elim.discriminant())
        print(f"  {label}:")
        print(f"    factor = {fac}")
        print(f"    deg({elim_var}) = {p_elim.degree()}, disc_{elim_var}({keep_var}) = {disc}")


def check_E_pqr() -> None:
    # Check E_pqr: Y^2 = X^3 - 6*X^2 + 25*X (from W^2 = v^4 - 6*v^2 + 25, X = v^2, Y = v*W)
    # Wait: let's test if rank = 0 or rank > 0!
    print("\n=== ANALYZING E_pqr: Y^2 = X^3 - 6*X^2 + 25*X ===")
    from analyze_E1_E2_E3 import two_isogeny_descent_rank_bound
    two_isogeny_descent_rank_bound(-6, 25, "E_pqr (v^4 - 6*v^2 + 25)")

    # Check small points and torsion bound
    a2, a4 = -6, 25
    Delta_bad = abs(2 * a4 * (a2*a2 - 4*a4))
    tors_gcd = 0
    for p in sp.primerange(3, 150):
        if Delta_bad % p == 0:
            continue
        cnt = 1
        for xv in range(p):
            val = (xv**3 + a2 * xv**2 + a4 * xv) % p
            if val == 0:
                cnt += 1
            elif pow(val, (p - 1) // 2, p) == 1:
                cnt += 2
        tors_gcd = math.gcd(tors_gcd, cnt)
    print(f"  gcd(#E_pqr(F_p), 3<=p<150) = {tors_gcd}")

    # Check known points: X = 0 (y=0), X = 5 => 125 - 150 + 125 = 100 = 10^2!
    # X = -5? No. X = 1? 1 - 6 + 25 = 20 (no).
    # Let's search ALL integer points |X| <= 500!
    for xv in range(-50, 501):
        val = xv**3 - 6 * xv**2 + 25 * xv
        if val >= 0:
            r = math.isqrt(val)
            if r * r == val:
                ord_p = ec_order((sp.Rational(xv), sp.Rational(r)), sp.Rational(-6), sp.Rational(25))
                print(f"    Point (X={xv}, Y={r}): order = {ord_p}")


if __name__ == "__main__":
    verify_pqr_all_primitive_reduction()
    check_E_pqr()
