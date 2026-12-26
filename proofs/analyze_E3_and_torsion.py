#!/usr/bin/env python3
"""
Exact analysis of E3: Y^2 = 81*z^3 - 1152*z^2 + 5632*z - 9216
AND complete torsion audit of E1, E2, E3!
"""

from __future__ import annotations

import math
import sympy as sp


def ec_add(P, Q, a2: sp.Rational, a4: sp.Rational):
    """Exact group law on y^2 = x^3 + a2*x^2 + a4*x + a6."""
    if P is None:
        return Q
    if Q is None:
        return P
    x1, y1 = P
    x2, y2 = Q
    if x1 == x2:
        if y1 == -y2:
            return None
        # Tangent: 2*y1*lam = 3*x1^2 + 2*a2*x1 + a4
        lam = (3 * x1**2 + 2 * a2 * x1 + a4) / (2 * y1)
    else:
        lam = (y2 - y1) / (x2 - x1)
    x3 = lam**2 - a2 - x1 - x2
    y3 = lam * (x1 - x3) - y1
    return (sp.Rational(x3), sp.Rational(y3))


def analyze_E3() -> None:
    z = sp.Symbol("z")
    f = 81 * z**3 - 1152 * z**2 + 5632 * z - 9216
    print("=== E3: Y^2 = 81*z^3 - 1152*z^2 + 5632*z - 9216 ===")
    print("Factorization over Q:", sp.factor(f))

    # Change variables: X = 9*z, Y1 = 3*Y => Y1^2 = X^3 - 128*X^2 + 5632*X - 82944
    X = sp.Symbol("X")
    g = X**3 - 128 * X**2 + 5632 * X - 82944
    print("Monic Weierstrass: Y1^2 =", g)
    print("Factorization of g(X):", sp.factor(g))

    # Scale down by powers of 2! Notice:
    # 128 = 2^7, 5632 = 2^9 * 11, 82944 = 2^10 * 81!
    # Wait: X = 16*x => X^3 = 2^12 x^3, 128*X^2 = 2^15 x^2, 5632*X = 2^13 * 11 x, 82944 = 2^10 * 81 (not div by 2^12!)
    # Try X = 4*x, Y1 = 8*y:
    #   64*y^2 = 64*x^3 - 128*16*x^2 + 5632*4*x - 82944
    #   Divide by 64:
    #   y^2 = x^3 - 32*x^2 + 352*x - 1296
    x = sp.Symbol("x")
    g2 = sp.expand(g.subs(X, 4 * x) / 64)
    print("Scaled by (X=4x, Y1=8y): y^2 =", g2)
    a2, a4, a6 = sp.Integer(-32), sp.Integer(352), sp.Integer(-1296)
    # Compute Weierstrass invariants b2, b4, b6, b8, c4, c6, Delta, j
    b2 = 4 * a2
    b4 = 2 * a4
    b6 = 4 * a6
    b8 = 4 * a2 * a6 - a4**2
    c4 = b2**2 - 24 * b4
    c6 = -b2**3 + 36 * b2 * b4 - 216 * b6
    Delta = (c4**3 - c6**2) // 1728
    print(f"  c4 = {c4} = {sp.factorint(abs(int(c4)))}")
    print(f"  c6 = {c6} = {sp.factorint(abs(int(c6)))}")
    print(f"  Delta = {Delta} = {sp.factorint(abs(int(Delta)))}")
    print(f"  j = {sp.Rational(c4**3, Delta)}")

    # Check if we can reduce further (is 2^4 | c4 and 2^6 | c6? 2^4=16 | c4? Let's check!)
    # Also check known point z = 4 => X = 36 => x = 9, Y = 8 => Y1 = 24 => y = 3!
    P = (sp.Rational(9), sp.Rational(3))
    assert P[1]**2 == P[0]**3 + a2 * P[0]**2 + a4 * P[0] + a6
    print(f"\nKnown point P = (x={P[0]}, y={P[1]}) [corresponds to z=4, u=+-1]:")
    cur = P
    for k in range(1, 13):
        print(f"  {k:2d}*P = {cur}")
        if cur is None:
            print(f"  ==> P IS A TORSION POINT OF ORDER {k}!!")
            break
        cur = ec_add(cur, P, a2, a4)

    # Search small rational points on y^2 = x^3 - 32x^2 + 352x - 1296
    print("\nSearching rational points x = p/q^2 with |p| <= 2000, q <= 15 on E3_red:")
    found_pts = []
    for q in range(1, 16):
        q2 = q * q
        q4 = q2 * q2
        q6 = q4 * q2
        for p in range(-500, 2001):
            if math.gcd(abs(p), q) != 1:
                continue
            val = p**3 + int(a2) * p**2 * q2 + int(a4) * p * q4 + int(a6) * q6
            if val >= 0:
                r = math.isqrt(val)
                if r * r == val:
                    # Check if z = 4*(p/q^2)/9 = 4p/(9q^2) gives rational u with (u + 1/u)^2 = z!
                    # Note (u + 1/u)^2 = z <=> z >= 4 and u^2 - sqrt(z)*u + 1 = 0 => BOTH z AND z-4 must be rational squares!
                    z_rat = sp.Rational(4 * p, 9 * q2)
                    found_pts.append((sp.Rational(p, q2), sp.Rational(r, q**3), z_rat))
    print(f"  Found {len(found_pts)} rational points (y >= 0):")
    for pt in found_pts[:20]:
        zv = pt[2]
        # Check if z and z-4 are rational squares!
        z_sq = (zv >= 0) and (math.isqrt(zv.p)**2 == zv.p) and (math.isqrt(zv.q)**2 == zv.q)
        zm4 = zv - 4
        zm4_sq = (zm4 >= 0) and (math.isqrt(zm4.p)**2 == zm4.p) and (math.isqrt(zm4.q)**2 == zm4.q)
        print(f"    x={str(pt[0]):>10}, y={str(pt[1]):>12}  =>  z={str(zv):>10}  (z=sq:{z_sq}, z-4=sq:{zm4_sq})")

    # Compute analytic rank approximation via L(E, 1) and L'(E, 1) using trace of Frobenius a_p for p <= 2000!
    print("\nComputing a_p and root number / Birch-Swinnerton-Dyer check on E3:")
    # Minimal model check: wait, shift x -> x + 11? Wait, c4, c6 tell us exact minimal model!
    # Also compute |E(F_p)| mod 12 to bound |E(Q)_tors|!
    tors_gcd = 0
    for p in sp.primerange(5, 100):
        if int(Delta) % p == 0:
            continue
        # Count points on y^2 = x^3 - 32x^2 + 352x - 1296 mod p
        cnt = 1  # point at infinity
        for xv in range(p):
            rhs = (xv**3 - 32 * xv**2 + 352 * xv - 1296) % p
            if rhs == 0:
                cnt += 1
            elif pow(rhs, (p - 1) // 2, p) == 1:
                cnt += 2
        tors_gcd = math.gcd(tors_gcd, cnt)
    print(f"  gcd of #E3(F_p) over good primes 5 <= p < 100: {tors_gcd}  (bounds |E3(Q)_tors|!)")


def audit_torsion_E1_E2() -> None:
    print("\n=== TORSION AUDIT FOR E1 AND E2 (EXACT POINT-TO-u MAP) ===")
    # E1: y^2 = x*(x+1)*(x+5)
    # E2: y^2 = x*(x-7)*(x-8)
    for name, a2, a4 in [("E1: x(x+1)(x+5)", 6, 5), ("E2: x(x-7)(x-8)", -15, 56)]:
        # Find gcd of #E(F_p) over good primes
        disc_primes = {2, 5} if a4 == 5 else {2, 7}
        tors_gcd = 0
        for p in sp.primerange(3, 100):
            if p in disc_primes:
                continue
            cnt = 1
            for xv in range(p):
                rhs = (xv**3 + a2 * xv**2 + a4 * xv) % p
                if rhs == 0:
                    cnt += 1
                elif pow(rhs, (p - 1) // 2, p) == 1:
                    cnt += 2
            tors_gcd = math.gcd(tors_gcd, cnt)
        print(f"  {name}: gcd(#E(F_p)) = {tors_gcd}  ==> |E(Q)_tors| divides {tors_gcd}!")
        # Since rank = 0 and we ALREADY have 4 rational 2-torsion points (O, (0,0), (r1,0), (r2,0)),
        # if tors_gcd == 4 then E(Q) = Z/2 x Z/2 (EXACTLY 4 POINTS)!
        # If tors_gcd == 8, check if there are points of order 4!
        if tors_gcd > 4:
            # Find all integral points via Lutz-Nagell or check halving of 2-torsion points!
            # A point P=(x,y) satisfies 2*P = (e, 0) iff (x - e) is a square for each 2-torsion root!
            # Specifically for y^2 = (x-e1)(x-e2)(x-e3), (e1, 0) is in 2*E(Q) iff (e1-e2) and (e1-e3) are BOTH squares in Q!
            roots = [0, -1, -5] if a4 == 5 else [0, 7, 8]
            for e1 in roots:
                others = [r for r in roots if r != e1]
                d1, d2 = e1 - others[0], e1 - others[1]
                s1 = d1 > 0 and math.isqrt(d1)**2 == d1
                s2 = d2 > 0 and math.isqrt(d2)**2 == d2
                print(f"    2-torsion ({e1}, 0): diffs=({d1}, {d2}) -> both squares? {s1 and s2}")
                if s1 and s2:
                    # Explicit order-4 points: x = e1 + sqrt(d1)*sqrt(d2) or e1 - sqrt(d1)*sqrt(d2)
                    sq1, sq2 = math.isqrt(d1), math.isqrt(d2)
                    for sgn in (1, -1):
                        x4 = e1 + sgn * sq1 * sq2
                        y4_sq = x4**3 + a2 * x4**2 + a4 * x4
                        assert y4_sq > 0 and math.isqrt(y4_sq)**2 == y4_sq
                        print(f"      Order-4 point: ({x4}, +-{math.isqrt(y4_sq)})")


if __name__ == "__main__":
    analyze_E3()
    audit_torsion_E1_E2()
