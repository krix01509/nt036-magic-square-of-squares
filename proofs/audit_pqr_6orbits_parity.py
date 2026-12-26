#!/usr/bin/env python3
"""
Inspect the exact Z-linear relations and local S^1(F_q) obstructions on:
  1. The 6 surviving B_3-orbits of square-free e = p * q * r (Orbits 3, 4, 5, 6, 7, 9).
  2. The 2-adic (mod 16) and 7-adic (mod 7) parity laws on Gaussian representations.

Wait: ALSO check whether ANY of the 6 surviving orbits of e = p*q*r can be eliminated by
an elementary elliptic-curve or 2-equation elimination, OR by checking small rational points!
"""

from __future__ import annotations

import itertools
import math
import sympy as sp


def analyze_6_orbits_relations() -> None:
    orbits = [
        ("Orbit 3", ((0, 1, -1), (1, -1, -1), (1, -1, 0), (1, 0, 1))),
        ("Orbit 4", ((0, 1, -1), (1, -1, -1), (1, -1, 0), (1, 1, -1))),
        ("Orbit 5", ((0, 1, -1), (1, -1, -1), (1, -1, 0), (1, 1, 1))),
        ("Orbit 6", ((0, 1, -1), (1, -1, -1), (1, -1, 1), (1, 0, 1))),
        ("Orbit 7", ((0, 1, -1), (1, -1, -1), (1, -1, 1), (1, 1, 1))),
        ("Orbit 9", ((0, 1, -1), (1, -1, 0), (1, -1, 1), (1, 0, 1))),
    ]
    print("=== EXACT Z-LINEAR RELATIONS & MOD-7 / MOD-16 PARITY AUDIT OF THE 6 SURVIVING e=pqr ORBITS ===")
    for name, quad in orbits:
        M = sp.Matrix([[v[c] for v in quad] for c in range(3)])
        ns = M.nullspace()
        assert len(ns) == 1
        rats = [sp.Rational(x) for x in ns[0]]
        L = math.lcm(*[r.q for r in rats])
        rel = [int(r * L) for r in rats]
        g = math.gcd(*[abs(x) for x in rel])
        rel = [x // g for x in rel]

        # Check all 8 parity assignments (b_p, b_q, b_r) in {0, 1}^3 for mod 7 and mod 16!
        # Wait: for a prime p_j, its bit b_j = 1 iff 7 !| D(pi_j^2) (or 16 !| D(pi_j^2)).
        # For vector v in {-1, 0, +1}^3, bit(v) = sum_{c: v[c]!=0} b_c (mod 2).
        # Allowed 4-bit multisets of {x, y, x+y, x-y}:
        #   mod 7:  ONLY #ones in {0, 3}  (and NEVER 1, 2, 4!)
        #   mod 16: ONLY #ones in {0, 2, 3} (and NEVER 1, 4!)
        mod7_allowed = []
        mod16_allowed = []
        for bp, bq, br in itertools.product([0, 1], repeat=3):
            bvec = (bp, bq, br)
            bits = [sum(bvec[c] for c in range(3) if v[c] != 0) % 2 for v in quad]
            ones = sum(bits)
            if ones in (0, 3):
                mod7_allowed.append(bvec)
            if ones in (0, 2, 3):
                mod16_allowed.append(bvec)
        print(f"  {name}: rel={rel} | mod7_admissible_parities={len(mod7_allowed)}/8 | mod16_admissible={len(mod16_allowed)}/8")
        print(f"    mod7 allowed (b_p,b_q,b_r): {mod7_allowed}")


if __name__ == "__main__":
    analyze_6_orbits_relations()
