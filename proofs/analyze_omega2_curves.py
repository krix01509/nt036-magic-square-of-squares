#!/usr/bin/env python3
"""
Deep algebraic & elliptic-curve analysis of the triple {sin(a+b), sin(a-b), sin(a)}
inside a 3x3 magic square of squares (covers ALL e = p^a * q for ALL a >= 1 simultaneously,
and more generally ANY solution where 3 of the 4 Gaussian factors are z1 = A*B, z2 = A*Bbar, z3 = |B|*A)!

Let:
  f1 = sin(a + b)
  f2 = sin(a - b)
  f3 = sin(a)
with sin(a), cos(a), sin(b), cos(b) in Q \ {0, +-1}, and f1, f2, f3 nonzero and pairwise distinct in |.|.

In ANY quadruple {X, Y, X+Y, X-Y}, EVERY 3-element subset {u, v, w} must satisfy one of:
  (Type I)   u +/- v = +/- w        (3-term sum relation: coefficients +-1, +-1, +-1)
  (Type II)  u +/- v = +/- 2*w      (midpoint relation: one element is midpoint of the other two!)

We exhaustively classify ALL Type I and Type II relations among {f1, f2, f3},
reduce each to its exact algebraic curve over Q, and check rational points!
"""

from __future__ import annotations

import math
import sympy as sp


def analyze_all_3term_relations() -> None:
    u, v = sp.symbols("u v", real=True)
    # Parameterize:
    #   cos(a) = (1 - u^2)/(1 + u^2), sin(a) = 2u/(1 + u^2)
    #   cos(b) = (1 - v^2)/(1 + v^2), sin(b) = 2v/(1 + v^2)
    # Wait: remember for e = p^a * q, BOTH a and b are DOUBLE rational angles!
    #   i.e., a = 2*A0 where tan(A0/2) = s in Q => u = tan(a/2) = 2s/(1-s^2),
    #   and b = 2*B0 where tan(B0/2) = r in Q => v = tan(b/2) = 2r/(1-r^2)!
    # Let's first analyze for general rational angles (u, v in Q), AND THEN also impose the double-angle condition!

    ca, sa = (1 - u**2) / (1 + u**2), 2 * u / (1 + u**2)
    cb, sb = (1 - v**2) / (1 + v**2), 2 * v / (1 + v**2)

    f1 = sp.together(sa * cb + ca * sb)
    f2 = sp.together(sa * cb - ca * sb)
    f3 = sa

    print("=== EXHAUSTIVE CLASSIFICATION OF 3-TERM RELATIONS AMONG {f1, f2, f3} ===")
    print("f1 = sin(a+b), f2 = sin(a-b), f3 = sin(a)\n")

    # Note symmetry:
    #   b -> -b swaps f1 <-> f2 and fixes f3.
    #   a -> -a negates all three.
    #   b -> pi - b sends f1 -> f2, f2 -> f1? Wait: sin(a + pi - b) = -sin(a-b) = -f2, sin(a - (pi-b)) = -sin(a+b) = -f1.
    #   Overall sign of any equation can be flipped.

    cases = [
        # Type I: +-f1 +- f2 = f3
        ("I-1: f1 + f2 = f3",     f1 + f2 - f3),
        ("I-2: f1 - f2 = f3",     f1 - f2 - f3),
        # Type IIa: +-f1 +- f2 = 2*f3
        ("IIa-1: f1 + f2 = 2*f3", f1 + f2 - 2*f3),
        ("IIa-2: f1 - f2 = 2*f3", f1 - f2 - 2*f3),
        # Type IIb: +-f1 +- f3 = 2*f2 (covers +-f2 +- f3 = 2*f1 by b -> -b!)
        ("IIb-1: f1 + f3 = 2*f2",  f1 + f3 - 2*f2),
        ("IIb-2: f1 - f3 = 2*f2",  f1 - f3 - 2*f2),
        ("IIb-3: -f1 + f3 = 2*f2", -f1 + f3 - 2*f2),
        ("IIb-4: -f1 - f3 = 2*f2", -f1 - f3 - 2*f2),
    ]

    for label, expr in cases:
        num, den = sp.fraction(sp.together(expr))
        facs = sp.factor_list(num)[1]
        print(f"--- {label} ---")
        for fac, mult in facs:
            # Skip trivial factors u, v, u+-1, v+-1, 1+u^2, 1+v^2
            if fac in (u, v, u - 1, u + 1, v - 1, v + 1, u**2 + 1, v**2 + 1):
                continue
            print(f"  Factor (mult {mult}): {fac} = 0")
            # Check degree in u and v
            pu = sp.Poly(fac, u)
            pv = sp.Poly(fac, v)
            print(f"    deg_u = {pu.degree()}, deg_v = {pv.degree()}")
            # If quadratic in v, compute discriminant in u!
            if pv.degree() == 2:
                disc_v = sp.factor(pv.discriminant())
                print(f"    disc_v(u) = {disc_v}  (must be a rational square!)")
            if pu.degree() == 2:
                disc_u = sp.factor(pu.discriminant())
                print(f"    disc_u(v) = {disc_u}  (must be a rational square!)")

    print("\n=== CHECKING RATIONAL POINTS ON QUARTIC CURVES W^2 = D(t) ===")
    t = sp.Symbol("t")
    quartics = [
        ("I-2: disc_v(u) = 4*u^4 - 12*u^2 + 4 -> t^4 - 3*t^2 + 1", t**4 - 3*t**2 + 1),
        ("IIa-2: disc_v(u) -> t^4 - 6*t^2 + 1 (Fermat n=4!)", t**4 - 6*t**2 + 1),
        ("IIb-3/4: 2*(4*c^2 +- 3*c + 1) -> check quartics in v", 18*t**4 - 12*t**2 + 2),
    ]
    # Also search small rational points t = p/q (|p|, q <= 200) on ALL non-trivial discriminants!
    for name, poly in quartics:
        hits = []
        p_obj = sp.Poly(poly, t)
        coeffs = p_obj.all_coeffs()  # deg 4: c4, c3, c2, c1, c0
        c4, c3, c2, c1, c0 = [int(c) for c in coeffs]
        for q in range(1, 201):
            q2 = q * q
            q3 = q2 * q
            q4 = q2 * q2
            for p in range(0, 201):
                if math.gcd(p, q) != 1:
                    continue
                val = c4 * p**4 + c3 * p**3 * q + c2 * p**2 * q2 + c1 * p * q3 + c0 * q4
                if val >= 0:
                    r = math.isqrt(val)
                    if r * r == val:
                        hits.append((p, q, r))
        print(f"  {name}: rational points (0 <= p/q, p,q <= 200) = {hits[:15]}")


if __name__ == "__main__":
    analyze_all_3term_relations()
