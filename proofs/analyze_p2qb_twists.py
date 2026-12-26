#!/usr/bin/env python3
"""
Test ALL elliptic curves and twists for e = p^2 * M (c = 1), covering ALL e = p^2 * q^b (forall b >= 1)!!

Recall from probe_p2q2.py:
All 16 signed 3-term relations on {sin(2A+B), sin(2A-B), sin(A+B)} reduce (up to u -> 1/u)
to 3 cubics C1, C2, C3 and 5 quartics Q1..Q5 in z = u^2, WITH THE ADDITIONAL DOUBLE-ANGLE CONDITION:
    z = u^2 = square   AND   z + 1 = 1 + u^2 = square!

Therefore, for each cubic Q(z):
  Every solution maps to a rational point on ALL THREE elliptic curves:
    (1) Y^2 = Q(z)
    (2) Y^2 = z * Q(z)           [has rational root at z = 0!]
    (3) Y^2 = (z + 1) * Q(z)     [has rational root at z = -1!]
  Wait: AND for C1, C2, C3, remember we can also check u -> 1/u:
    (4) Y^2 = (1 + z) * Q_rev(z) where Q_rev(z) = z^3 * Q(1/z) -> SAME as (3) since (1+z)*z^3*Q(1/z) = z^4*(1+1/z)*Q(1/z)!

And for each quartic Q(z) (degree 4, with Q(0) = 1 = 1^2!):
  (1) Y^2 = Q(z) is ITSELF an elliptic curve (birational to a Weierstrass cubic using known point (0, 1)!)!
  Let's compute the exact Weierstrass model, Delta, torsion bound, small rational points,
  and BSD rank estimate for ALL of them (and exact 2-descent whenever rational 2-torsion exists)!
"""

from __future__ import annotations

import math
import sys
from pathlib import Path
import sympy as sp

sys.path.insert(0, str(Path(__file__).resolve().parent))
from analyze_E4_E5 import quartic_with_root_to_weierstrass, check_analytic_rank_hint


