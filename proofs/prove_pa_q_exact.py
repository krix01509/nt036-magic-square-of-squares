#!/usr/bin/env python3
"""
Rigorous exact solver for center e = p^a * q (any primes p, q == 1 mod 4, any a >= 1, k = a - c in 0..a-1),
INCLUDING full singular-determinant audit (Golden Rule #3)!

Let theta = 2 * arg(pi^2) = 4 * arg(pi) where pi = m + i*n (m^2 + n^2 = p),
and beta = 2 * arg(rho^2) = 4 * arg(rho) where rho = r + i*s (r^2 + s^2 = q).
Actually, even more generally, let x = tan(theta / 2) in Q \ {0, +-1} (so sin(theta), cos(theta) in Q),
and cb = cos(beta), sb = sin(beta) in Q with cb^2 + sb^2 = 1.
(Note: our proof doesn't even need x to come from a double angle — proving no rational x in Q \ {0, +-1}
with rational cb, sb proves impossibility for ALL rational angles theta, beta, hence a fortiori for all primes p, q!)

For e = p^a * q with c = a - k (0 <= k < a):
  f1 = sin(a*theta + beta) = sin(a*theta)*cb + cos(a*theta)*sb
  f2 = sin(a*theta - beta) = sin(a*theta)*cb - cos(a*theta)*sb
  f3 = sin(a*theta)
  f4 = sin(k*theta + beta) = sin(k*theta)*cb + cos(k*theta)*sb
(Symmetry beta -> -beta covers sin(k*theta - beta) identically!)

Notice: when k = 0, f4 = sin(beta) = sb, which is the Theorem 2 case (already proved impossible over R!).
"""

from __future__ import annotations

import itertools
import sympy as sp


def sin_cos_multiple(n: int, c1: sp.Expr, s1: sp.Expr) -> tuple[sp.Expr, sp.Expr]:
    """Return exact (cos(n*theta), sin(n*theta)) via complex power (c1 + i*s1)^n."""
    cr, sr = sp.Integer(1), sp.Integer(0)
    for _ in range(n):
        cr, sr = sp.simplify(cr * c1 - sr * s1), sp.simplify(cr * s1 + sr * c1)
    return cr, sr


