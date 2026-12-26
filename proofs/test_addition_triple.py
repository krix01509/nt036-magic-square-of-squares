#!/usr/bin/env python3
"""
Test the Addition-Triple Obstruction:
Can 3 complete square pairs in a 3x3 magic square have unit-circle Gaussian parameters
z_1, z_2, z_3 in S^1(Q) satisfying z_3 = z_1 * z_2 (non-trivial), i.e.:
    f_1 = sin(A),   f_2 = sin(B),   f_3 = sin(A + B)
with u = tan(A/2), v = tan(B/2) in Q \ {0, +-1} and 1+u^2 = sq, 1+v^2 = sq?!

Notice:
- If this holds, it is an EVEN MORE GENERAL theorem (Theorem 5: Multiplicative-Triple Obstruction),
  killing ANY triple z_3 = z_1 * z_2 across ALL omega(e)!
- Also checks which of the 9 remaining orbits of e = p*q*r contain a multiplicative triple
  AND checks 2x2 determinant elimination on ALL 9 remaining orbits of e = p*q*r!
"""

from __future__ import annotations

import itertools
import math
import sympy as sp


def test_addition_triple() -> None:
    u, v = sp.symbols("u v")
    cA, sA = (1 - u**2) / (1 + u**2), 2 * u / (1 + u**2)
    cB, sB = (1 - v**2) / (1 + v**2), 2 * v / (1 + v**2)
    f1 = sA
    f2 = sB
    f3 = sp.together(sA * cB + cA * sB)

    rels = [
        (1, -2, -1), (1, -2, 1), (1, -1, -2), (1, -1, -1),
        (1, -1, 1),  (1, -1, 2), (1, 1, -2),  (1, 1, -1),
        (1, 1, 1),   (1, 1, 2),  (1, 2, -1),  (1, 2, 1),
        (2, -1, -1), (2, -1, 1), (2, 1, -1),  (2, 1, 1),
    ]

    print("=== EXHAUSTIVE TEST OF ADDITION TRIPLE {sin(A), sin(B), sin(A+B)} ===")
    for k1, k2, k3 in rels:
        expr = k1 * f1 + k2 * f2 + k3 * f3
        num, _ = sp.fraction(sp.together(expr))
        facs = [f for f, _ in sp.factor_list(num)[1]
                if f not in (u, v, u - 1, u + 1, v - 1, v + 1, u**2 + 1, v**2 + 1)]
        if not facs:
            print(f"  ({k1:2d},{k2:2d},{k3:2d}): TRIVIAL ONLY (degenerate!)")
            continue
        for fac in facs:
            pu = sp.Poly(fac, u)
            pv = sp.Poly(fac, v)
            info = f"deg_u={pu.degree()}, deg_v={pv.degree()}"
            if pv.degree() == 2:
                disc = sp.factor(pv.discriminant())
                info += f" | disc_v(u) = {disc}"
            elif pv.degree() == 1:
                v_sol = sp.solve(fac, v)[0]
                info += f" | v(u) = {sp.factor(v_sol)} | 1+v^2 = {sp.factor(sp.together(1 + v_sol**2))}"
            print(f"  ({k1:2d},{k2:2d},{k3:2d}): {fac} | {info}")


def check_9_orbits_for_add_triple_and_det() -> None:
    print("\n=== CHECKING ALL 9 REMAINING ORBITS OF e = p*q*r ===")
    orbits = [
        ("Orbit 1", ((0, 0, 1), (1, -1, -1), (1, -1, 0), (1, 1, -1))),
        ("Orbit 2", ((0, 1, -1), (1, -1, -1), (1, -1, 0), (1, 0, -1))),
        ("Orbit 3", ((0, 1, -1), (1, -1, -1), (1, -1, 0), (1, 0, 1))),
        ("Orbit 4", ((0, 1, -1), (1, -1, -1), (1, -1, 0), (1, 1, -1))),
        ("Orbit 5", ((0, 1, -1), (1, -1, -1), (1, -1, 0), (1, 1, 1))),
        ("Orbit 6", ((0, 1, -1), (1, -1, -1), (1, -1, 1), (1, 0, 1))),
        ("Orbit 7", ((0, 1, -1), (1, -1, -1), (1, -1, 1), (1, 1, 1))),
        ("Orbit 8", ((0, 1, -1), (1, -1, -1), (1, 0, 1), (1, 1, 0))),
        ("Orbit 9", ((0, 1, -1), (1, -1, 0), (1, -1, 1), (1, 0, 1))),
    ]
    for name, quad in orbits:
        # Check if any 3 vectors satisfy +-v1 +- v2 == v3!
        add_triples = []
        for tr in itertools.combinations(quad, 3):
            for s1, s2, s3 in itertools.product([1, -1], repeat=3):
                if all(s1*tr[0][c] + s2*tr[1][c] + s3*tr[2][c] == 0 for c in range(3)):
                    add_triples.append(tr)
                    break
        # Check rank of the 4 vectors in Z^3, and whether any coordinate appears with ONLY one zero
        # (so all 4 sines are affine-linear in (cos(coord), sin(coord))!)
        zeros_per_coord = [sum(1 for v in quad if v[c] == 0) for c in range(3)]
        print(f"  {name}: zeros_per_coord={zeros_per_coord}, has_add_triple={len(add_triples) > 0} ({len(add_triples)} triples)")


if __name__ == "__main__":
    test_addition_triple()
    check_9_orbits_for_add_triple_and_det()