def quartic_with_y0_eq_1_to_weierstrass(c4: int, c3: int, c2: int, c1: int, c0: int, name: str) -> None:
    """
    Convert Y^2 = c4*z^4 + c3*z^3 + c2*z^2 + c1*z + 1 (with c0 = 1, known point (0, 1))
    to Weierstrass form y^2 = x^3 + a2*x^2 + a4*x + a6!
    Standard Connell / Mordell birational map for Y^2 = a*z^4 + b*z^3 + c*z^2 + d*z + e^2 (with e = 1):
      Let X = (2*(Y + 1) + d*z) / z^2
      Wait: exact formula (Mordell, Diophantine Equations Ch. 10 / Silverman):
        With e = 1:
          A2 = c
          A4 = b*d - 4*a
          A6 = a*d^2 + b^2 - 4*a*c
        Wait: verify this classic Jacobian formula symbolically in SymPy!
        For Y^2 = a*z^4 + b*z^3 + c*z^2 + d*z + 1:
          Set t = 1/z, W = Y/z^2 => W^2 = t^4 + d*t^3 + c*t^2 + b*t + a.
          Wait: use the direct map:
            X = (2*(Y + 1) + d*z) / z^2  =>  solve for Y = (X*z^2 - d*z - 2)/2, plug into Y^2 = Q(z)
            and expand! Let's derive & verify exact (a2, a4, a6) symbolically!
    """
    z, Y = sp.symbols("z Y")
    Q = c4*z**4 + c3*z**3 + c2*z**2 + c1*z + c0
    assert c0 == 1
    # Standard transformation (Washington / Cremona / Mordell):
    #   x = (2*(Y + 1) + c1*z) / z^2
    #   y = (4*(Y + 1) + 2*c1*z + 2*c2*z^2 - x*(2*z^2))? Let's compute exact cubic in X!
    # Actually: (2*Y + 2 + c1*z - X*z^2) = 0  =>  2*Y = X*z^2 - c1*z - 2
    # Square both sides:
    #   4*(c4*z^4 + c3*z^3 + c2*z^2 + c1*z + 1) = (X*z^2 - c1*z - 2)^2
    #   = X^2*z^4 - 2*c1*X*z^3 + (c1^2 - 4*X)*z^2 + 4*c1*z + 4
    # Cancel 4*c1*z + 4 and divide by z^2!!
    #   (X^2 - 4*c4)*z^2 - (2*c1*X + 4*c3)*z + (c1^2 - 4*X - 4*c2) = 0 !!
    # THAT'S A QUADRATIC IN z!! Its discriminant in z MUST BE A SQUARE!!
    #   Disc_z(X) = (2*c1*X + 4*c3)^2 - 4*(X^2 - 4*c4)*(c1^2 - 4*X - 4*c2)
    #             = 16*X^3 + 16*c2*X^2 + 16*(c1*c3 - 4*c4)*X + 16*(c3^2 + c4*c1^2 - 4*c2*c4) !!
    # DIVIDE BY 16:
    #   V^2 = X^3 + c2*X^2 + (c1*c3 - 4*c4)*X + (c3^2 + c4*c1^2 - 4*c2*c4) !!
    X = sp.Symbol("X")
    disc_z = sp.expand((2*c1*X + 4*c3)**2 - 4*(X**2 - 4*c4)*(c1**2 - 4*X - 4*c2))
    rhs = sp.expand(disc_z / 16)
    p = sp.Poly(rhs, X)
    assert p.degree() == 3 and p.LC() == 1
    _, a2, a4, a6 = [int(cc) for cc in p.all_coeffs()]
    print(f"\n=== QUARTIC {name}: Y^2 = {Q} ===")
    print(f"  Exact Weierstrass: V^2 = X^3 + ({a2})*X^2 + ({a4})*X + ({a6})")
    print(f"  Factored RHS: {sp.factor(rhs)}")
    b2, b4, b6 = 4*a2, 2*a4, 4*a6
    c4_w = b2**2 - 24*b4
    c6_w = -b2**3 + 36*b2*b4 - 216*b6
    Delta = (c4_w**3 - c6_w**2) // 1728
    print(f"  Delta = {Delta} = {sp.factorint(abs(Delta))}")
    check_analytic_rank_hint(a2, a4, a6, Delta, name)


if __name__ == "__main__":
    z = sp.Symbol("z")
    cubics = [
        ("C1: rel(1,-1,-2)", z**3 - 5*z**2 + 11*z + 1),
        ("C2: rel(1,2,-1)",  49*z**3 - 61*z**2 + 19*z + 1),
        ("C3: rel(2,1,1)",   25*z**3 - 61*z**2 + 43*z + 1),
    ]
    for name, Q in cubics:
        info_z = quartic_with_root_to_weierstrass(z * Q, z, sp.Rational(0), f"{name} TWIST z*Q(z)")
        check_analytic_rank_hint(*info_z[:4], f"{name} z*Q")
        info_z1 = quartic_with_root_to_weierstrass((z + 1) * Q, z, sp.Rational(-1), f"{name} TWIST (z+1)*Q(z)")
        check_analytic_rank_hint(*info_z1[:4], f"{name} (z+1)*Q")

    quartics = [
        ("Q1: rel(1,-2,-1)", (4, -35, 79, -9, 1)),
        ("Q2: rel(1,-1,-1)", (9, -68, 158, -20, 1)),
        ("Q3: rel(1,1,-2)",  (1, 36, -26, 4, 1)),
        ("Q4: rel(1,1,-1)",  (1, 100, -122, 36, 1)),
        ("Q5: rel(2,-1,-1)", (4, -27, 79, -17, 1)),
    ]
    for name, coeffs in quartics:
        quartic_with_y0_eq_1_to_weierstrass(*coeffs, name)