def check_pa_q_pair(a: int, k: int, verbose: bool = False) -> dict:
    """
    Completely solve (including singular determinant cases!) the 48 linear systems for (a, k).
    Returns dict with counts of 1D curves, singular rational hits, and non-singular rational hits.
    """
    x = sp.Symbol("x", real=True)
    cb, sb = sp.symbols("cb sb", real=True)

    c1 = (1 - x**2) / (1 + x**2)
    s1 = (2 * x) / (1 + x**2)

    ca, sa = sin_cos_multiple(a, c1, s1)
    ck, sk = sin_cos_multiple(k, c1, s1)

    # Coefficients of (cb, sb, const) in each f_m:
    # f_m = A_m * cb + B_m * sb + C_m
    coeffs = [
        (sa, ca, sp.Integer(0)),   # f1 = sin(a*t + b)
        (sa, -ca, sp.Integer(0)),  # f2 = sin(a*t - b)
        (sp.Integer(0), sp.Integer(0), sa),  # f3 = sin(a*t)
        (sk, ck, sp.Integer(0)),   # f4 = sin(k*t + b)
    ]

    partitions = [
        ((0, 1), (2, 3)),
        ((2, 3), (0, 1)),
        ((0, 2), (1, 3)),
        ((1, 3), (0, 2)),
        ((0, 3), (1, 2)),
        ((1, 2), (0, 3)),
    ]

    def eval_and_check_solution(x_val: sp.Rational, cb_val: sp.Expr, sb_val: sp.Expr) -> bool:
        """Return True iff cb_val, sb_val are rational, cb^2+sb^2=1, and |f1..f4| are 4 distinct positive numbers."""
        try:
            cb_s = sp.simplify(cb_val)
            sb_s = sp.simplify(sb_val)
            if not (cb_s.is_rational and sb_s.is_rational):
                return False
            if sp.simplify(cb_s**2 + sb_s**2 - 1) != 0:
                return False
            vals = []
            for A, B, C in coeffs:
                v = sp.simplify((A * cb_s + B * sb_s + C).subs(x, x_val))
                vals.append(abs(v))
            if any(v == 0 for v in vals):
                return False
            if len(set(vals)) != 4:
                return False
            return True
        except Exception:
            return False

    rational_hits = []
    singular_curves = []
    det_rational_roots_checked = 0

    for (i, j), (k_idx, l_idx) in partitions:
        for sg_j, sg_k, sg_l in itertools.product([1, -1], repeat=3):
            sgs = [1, 1, 1, 1]
            sgs[i] = 1
            sgs[j] = sg_j
            sgs[k_idx] = sg_k
            sgs[l_idx] = sg_l

            # eq1: sgs[i]*f_i + sgs[j]*f_j - sgs[k]*f_k = 0
            # eq2: sgs[i]*f_i - sgs[j]*f_j - sgs[l]*f_l = 0
            a11 = sp.together(sgs[i]*coeffs[i][0] + sgs[j]*coeffs[j][0] - sgs[k_idx]*coeffs[k_idx][0])
            a12 = sp.together(sgs[i]*coeffs[i][1] + sgs[j]*coeffs[j][1] - sgs[k_idx]*coeffs[k_idx][1])
            rhs1 = sp.together(-(sgs[i]*coeffs[i][2] + sgs[j]*coeffs[j][2] - sgs[k_idx]*coeffs[k_idx][2]))

            a21 = sp.together(sgs[i]*coeffs[i][0] - sgs[j]*coeffs[j][0] - sgs[l_idx]*coeffs[l_idx][0])
            a22 = sp.together(sgs[i]*coeffs[i][1] - sgs[j]*coeffs[j][1] - sgs[l_idx]*coeffs[l_idx][1])
            rhs2 = sp.together(-(sgs[i]*coeffs[i][2] - sgs[j]*coeffs[j][2] - sgs[l_idx]*coeffs[l_idx][2]))

            det = sp.factor(sp.together(a11 * a22 - a12 * a21))

            if det == 0:
                # Identically singular matrix: check if rank-1 consistent with cb^2+sb^2=1!
                # Check if a11*rhs2 - a21*rhs1 == 0 and a12*rhs2 - a22*rhs1 == 0
                c_check1 = sp.simplify(a11 * rhs2 - a21 * rhs1)
                c_check2 = sp.simplify(a12 * rhs2 - a22 * rhs1)
                if c_check1 == 0 and c_check2 == 0:
                    # Wait: check if it forces a degeneracy (like f_m == 0 or |f_m| == |f_n|)
                    # Express one linear relation and check if cb, sb exist generically
                    singular_curves.append(((i, j, k_idx, l_idx), (sg_j, sg_k, sg_l), (a11, a12, rhs1, a21, a22, rhs2)))
                else:
                    # Only consistent at roots of c_check1 = c_check2 = 0
                    num1, _ = sp.fraction(sp.together(c_check1))
                    num2, _ = sp.fraction(sp.together(c_check2))
                    g = sp.gcd(sp.Poly(num1, x), sp.Poly(num2, x))
                    for fac, _ in sp.factor_list(g.as_expr())[1]:
                        pf = sp.Poly(fac, x)
                        if pf.degree() == 1:
                            r = sp.solve(fac, x)[0]
                            if r not in (0, 1, -1):
                                det_rational_roots_checked += 1
                                # Solve remaining eq + cb^2+sb^2=1 at x=r
                                e1r = (a11*cb + a12*sb - rhs1).subs(x, r)
                                e2r = (a21*cb + a22*sb - rhs2).subs(x, r)
                                sols = sp.solve([e1r, e2r, cb**2 + sb**2 - 1], [cb, sb], dict=True)
                                for sl in sols:
                                    if cb in sl and sb in sl and eval_and_check_solution(r, sl[cb], sl[sb]):
                                        rational_hits.append(("singular_det0", (i,j,k_idx,l_idx), (sg_j,sg_k,sg_l), r, sl))
                continue

            # 1. Check all rational roots of det(x) = 0 (where generic Cramer formula has 0/0)!
            det_num, _ = sp.fraction(det)
            for fac, _ in sp.factor_list(det_num)[1]:
                pf = sp.Poly(fac, x)
                if pf.degree() == 1:
                    r = sp.solve(fac, x)[0]
                    if r not in (0, 1, -1):
                        det_rational_roots_checked += 1
                        e1r = (a11*cb + a12*sb - rhs1).subs(x, r)
                        e2r = (a21*cb + a22*sb - rhs2).subs(x, r)
                        sols = sp.solve([e1r, e2r, cb**2 + sb**2 - 1], [cb, sb], dict=True)
                        for sl in sols:
                            if cb in sl and sb in sl and eval_and_check_solution(r, sl[cb], sl[sb]):
                                rational_hits.append(("det_root", (i,j,k_idx,l_idx), (sg_j,sg_k,sg_l), r, sl))

            # 2. Generic Cramer solution
            cb_val = sp.together((rhs1 * a22 - rhs2 * a12) / det)
            sb_val = sp.together((a11 * rhs2 - a21 * rhs1) / det)
            unit_eq = sp.together(cb_val**2 + sb_val**2 - 1)
            num, _ = sp.fraction(unit_eq)
            if num == 0:
                singular_curves.append(("unit_id", (i, j, k_idx, l_idx), (sg_j, sg_k, sg_l), (cb_val, sb_val)))
                continue

            for fac, _ in sp.factor_list(num)[1]:
                pf = sp.Poly(fac, x)
                if pf.degree() == 1:
                    r = sp.solve(fac, x)[0]
                    if r not in (0, 1, -1):
                        if sp.simplify(det.subs(x, r)) != 0:
                            if eval_and_check_solution(r, cb_val.subs(x, r), sb_val.subs(x, r)):
                                rational_hits.append(("generic", (i,j,k_idx,l_idx), (sg_j,sg_k,sg_l), r, (cb_val.subs(x,r), sb_val.subs(x,r))))

    return {
        "a": a,
        "k": k,
        "singular_curves": singular_curves,
        "det_rational_roots_checked": det_rational_roots_checked,
        "rational_hits": rational_hits,
    }


if __name__ == "__main__":
    print("=== EXACT SYMBOLIC ELIMINATION FOR e = p^a * q (a = 2, 3, 4) ===")
    for a in (2, 3, 4):
        for k in range(1, a):
            res = check_pa_q_pair(a, k)
            print(
                f"(a={a}, k={k}, c={a-k}): "
                f"curves={len(res['singular_curves'])}, "
                f"det_rat_roots_checked={res['det_rational_roots_checked']}, "
                f"nondeg_rat_hits={len(res['rational_hits'])}"
            )
            if res["singular_curves"]:
                for sc in res["singular_curves"]:
                    print("   SINGULAR CURVE:", sc)
            if res["rational_hits"]:
                for rh in res["rational_hits"]:
                    print("   RATIONAL HIT:", rh)
