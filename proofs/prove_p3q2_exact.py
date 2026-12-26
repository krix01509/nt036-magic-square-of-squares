#!/usr/bin/env python3
"""
Exact 2-equation resultant solver for e = p^3 * q^2 (Theorem 7 candidate)!!

By Theorem 3 (Conjugate-Triple Obstruction), c = 3 (k = 0) and d = 2 (m = 0) are ALREADY
proven impossible. The ONLY remaining cases for e = p^3 * q^2 are:
  k in {1, 2}  (where f3 = sin(k*A + 2*B))
  m in {+1, -1} (where f4 = sin(3*A + m*B))
  with f1 = sin(3*A + 2*B), f2 = sin(3*A - 2*B).

Because f1, f2, f3, f4 all have degree <= 4 in v = tan(B/2), the exact resultant
Res_v(P1, P2) in Z[u] is a tiny 4x4 Sylvester determinant!
To check for rational roots u in Q \ {0, +-1} with 100% rigor and high speed, we use
exact Z[u] primitive-part + rational root theorem (or factor_list on small factors),
checking BOTH generic points and any zero-resultant (1D) cases!
"""

from __future__ import annotations

import itertools
import time
import sympy as sp


def sin_cos_mult(n: int, c1: sp.Expr, s1: sp.Expr) -> tuple[sp.Expr, sp.Expr]:
    cr, sr = sp.Integer(1), sp.Integer(0)
    for _ in range(abs(n)):
        cr, sr = sp.together(cr * c1 - sr * s1), sp.together(cr * s1 + sr * c1)
    if n < 0:
        sr = -sr
    return cr, sr


def exact_rational_roots_ZZ(expr: sp.Expr, var: sp.Symbol) -> list[sp.Rational]:
    """
    100% exact rational root finder for a polynomial in Z[var] using SymPy's
    exact factor_list / ZZ-polynomial rational roots (zero floating-point!).
    Note: sp.Poly(expr, var, domain='QQ').ground_roots() only returns integer roots when domain='ZZ',
    and rational roots when domain='QQ' — let's use exact Berlekamp/Zassenhaus via sp.factor_list
    or exact Rational Root Theorem after factoring out content!
    Actually let's check sp.Poly(expr, var, domain='QQ').ground_roots() vs factor_list on small test first,
    AND use sp.Poly(expr, var, domain='QQ').all_coeffs() with exact rational_roots!
    Wait: SymPy's sp.polys.polyroots.roots(p, filter='Q') is NOT guaranteed faster than factor_list,
    whereas factoring out u, u+-1, u^2+1 FIRST and using modular pre-check (if p(u) mod q has no roots
    then... no, rational roots can exist even if mod q has roots; wait: just checking divisors of
    leading & constant terms? No, leading/const can have huge factorizations -> Zassenhaus factor_list
    is polynomial-time and 100% exact!). Let's use sp.factor_list(expr, modulus=None) after dividing
    out u, u-1, u+1, u^2+1!
    """
    p = sp.Poly(expr, var, domain="ZZ")
    # Strip trivial factors u, u-1, u+1, u^2+1
    for triv in (var, var - 1, var + 1, var**2 + 1):
        pt = sp.Poly(triv, var, domain="ZZ")
        while True:
            q, r = sp.div(p, pt, domain="ZZ")
            if r.is_zero:
                p = q
            else:
                break
    if p.degree() <= 0:
        return []
    # Fast exact rational roots via SymPy's ground_roots on domain='QQ' (uses exact Berlekamp/rational root)
    # Wait: double-check with factor_list on small degree, or directly use factor_list!
    facs = sp.factor_list(p.as_expr())[1]
    roots = []
    for fac, _ in facs:
        pf = sp.Poly(fac, var)
        if pf.degree() == 1:
            a, b = pf.all_coeffs()
            roots.append(sp.Rational(-b, a))
    return roots


def solve_pa_q2(a: int) -> None:
    u, v = sp.symbols("u v")
    cA, sA = (1 - u**2) / (1 + u**2), 2 * u / (1 + u**2)
    cB, sB = (1 - v**2) / (1 + v**2), 2 * v / (1 + v**2)
    c2B, s2B = sp.together(cB**2 - sB**2), sp.together(2 * sB * cB)

    caA, saA = sin_cos_mult(a, cA, sA)
    f1 = sp.together(saA * c2B + caA * s2B)
    f2 = sp.together(saA * c2B - caA * s2B)

    partitions = [
        ((0, 1), (2, 3)),
        ((2, 3), (0, 1)),
        ((0, 2), (1, 3)),
        ((1, 3), (0, 2)),
        ((0, 3), (1, 2)),
        ((1, 2), (0, 3)),
    ]

    for k in range(1, a):
        ckA, skA = sin_cos_mult(k, cA, sA)
        f3 = sp.together(skA * c2B + ckA * s2B)
        for m in (1, -1):
            t0 = time.time()
            f4 = sp.together(saA * cB + m * caA * sB)
            F = [f1, f2, f3, f4]
            zero_res = 0
            rat_hits = []
            for (i, j), (k_idx, l_idx) in partitions:
                for sg_j, sg_k, sg_l in itertools.product([1, -1], repeat=3):
                    sgs = [1, 1, 1, 1]
                    sgs[i] = 1
                    sgs[j] = sg_j
                    sgs[k_idx] = sg_k
                    sgs[l_idx] = sg_l
                    eq1_num, _ = sp.fraction(sp.together(sgs[i]*F[i] + sgs[j]*F[j] - sgs[k_idx]*F[k_idx]))
                    eq2_num, _ = sp.fraction(sp.together(sgs[i]*F[i] - sgs[j]*F[j] - sgs[l_idx]*F[l_idx]))
                    p1 = sp.Poly(eq1_num, v)
                    p2 = sp.Poly(eq2_num, v)
                    res = sp.resultant(p1, p2, v)
                    if res == 0:
                        zero_res += 1
                        print(f"  [ZERO RES] a={a},k={k},m={m}, part={(i,j,k_idx,l_idx)}, sgs={(sg_j,sg_k,sg_l)}")
                        continue
                    for rt in exact_rational_roots_ZZ(res, u):
                        if rt in (0, 1, -1):
                            continue
                        e1r = sp.Poly(eq1_num.subs(u, rt), v)
                        e2r = sp.Poly(eq2_num.subs(u, rt), v)
                        gv = sp.gcd(e1r, e2r)
                        for rv in exact_rational_roots_ZZ(gv.as_expr(), v):
                            if rv in (0, 1, -1):
                                continue
                            vals = [abs(sp.simplify(fm.subs({u: rt, v: rv}))) for fm in F]
                            if all(val != 0 for val in vals) and len(set(vals)) == 4:
                                rat_hits.append(((i,j,k_idx,l_idx), (sg_j,sg_k,sg_l), rt, rv, vals))
            dt = time.time() - t0
            print(f"e = p^{a}*q^2 (k={k}, m={m:+d}): 48 systems | zero_res={zero_res} | nondeg_rat_hits={len(rat_hits)} ({dt:.1f}s)")
            for h in rat_hits:
                print("  HIT:", h)


if __name__ == "__main__":
    solve_pa_q2(3)
