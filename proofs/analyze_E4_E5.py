#!/usr/bin/env python3
"""
EXACT 2-ISOGENY DESCENT ON THE TWO OTHER ELLIPTIC QUOTIENTS E4 AND E5 OF C: W^2 = P(u)*P(-u)!!

Recall:
  g(z) = 81*z^3 - 1152*z^2 + 5632*z - 9216
Every rational point (u, W) on W^2 = P(u)*P(-u) (with u != 0) has z = (u + 1/u)^2,
and satisfies:
  (E3) W_1^2 = g(z)                     where W_1 = W / u^3
  (E4) Y_4^2 = (z - 4) * g(z)           where Y_4 = (u - 1/u) * W_1
  (E5) Y_5^2 = z * g(z)                 where Y_5 = (u + 1/u) * W_1

Because E4 has a rational root at z = 4 and E5 has a rational root at z = 0,
BOTH E4 and E5 map birationally to Weierstrass models y^2 = x^3 + a*x^2 + b*x
with rational 2-torsion, so exact 2-isogeny descent applies directly!!
"""

from __future__ import annotations

import math
import sympy as sp


def quartic_with_root_to_weierstrass(poly_expr: sp.Expr, var: sp.Symbol, root: sp.Rational, name: str):
    """
    Convert Y^2 = f(z) (deg 4 with rational root z = root) to monic Weierstrass y^2 = x^3 + a2*x^2 + a4*x + a6.
    Let t = 1 / (z - root), so z = root + 1/t.
    Then t^4 * f(root + 1/t) is a CUBIC in t: c3*t^3 + c2*t^2 + c1*t + c0 (with c3 != 0 since simple root)!
    Wait: check if c0 == 0? No, c3 is f'(root) != 0, c0 is leading coeff of f(z)!
    Multiply by c3^2 and set X = c3 * t, Y_w = c3 * t^2 * Y:
      Y_w^2 = X^3 + c2 * X^2 + c1*c3 * X + c0*c3^2 !
    """
    t = sp.Symbol("t")
    cubic = sp.expand(t**4 * poly_expr.subs(var, root + 1 / t))
    p_cub = sp.Poly(cubic, t)
    assert p_cub.degree() == 3, f"Expected cubic, got {cubic}"
    c3, c2, c1, c0 = [sp.Rational(c) for c in p_cub.all_coeffs()]
    print(f"\n=== {name} ===")
    print(f"  Quartic: Y^2 = {sp.factor(poly_expr)}")
    print(f"  t = 1/(z - {root}) => cubic = {cubic}")
    # Make X = c3 * t => X^3 + c2*X^2 + (c1*c3)*X + (c0*c3^2)
    X = sp.Symbol("X")
    W_rhs = X**3 + c2 * X**2 + (c1 * c3) * X + (c0 * c3**2)
    print(f"  Monic Weierstrass: Y_w^2 = {W_rhs}")
    print(f"  Factored RHS: {sp.factor(W_rhs)}")
    # Scale out any common d^2 / d^3 / d^6 from (c2, c1*c3, c0*c3^2)
    a2, a4, a6 = c2, c1 * c3, c0 * c3**2
    # Clear denominators first if any
    den = math.lcm(a2.q, a4.q, a6.q)
    a2, a4, a6 = int(a2 * den), int(a4 * den**2), int(a6 * den**3)
    # Remove any prime d where d | a2, d^2 | a4, d^3 | a6
    g_primes = sorted(set(sp.factorint(abs(a2)).keys()) | set(sp.factorint(abs(a4)).keys()) | set(sp.factorint(abs(a6)).keys()))
    for pr in g_primes:
        while a2 % pr == 0 and a4 % (pr**2) == 0 and a6 % (pr**3) == 0:
            a2 //= pr
            a4 //= pr**2
            a6 //= pr**3
    print(f"  Reduced integer Weierstrass: y^2 = x^3 + ({a2})*x^2 + ({a4})*x + ({a6})")
    rhs_red = X**3 + a2 * X**2 + a4 * X + a6
    print(f"  Factored reduced RHS: {sp.factor(rhs_red)}")

    # Compute invariants & torsion bound via #E(F_p)
    b2 = 4 * a2
    b4 = 2 * a4
    b6 = 4 * a6
    c4 = b2**2 - 24 * b4
    c6 = -b2**3 + 36 * b2 * b4 - 216 * b6
    Delta = (c4**3 - c6**2) // 1728
    print(f"  Delta = {Delta} = {sp.factorint(abs(Delta))}")
    tors_gcd = 0
    for p in sp.primerange(5, 120):
        if Delta % p == 0:
            continue
        cnt = 1
        for xv in range(p):
            v = (xv**3 + a2 * xv**2 + a4 * xv + a6) % p
            if v == 0:
                cnt += 1
            elif pow(v, (p - 1) // 2, p) == 1:
                cnt += 2
        tors_gcd = math.gcd(tors_gcd, cnt)
    print(f"  gcd(#E(F_p), 5<=p<120) = {tors_gcd}")

    # Search small rational points on y^2 = x^3 + a2*x^2 + a4*x + a6!
    pts = []
    for q in range(1, 25):
        q2 = q * q
        q4 = q2 * q2
        q6 = q4 * q2
        for p in range(-1500, 1501):
            if math.gcd(abs(p), q) != 1:
                continue
            val = p**3 + a2 * p**2 * q2 + a4 * p * q4 + a6 * q6
            if val >= 0:
                r = math.isqrt(val)
                if r * r == val:
                    pts.append((sp.Rational(p, q2), sp.Rational(r, q**3)))
    print(f"  Small rational points found (|p|<=1500, q<=24, y>=0): {len(pts)}")
    for pt in pts[:15]:
        print(f"    x={pt[0]}, y={pt[1]}")
    return a2, a4, a6, Delta, pts


def check_analytic_rank_hint(a2: int, a4: int, a6: int, Delta: int, name: str) -> None:
    """
    Quick Birch-Swinnerton-Dyer sanity check: compute product_{p <= X} (p / #E(F_p))
    (Mestre-Nagao / Birch-Swinnerton-Dyer heuristic sum: sum_{p<=X} (-a_p * log(p) / p) ~ (rank - 1/2) * log(X)!)
    """
    s = 0.0
    for p in sp.primerange(5, 2000):
        if Delta % p == 0:
            continue
        cnt = 1
        for xv in range(p):
            v = (xv**3 + a2 * xv**2 + a4 * xv + a6) % p
            if v == 0:
                cnt += 1
            elif pow(v, (p - 1) // 2, p) == 1:
                cnt += 2
        ap = p + 1 - cnt
        s += (-ap) * math.log(p) / p
    est = s / math.log(2000) + 0.5
    print(f"  BSD Mestre-Nagao rank estimate for {name} (p<=2000): {est:.3f} (raw sum={s:.3f})")


if __name__ == "__main__":
    z = sp.Symbol("z")
    g = 81 * z**3 - 1152 * z**2 + 5632 * z - 9216

    e4_info = quartic_with_root_to_weierstrass((z - 4) * g, z, sp.Rational(4), "E4: Y^2 = (z - 4) * g(z)")
    check_analytic_rank_hint(*e4_info[:4], "E4")

    e5_info = quartic_with_root_to_weierstrass(z * g, z, sp.Rational(0), "E5: Y^2 = z * g(z)")
    check_analytic_rank_hint(*e5_info[:4], "E5")
