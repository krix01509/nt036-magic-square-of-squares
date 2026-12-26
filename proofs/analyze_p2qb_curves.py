#!/usr/bin/env python3
"""
Analyze ALL 8 distinct elliptic curves from probe_p2q2.py!
Recall: for ANY e = p^2 * M where c = 1 (so 3 of the 4 differences are
  f1 = sin(2A + B), f2 = sin(2A - B), f3 = sin(A + B)
with A = 2*arg(pi^2) a rational double angle and B ANY rational angle — covering ALL
e = p^2 * q^b for ALL b >= 1 simultaneously!),
the 16 signed 3-term relations give tan(B) = R(u) (u = tan(A/2)),
forcing 1 + tan(B)^2 = square, which reduces to 8 distinct curves W^2 = Q(u^2) (up to u -> 1/u)!

Let's classify ALL 8 curves (3 cubics + 5 quartics in z = u^2):
- Convert each to Weierstrass form y^2 = x^3 + a2*x^2 + a4*x + a6
- Check rational 2-torsion / exact 2-isogeny descent (when available) + torsion bound + small rational points + BSD rank estimate!
If ANY of them has rank 0, it eliminates those relations for ALL e = p^2 * q^b (forall b >= 1)!
"""

from __future__ import annotations

import math
import sys
from pathlib import Path
import sympy as sp

sys.path.insert(0, str(Path(__file__).resolve().parent))
from analyze_E4_E5 import quartic_with_root_to_weierstrass, check_analytic_rank_hint
from analyze_E1_E2_E3 import two_isogeny_descent_rank_bound


def analyze_cubic_z(name: str, coeffs: tuple[int, int, int, int]) -> None:
    # W^2 = c3*z^3 + c2*z^2 + c1*z + c0, where z = u^2 >= 0!
    c3, c2, c1, c0 = coeffs
    z = sp.Symbol("z")
    poly = c3 * z**3 + c2 * z**2 + c1 * z + c0
    print(f"\n=== CUBIC IN z=u^2: {name}: W^2 = {poly} ===")
    print("  Factorization:", sp.factor(poly))
    # Multiply by c3^2, X = c3*z, Y = c3*W: Y^2 = X^3 + c2*X^2 + c1*c3*X + c0*c3^2
    a2, a4, a6 = c2, c1 * c3, c0 * c3 * c3
    print(f"  Weierstrass (X={c3}*z): Y^2 = X^3 + ({a2})*X^2 + ({a4})*X + ({a6})")
    b2, b4, b6 = 4*a2, 2*a4, 4*a6
    c4 = b2**2 - 24*b4
    c6 = -b2**3 + 36*b2*b4 - 216*b6
    Delta = (c4**3 - c6**2) // 1728
    print(f"  Delta = {Delta} = {sp.factorint(abs(Delta))}")
    check_analytic_rank_hint(a2, a4, a6, Delta, name)
    # Search small rational z = u^2 (u = p/q, 1 <= p,q <= 60)
    hits = []
    for q in range(1, 61):
        for p in range(1, 61):
            if math.gcd(p, q) != 1:
                continue
            z_num, z_den = p*p, q*q
            # Evaluate homogeneous c3*z_num^3 + c2*z_num^2*z_den + c1*z_num*z_den^2 + c0*z_den^3
            # Wait: z = p^2/q^2 => W^2 = (c3*p^6 + c2*p^4*q^2 + c1*p^2*q^4 + c0*q^6) / q^6
            val = c3*p**6 + c2*p**4*q**2 + c1*p**2*q**4 + c0*q**6
            if val >= 0:
                r = math.isqrt(val)
                if r * r == val:
                    # Also check 1 + u^2 = square! (i.e. p^2 + q^2 = sq)
                    s_pq = p*p + q*q
                    is_da = (math.isqrt(s_pq)**2 == s_pq)
                    hits.append((p, q, is_da))
    print(f"  Small rational u=p/q (<=60) with W^2=poly(u^2): {hits[:15]}")


def analyze_quartic_z(name: str, coeffs: tuple[int, int, int, int, int]) -> None:
    # W^2 = c4*z^4 + c3*z^3 + c2*z^2 + c1*z + c0, where z = u^2 >= 0, c0 = r0^2!
    c4, c3, c2, c1, c0 = coeffs
    z = sp.Symbol("z")
    poly = c4*z**4 + c3*z**3 + c2*z**2 + c1*z + c0
    print(f"\n=== QUARTIC IN z=u^2: {name}: W^2 = {poly} ===")
    print("  Factorization:", sp.factor(poly))
    # Search small rational u=p/q (<=60)
    hits = []
    for q in range(1, 61):
        for p in range(1, 61):
            if math.gcd(p, q) != 1:
                continue
            val = c4*p**8 + c3*p**6*q**2 + c2*p**4*q**4 + c1*p**2*q**6 + c0*q**8
            if val >= 0:
                r = math.isqrt(val)
                if r * r == val:
                    s_pq = p*p + q*q
                    is_da = (math.isqrt(s_pq)**2 == s_pq)
                    hits.append((p, q, is_da))
    print(f"  Small rational u=p/q (<=60) with W^2=poly(u^2): {hits[:15]}")


if __name__ == "__main__":
    # The 3 distinct cubics in z = u^2 (up to u -> 1/u):
    analyze_cubic_z("C1: rel(1,-1,-2)", (1, -5, 11, 1))
    analyze_cubic_z("C2: rel(1,2,-1)",  (49, -61, 19, 1))
    analyze_cubic_z("C3: rel(2,1,1)",   (25, -61, 43, 1))

    # The 5 distinct quartics in z = u^2 (up to u -> 1/u):
    analyze_quartic_z("Q1: rel(1,-2,-1)", (4, -35, 79, -9, 1))
    analyze_quartic_z("Q2: rel(1,-1,-1)", (9, -68, 158, -20, 1))
    analyze_quartic_z("Q3: rel(1,1,-2)",  (1, 36, -26, 4, 1))
    analyze_quartic_z("Q4: rel(1,1,-1)",  (1, 100, -122, 36, 1))
    analyze_quartic_z("Q5: rel(2,-1,-1)", (4, -27, 79, -17, 1))
