#!/usr/bin/env python3
"""
8-core parallel exact resultant solver for:
  - Theorem 8: e = p^4 * q^2  (a = 4, b = 2, k in {1, 2, 3}, m in {+1, -1})
  - Theorem 9: e = p^3 * q^3  (a = 3, b = 3, (k, m) in {(1,+-1), (1,+-2), (2,+-2)} up to p<->q symmetry!)

100% exact over Z[u, v] using SymPy resultant + exact rational root certification (zero floating point!).
"""

from __future__ import annotations

import itertools
import multiprocessing as mp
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
    p = sp.Poly(expr, var, domain="ZZ")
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
    facs = sp.factor_list(p.as_expr())[1]
    roots = []
    for fac, _ in facs:
        pf = sp.Poly(fac, var)
        if pf.degree() == 1:
            a, b = pf.all_coeffs()
            roots.append(sp.Rational(-b, a))
    return roots


def solve_block(task: tuple[int, int, int, int]) -> tuple[tuple[int, int, int, int], int, list, float]:
    a, b, k, m = task
    t0 = time.time()
    u, v = sp.symbols("u v")
    cA, sA = (1 - u**2) / (1 + u**2), 2 * u / (1 + u**2)
    cB, sB = (1 - v**2) / (1 + v**2), 2 * v / (1 + v**2)

    caA, saA = sin_cos_mult(a, cA, sA)
    ckA, skA = sin_cos_mult(k, cA, sA)
    cbB, sbB = sin_cos_mult(b, cB, sB)
    cmB, smB = sin_cos_mult(m, cB, sB)

    f1 = sp.together(saA * cbB + caA * sbB)
    f2 = sp.together(saA * cbB - caA * sbB)
    f3 = sp.together(skA * cbB + ckA * sbB)
    f4 = sp.together(saA * cmB + caA * smB)
    F = [f1, f2, f3, f4]

    partitions = [
        ((0, 1), (2, 3)),
        ((2, 3), (0, 1)),
        ((0, 2), (1, 3)),
        ((1, 3), (0, 2)),
        ((0, 3), (1, 2)),
        ((1, 2), (0, 3)),
    ]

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
                        rat_hits.append(((i,j,k_idx,l_idx), (sg_j,sg_k,sg_l), str(rt), str(rv)))
    return (task, zero_res, rat_hits, time.time() - t0)


if __name__ == "__main__":
    # Tasks for Theorem 8: e = p^4 * q^2 (all 6 remaining blocks!)
    tasks_42 = [(4, 2, k, m) for k in (1, 2, 3) for m in (1, -1)]
    print("=== PARALLEL EXACT RESULTANT SOLVER: e = p^4 * q^2 (6 blocks, 288 systems) ===", flush=True)
    with mp.Pool(6) as pool:
        for task, zr, hits, dt in pool.imap_unordered(solve_block, tasks_42):
            print(f"  e = p^{task[0]}*q^{task[1]} (k={task[2]}, m={task[3]:+d}): zero_res={zr}, hits={len(hits)} ({dt:.1f}s)", flush=True)
            if hits:
                print("   HITS:", hits, flush=True)

    # Tasks for Theorem 9: e = p^3 * q^3 (up to p <-> q symmetry: (1,+-1), (1,+-2), (2,+-2) = 6 blocks!)
    tasks_33 = [(3, 3, 1, 1), (3, 3, 1, -1), (3, 3, 1, 2), (3, 3, 1, -2), (3, 3, 2, 2), (3, 3, 2, -2)]
    print("\n=== PARALLEL EXACT RESULTANT SOLVER: e = p^3 * q^3 (6 blocks, 288 systems) ===", flush=True)
    with mp.Pool(6) as pool:
        for task, zr, hits, dt in pool.imap_unordered(solve_block, tasks_33):
            print(f"  e = p^{task[0]}*q^{task[1]} (k={task[2]}, m={task[3]:+d}): zero_res={zr}, hits={len(hits)} ({dt:.1f}s)", flush=True)
            if hits:
                print("   HITS:", hits, flush=True)
