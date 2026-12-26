#!/usr/bin/env python3
"""
Theorem 12 Candidate — Rank-1 Subgroup Triple Obstruction!
Can ANY 3 complete square pairs in a 3x3 magic square (9-sq, 8-sq, or 3-pair 7-sq,
square OR non-square center!) have their Gaussian angles lie in a rank-1 subgroup
<A> of S^1(Q) with small integer multiples (k1*A, k2*A, k3*A), 1 <= k1 < k2 < k3 <= 8?!

For every primitive triple (k1, k2, k3) (gcd(k1,k2,k3)=1, 1 <= k1 < k2 < k3 <= 8),
we test ALL 16 signed 3-term linear relations c1*sin(k1*A) + c2*sin(k2*A) + c3*sin(k3*A) = 0
in u = tan(A/2) in Q \ {0, +-1} (EXACT polynomial factorization over Z[u]!).
"""

from __future__ import annotations

import itertools
import math
import sympy as sp


def sin_mult_u(n: int, u: sp.Symbol) -> sp.Expr:
    c1 = (1 - u**2) / (1 + u**2)
    s1 = (2 * u) / (1 + u**2)
    cr, sr = sp.Integer(1), sp.Integer(0)
    for _ in range(n):
        cr, sr = sp.together(cr * c1 - sr * s1), sp.together(cr * s1 + sr * c1)
    return sr


def main() -> None:
    u = sp.Symbol("u")
    sines = {k: sin_mult_u(k, u) for k in range(1, 9)}
    rels = [
        (1, -2, -1), (1, -2, 1), (1, -1, -2), (1, -1, -1),
        (1, -1, 1),  (1, -1, 2), (1, 1, -2),  (1, 1, -1),
        (1, 1, 1),   (1, 1, 2),  (1, 2, -1),  (1, 2, 1),
        (2, -1, -1), (2, -1, 1), (2, 1, -1),  (2, 1, 1),
    ]

    triples = [
        (k1, k2, k3)
        for k1 in range(1, 9)
        for k2 in range(k1 + 1, 9)
        for k3 in range(k2 + 1, 9)
        if math.gcd(k1, math.gcd(k2, k3)) == 1
    ]
    print(f"Testing ALL {len(triples)} primitive rank-1 angle triples (k1, k2, k3) <= 8 across all 16 relations...")

    hits = []
    for k1, k2, k3 in triples:
        f1, f2, f3 = sines[k1], sines[k2], sines[k3]
        for c1, c2, c3 in rels:
            num, _ = sp.fraction(sp.together(c1 * f1 + c2 * f2 + c3 * f3))
            if num == 0:
                hits.append(((k1, k2, k3), (c1, c2, c3), "IDENTICAL"))
                continue
            p = sp.Poly(num, u, domain="ZZ")
            for triv in (u, u - 1, u + 1, u**2 + 1):
                pt = sp.Poly(triv, u, domain="ZZ")
                while True:
                    q, r = sp.div(p, pt, domain="ZZ")
                    if r.is_zero:
                        p = q
                    else:
                        break
            if p.degree() <= 0:
                continue
            for fac, _ in sp.factor_list(p.as_expr())[1]:
                pf = sp.Poly(fac, u)
                if pf.degree() == 1:
                    a, b = pf.all_coeffs()
                    rt = sp.Rational(-b, a)
                    # Check all 3 sines nonzero and distinct in |.|
                    vals = [abs(sp.simplify(f.subs(u, rt))) for f in (f1, f2, f3)]
                    if all(v != 0 for v in vals) and len(set(vals)) == 3:
                        # Also check if 1 + rt^2 is a rational square (double-angle condition for square center!)
                        one_p = 1 + rt**2
                        is_da = (math.isqrt(one_p.p)**2 == one_p.p) and (math.isqrt(one_p.q)**2 == one_p.q)
                        hits.append(((k1, k2, k3), (c1, c2, c3), rt, is_da, vals))

    print(f"Total non-degenerate rational hits (for ANY rational angle A): {len(hits)}")
    da_hits = [h for h in hits if len(h) > 3 and h[3]]
    print(f"Total non-degenerate DOUBLE-ANGLE hits (1 + u^2 = sq): {len(da_hits)}")
    for h in hits[:25]:
        print("  HIT:", h)


if __name__ == "__main__":
    main()
