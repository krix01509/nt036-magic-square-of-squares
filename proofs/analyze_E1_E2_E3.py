#!/usr/bin/env python3
"""
Exact analysis of the three elliptic curves E1, E2, E3 governing the Conjugate-Triple Obstruction:
  (Case I-2)   W^2 = u^4 - 3*u^2 + 1           -> E1: Y^2 = X*(X + 1)*(X + 5)
  (Case IIb-3) W^2 = u^4 + 30*u^2 + 1          -> E2: Y^2 = T*(T - 7)*(T - 8)
  (Case IIb-1) W^2 = P(u)*P(-u) (deg 12)       -> E3: Y^2 = z*(9*z - 32)^2 - 576*(z - 4)^2  (where z = (u + 1/u)^2)

Wait: ALSO check Case IIb-2 (f1 - f3 = 2*f2 => v = 2*u / (3*(1 - u^2))) explicitly!
And perform:
1. Exact Weierstrass reduction (minimal model, discriminant, j-invariant, conductor candidates).
2. Exact torsion subgroup computation (Lutz-Nagell / Mazur).
3. Exact 2-descent via 2-isogeny (for E1, E2 which have full rational 2-torsion, AND check E3's rational 2-torsion!)
   to PROVE rank = 0 (or find generators if rank > 0!).
4. Check for ANY rational points of moderate height.
"""

from __future__ import annotations

import math
import sympy as sp


def check_E3_derivation_and_IIb2() -> None:
    u = sp.Symbol("u")
    # 1. Verify E3 identity for Case IIb-1
    v1 = 3 * (u**2 - 1) / (2 * u)
    ca, sa = (1 - u**2) / (1 + u**2), 2 * u / (1 + u**2)
    cb1, sb1 = (1 - v1**2) / (1 + v1**2), 2 * v1 / (1 + v1**2)
    f1 = sp.together(sa * cb1 + ca * sb1)
    f3 = sa
    f4 = sp.together((f1 - f3) / 2)
    c2 = sp.factor(sp.together(1 - f4**2))
    num, den = sp.fraction(c2)
    # Check num = P(u)*P(-u) where P(u) = 9u^6 - 24u^5 - 5u^4 + 48u^3 - 5u^2 - 24u + 9
    P = 9*u**6 - 24*u**5 - 5*u**4 + 48*u**3 - 5*u**2 - 24*u + 9
    assert sp.expand(num - P * P.subs(u, -u)) == 0
    # Express P(u)*P(-u)/u^6 in terms of z = (u + 1/u)^2
    z = sp.Symbol("z")
    E3_rhs = sp.expand(z * (9*z - 32)**2 - 576 * (z - 4)**2)
    # Wait: check sign!
    check_expr = sp.simplify(P * P.subs(u, -u) / u**6 - (-E3_rhs.subs(z, (u + 1/u)**2)))
    check_expr_pos = sp.simplify(P * P.subs(u, -u) / u**6 - E3_rhs.subs(z, (u + 1/u)**2))
    print("E3 check (-rhs):", check_expr, "| (+rhs):", check_expr_pos)
    if check_expr == 0:
        E3_rhs = -E3_rhs
    print("EXACT E3 curve: Y^2 =", sp.factor(E3_rhs), "=", sp.expand(E3_rhs))

    # 2. Check Case IIb-2 explicitly: f1 - f3 = 2*f2 => v = 2*u / (3*(1 - u^2))
    v2 = 2 * u / (3 * (1 - u**2))
    cb2, sb2 = (1 - v2**2) / (1 + v2**2), 2 * v2 / (1 + v2**2)
    g1 = sp.together(sa * cb2 + ca * sb2)
    g2 = sp.together(sa * cb2 - ca * sb2)
    g3 = sa
    assert sp.simplify(g1 - g3 - 2 * g2) == 0
    g4 = sp.together((g1 + g3) / 2)
    c2_2 = sp.factor(sp.together(1 - g4**2))
    num2, den2 = sp.fraction(c2_2)
    print("Case IIb-2: f4 =", sp.factor(g4))
    print("Case IIb-2: 1 - f4^2 numerator =", sp.factor(num2))
    assert sp.expand(num2 - num) == 0, "Case IIb-2 numerator differs from IIb-1!"
    print("[VERIFIED] Case IIb-2 produces the EXACT SAME curve W^2 = P(u)*P(-u) as Case IIb-1!")


