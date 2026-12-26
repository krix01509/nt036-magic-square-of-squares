#!/usr/bin/env python3
"""
Exact 2-equation symbolic solver for e = p^2 * q^2 (c = 1, d = 1)!!
Recall:
  f1 = sin(2A + 2B)
  f2 = sin(2A - 2B)
  f3 = sin(A + 2B)
  f4 = sin(2A + B)   [Branch +]  OR  sin(2A - B)  [Branch -]
where u = tan(A/2), v = tan(B/2) in Q \ {0, +-1}, with 1+u^2 = sq, 1+v^2 = sq!

Strategy (100% exact, zero approximations!):
For each of the 48 magic-square systems (6 ordered partitions * 8 sign choices):
  Wait: notice {f1, f2, f3} satisfies ONE of the 16 3-term relations, which ALREADY gives:
    tan(2B) = R(u)  (exact rational function of u!)
  AND remember tan(2B) = 4*v*(1 - v^2) / (1 - 6*v^2 + v^4) (rational function of v = tan(B/2)!)
  AND the SECOND equation (involving f4 = sin(2A +- B)) is degree 2 in v!
  EVEN BETTER: f1, f2, f3, f4 are ALL rational functions of (u, v), with degree <= 4 in v:
    Actually let cB = cos(B) = (1-v^2)/(1+v^2), sB = sin(B) = 2v/(1+v^2),
    c2B = cB^2 - sB^2, s2B = 2*sB*cB.
  From the 3-term relation on (f1, f2, f3):
    We know tan(2B) = N(u)/D(u), so (c2B, s2B) = +- (D, N) / sqrt(D^2 + N^2)!
    Better: avoid square roots completely! Take the RESULTANT in v of the two magic-square
    polynomials P1(u, v) = 0 and P2(u, v) = 0!!
    Every rational solution (u, v) MUST be a rational root of Resultant_v(P1, P2) in Q[u]!!
Let's compute Resultant_v(P1, P2) for ALL 48 * 2 = 96 systems of e = p^2 * q^2 RIGHT NOW!
"""

from __future__ import annotations

import itertools
import sympy as sp


def solve_p2q2_exact() -> None:
    u, v = sp.symbols("u v")
    cA, sA = (1 - u**2) / (1 + u**2), 2 * u / (1 + u**2)
    c2A = sp.together(cA**2 - sA**2)
    s2A = sp.together(2 * sA * cA)

    cB, sB = (1 - v**2) / (1 + v**2), 2 * v / (1 + v**2)
    c2B = sp.together(cB**2 - sB**2)
    s2B = sp.together(2 * sB * cB)

    f1 = sp.together(s2A * c2B + c2A * s2B)
    f2 = sp.together(s2A * c2B - c2A * s2B)
    f3 = sp.together(sA * c2B + cA * s2B)
    f4_plus = sp.together(s2A * cB + c2A * sB)
    f4_minus = sp.together(s2A * cB - c2A * sB)

    partitions = [
        ((0, 1), (2, 3)),
        ((2, 3), (0, 1)),
        ((0, 2), (1, 3)),
        ((1, 3), (0, 2)),
        ((0, 3), (1, 2)),
        ((1, 2), (0, 3)),
    ]

    for branch_name, f4 in [("Branch +: f4 = sin(2A + B)", f4_plus), ("Branch -: f4 = sin(2A - B)", f4_minus)]:
        print(f"\n=== EXACT RESULTANT SOLVER FOR e = p^2 * q^2 ({branch_name}) ===")
        F = [f1, f2, f3, f4]
        zero_res_count = 0
        rat_hits = []
        total_checked = 0
        for (i, j), (k, l) in partitions:
            for sg_j, sg_k, sg_l in itertools.product([1, -1], repeat=3):
                sgs = [1, 1, 1, 1]
                sgs[i] = 1
                sgs[j] = sg_j
                sgs[k] = sg_k
                sgs[l] = sg_l
                # Build linear combination eliminating f4 first -> eq_no4 (ONLY depends on (u, 2B), degree 4 in v!)
                # Wait: even simpler! Direct eq1 and eq2 numerators!
                eq1_num, _ = sp.fraction(sp.together(sgs[i]*F[i] + sgs[j]*F[j] - sgs[k]*F[k]))
                eq2_num, _ = sp.fraction(sp.together(sgs[i]*F[i] - sgs[j]*F[j] - sgs[l]*F[l]))
                # Strip trivial content in u, v
                p1 = sp.Poly(eq1_num, v)
                p2 = sp.Poly(eq2_num, v)
                # Compute resultant in v
                res = sp.resultant(p1, p2, v)
                total_checked += 1
                if res == 0:
                    # Common factor in v! Inspect it!
                    g = sp.gcd(p1, p2)
                    zero_res_count += 1
                    print(f"  [ZERO RES] part={(i,j,k,l)}, sgs={(sg_j,sg_k,sg_l)}, gcd={sp.factor(g.as_expr())}")
                    continue
                # Find all rational roots u in Q \ {0, +-1} of res(u) = 0!
                for fac, _ in sp.factor_list(res)[1]:
                    pf = sp.Poly(fac, u)
                    if pf.degree() == 1:
                        rt = sp.solve(fac, u)[0]
                        if rt not in (0, 1, -1):
                            # Check if there is a rational v != 0, +-1 solving BOTH p1(rt, v)=0 and p2(rt, v)=0!
                            e1r = sp.factor(eq1_num.subs(u, rt))
                            e2r = sp.factor(eq2_num.subs(u, rt))
                            gv = sp.gcd(sp.Poly(e1r, v), sp.Poly(e2r, v))
                            for fv, _ in sp.factor_list(gv.as_expr())[1]:
                                pfv = sp.Poly(fv, v)
                                if pfv.degree() == 1:
                                    rv = sp.solve(fv, v)[0]
                                    if rv not in (0, 1, -1):
                                        vals = [abs(sp.simplify(fm.subs({u: rt, v: rv}))) for fm in F]
                                        if all(val != 0 for val in vals) and len(set(vals)) == 4:
                                            rat_hits.append(((i,j,k,l), (sg_j,sg_k,sg_l), rt, rv, vals))
        print(f"  Checked {total_checked} systems | zero-resultant (1D) cases: {zero_res_count} | nondeg rational hits: {len(rat_hits)}")
        for h in rat_hits:
            print("    HIT:", h)


if __name__ == "__main__":
    solve_p2q2_exact()