def two_isogeny_descent_rank_bound(a: int, b: int, name: str) -> None:
    """
    Exact descent via 2-isogeny for E: y^2 = x^3 + a*x^2 + b*x (with b != 0, a^2 - 4*b != 0)!
    Standard theorem (Silverman, AEC Ch. X, Prop 4.9):
      E : y^2 = x^3 + a*x^2 + b*x
      E': y^2 = x^3 - 2*a*x^2 + (a^2 - 4*b)*x
      Homogeneous spaces for phi: E -> E':
        C_d : d*w^2 = d^2*u^4 + a*d*u^2*v^2 + b*v^4     (equivalently, b1*w^2 = b1^2*u^4 + a*b1*u^2*v^2 + b2*v^4?
        Standard form: w^2 = b1*u^4 + a*u^2*v^2 + b2*v^4  with b1*b2 = b, b1 squarefree dividing b!)
      Wait: exact formula (Silverman X.4.9):
        Im(alpha_E) consists of d in Q*/(Q*)^2 (squarefree divisors of b, +- signs) such that:
          N^2 = d * M^4 + a * M^2 * e^2 + (b // d) * e^4   has a NONTRIVIAL integer solution (M, e, N) with gcd(M, e) = 1!
        Wait: d = 1 always works (M=1, e=0 -> N=1), and d = b always works (M=0, e=1 -> N=b? Wait: d=b gives b*M^4 + a*M^2*e^2 + e^4 => M=0, e=1, N=1! Yes!).
        And for E' with a' = -2*a, b' = a^2 - 4*b:
        Im(alpha_E') consists of d' (squarefree divisors of b', +- signs) such that:
          N^2 = d' * M^4 + a' * M^2 * e^2 + (b' // d') * e^4  has a nontrivial integer solution!
        Then:
          2^rank(E) = |Im(alpha_E)| * |Im(alpha_E')| / 4 !
        And an UPPER BOUND on |Im(alpha)| is the number of d passing local solvability over R and Q_p for all primes p | 2*b*(a^2-4b) (the 2-Selmer bound)!
    """
    print(f"\n=== EXACT 2-ISOGENY DESCENT FOR {name}: y^2 = x^3 + ({a})*x^2 + ({b})*x ===")
    ap = -2 * a
    bp = a * a - 4 * b
    print(f"  Dual isogenous curve E': y^2 = x^3 + ({ap})*x^2 + ({bp})*x")

    def squarefree_divisors(n: int) -> list[int]:
        n = abs(n)
        primes = list(sp.factorint(n).keys())
        divs = [1]
        for p in primes:
            divs = divs + [d * p for d in divs]
        return sorted(divs + [-d for d in divs])

    def has_local_sol_R(c4: int, c2: int, c0: int) -> bool:
        # Check if c4*t^4 + c2*t^2 + c0 >= 0 for some real t (or t=infty)
        if c4 > 0 or c0 > 0:
            return True
        # Both <= 0: max at t^2 = -c2/(2*c4) if c2 > 0
        if c2 > 0 and c4 < 0:
            # value at vertex: c0 - c2^2/(4*c4) >= 0 <=> c2^2 - 4*c4*c0 >= 0 (since c4 < 0)
            return c2 * c2 - 4 * c4 * c0 >= 0
        return False

    def has_local_sol_mod_pk(c4: int, c2: int, c0: int, p: int, k: int) -> bool:
        # Check if N^2 == c4*M^4 + c2*M^2*e^2 + c0*e^4 (mod p^k) has a primitive solution (p !| gcd(M, e))
        mod = p ** k
        sq = set((r * r) % mod for r in range(mod))
        # Primitive => either e = 1 (M in 0..mod-1) or M = 1 (e in multiples of p)
        for M in range(mod):
            val = (c4 * pow(M, 4, mod) + c2 * pow(M, 2, mod) + c0) % mod
            if val in sq:
                return True
        for e in range(0, mod, p):
            val = (c4 + c2 * pow(e, 2, mod) + c0 * pow(e, 4, mod)) % mod
            if val in sq:
                return True
        return False

    def selmer_candidates(A: int, B: int, tag: str) -> list[int]:
        # Bad primes dividing 2 * B * (A^2 - 4*B)
        bad = sorted(set(sp.factorint(abs(2 * B * (A*A - 4*B))).keys()))
        # Choose p^k strong enough for Hensel check
        check_mods = []
        for p in bad:
            if p == 2:
                check_mods.append((2, 6))  # mod 64
            elif p <= 7:
                check_mods.append((p, 3))
            elif p <= 31:
                check_mods.append((p, 2))
            else:
                check_mods.append((p, 1))
        # Also include a few small good primes for safety (redundant by Hasse-Weil but fast)
        cands = []
        for d in squarefree_divisors(B):
            # Reduce B/d by square factor? Wait: d must divide B, and actually d*M^4 + A*M^2*e^2 + (B/d)*e^4
            # Note: if B has square factors, d runs over squarefree divisors of B (actually d in Q*/Q*^2 supported on primes | B).
            # Wait: for a squarefree d NOT dividing B (Wait: if p | B, p | B^1 so d | B ALWAYS for squarefree d supported on primes | B!).
            assert B % d == 0
            c4 = d
            c2 = A
            c0 = B // d
            if not has_local_sol_R(c4, c2, c0):
                continue
            ok = True
            for p, k in check_mods:
                if not has_local_sol_mod_pk(c4, c2, c0, p, k):
                    ok = False
                    break
            if ok:
                # Also search small global solutions (M, e <= 50)
                glob = None
                for e in range(0, 51):
                    for M in range(0, 51):
                        if M == 0 and e == 0:
                            continue
                        if math.gcd(M, e) != 1:
                            continue
                        val = c4 * M**4 + c2 * M**2 * e**2 + c0 * e**4
                        if val >= 0:
                            r = math.isqrt(val)
                            if r * r == val:
                                glob = (M, e, r)
                                break
                    if glob:
                        break
                cands.append((d, glob))
        print(f"  Selmer({tag}) [bad primes {bad}]: size <= {len(cands)}")
        for d, glob in cands:
            print(f"    d = {d:6d} : global_pt(M,e,N) = {glob}")
        return [d for d, _ in cands]

    s1 = selmer_candidates(a, b, "phi: E -> E'")
    s2 = selmer_candidates(ap, bp, "phi': E' -> E")
    prod = len(s1) * len(s2)
    rank_upper = int(round(math.log2(prod / 4)))
    print(f"  ==> 2^rank(E) <= {len(s1)} * {len(s2)} / 4 = {prod // 4}  ==>  rank(E) <= {rank_upper} !!")


if __name__ == "__main__":
    check_E3_derivation_and_IIb2()
    # E1: Y^2 = X*(X + 1)*(X + 5) = X^3 + 6*X^2 + 5*X
    two_isogeny_descent_rank_bound(6, 5, "E1 (Case I-2: u^4 - 3u^2 + 1)")
    # E2: Y^2 = T*(T - 7)*(T - 8) = T^3 - 15*T^2 + 56*T
    two_isogeny_descent_rank_bound(-15, 56, "E2 (Case IIb-3/4: u^4 + 30u^2 + 1)")
