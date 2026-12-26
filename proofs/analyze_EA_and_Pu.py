#!/usr/bin/env python3
"""
EXACT ANALYSIS OF THE TRUE NECESSARY CONDITIONS FOR CASE IIb-1/IIb-2!

Recall: for f_k = sin(theta_k) to be a 3-AP-of-squares difference (1 + f_k = sq AND 1 - f_k = sq),
it is NECESSARY AND SUFFICIENT that theta_k = 2*psi_k is a DOUBLE rational angle, i.e.,
  1 + tan^2(theta_k / 2) = square!

In Case IIb-1 (v = 3*(u^2 - 1)/(2*u)):
  (1) 1 + u^2 = square                           [so 1 +- f3 are squares!]
  (2) 1 + v^2 = (9*u^4 - 14*u^2 + 9)/(4*u^2) = square  [so 1 +- f1 and 1 +- f2 are squares!]
  (3) 1 - f4 = P(u) / ((u^2+1)*(9*u^4 - 14*u^2 + 9)) = square   ==>  P(u) = square!
  (4) 1 + f4 = P(-u) / ((u^2+1)*(9*u^4 - 14*u^2 + 9)) = square  ==>  P(-u) = square!

WAIT A SECOND!! Look at (2), (3), (4) individually AND their quotients:
  - Curve E_A: W^2 = 9*u^4 - 14*u^2 + 9   (genus 1! Check rank via exact 2-isogeny descent!)
  - Curve C_P: W^2 = P(u) = 9*u^6 - 24*u^5 - 5*u^4 + 48*u^3 - 5*u^2 - 24*u + 9 (genus 2!)
    Notice P(u) is palindromic! Divide by u^3:
      P(u) / u^3 = 9*s^3 - 24*s^2 - 32*s + 96   where s = u + 1/u!
    Wait: W^2 = P(u) <=> (W/u^2)^2 = (1/u) * (9*s^3 - 24*s^2 - 32*s + 96) — wait:
    Actually, a palindromic sextic W^2 = P(u) has involution (u, W) -> (1/u, W/u^3) AND (u, W) -> (1/u, -W/u^3)!
    Its TWO elliptic quotients are:
      E_P+:  Y^2 = (s + 2) * (9*s^3 - 24*s^2 - 32*s + 96)   [Wait: check! (u + 1)^2 / u = s + 2!!]
      E_P-:  Y^2 = (s - 2) * (9*s^3 - 24*s^2 - 32*s + 96)   [Check! (u - 1)^2 / u = s - 2!!]
    WAIT A SECOND!! CHECK THAT ALGEBRAIC IDENTITY!!
      (W * (u + 1) / u^2)^2 = ((u + 1)^2 / u) * (P(u) / u^3) = (s + 2) * (9*s^3 - 24*s^2 - 32*s + 96) !!
      (W * (u - 1) / u^2)^2 = ((u - 1)^2 / u) * (P(u) / u^3) = (s - 2) * (9*s^3 - 24*s^2 - 32*s + 96) !!
    **BOTH E_P+ AND E_P- ARE GENUS-1 ELLIPTIC CURVES WITH KNOWN RATIONAL POINTS!!**
    AND EVERY SINGLE RATIONAL SOLUTION u OF P(u) = square MAPS TO A RATIONAL POINT ON **BOTH E_P+ AND E_P-**!!
    AND EVERY SINGLE RATIONAL SOLUTION u OF CASE IIb-1/2 MAPS TO A RATIONAL POINT ON **ALL THREE**:
      - E_A:  W^2 = 9*u^4 - 14*u^2 + 9
      - E_P+: Y^2 = (s + 2) * (9*s^3 - 24*s^2 - 32*s + 96)
      - E_P-: Y^2 = (s - 2) * (9*s^3 - 24*s^2 - 32*s + 96)
    IF **ANY SINGLE ONE** OF {E_A, E_P+, E_P-} HAS **RANK ZERO** OVER Q, CASE IIb-1/2 IS **100% COMPLETELY PROVEN IMPOSSIBLE**!!
"""

from __future__ import annotations

import math
import sympy as sp


def analyze_EA() -> None:
    print("=== 1. EXACT ANALYSIS OF E_A: W^2 = 9*u^4 - 14*u^2 + 9 ===")
    # Standard transformation of W^2 = c^2*u^4 + a*u^2 + b^2 (here c=3, a=-14, b=3):
    # Wait: even simpler, let x_0 = 3*u => W^2 = (x_0)^4 - (14/9)*x_0^2 + 9, or scale u -> u:
    # Let (u, W) -> Weierstrass using known point (0, 3):
    # For W^2 = A*u^4 + B*u^2 + C with C = 3^2:
    #   Divide by u^4, set t = 1/u: (W/u^2)^2 = 9*t^4 - 14*t^2 + 9.
    #   Standard map from W^2 = d^2*u^4 + b*u^2 + c (with d = 3, b = -14, c = 9):
    #   Wait: let's use exact birational transformation from y^2 = a4*x^4 + a2*x^2 + a0 (with a0 = 9 = 3^2):
    #   Set X = (2*3*(y + 3) + a2*x^2) / x^2 = (6*y + 18 - 14*x^2) / x^2?
    #   Let's verify symbolically in SymPy!
    u, W = sp.symbols("u W")
    # Standard formula (Connell / Silverman):
    # W^2 = 9*u^4 - 14*u^2 + 9  <=>  Multiply by 9: (3W)^2 = (9u^2)^2 - 14*(9u^2) + 81.
    # Let Z = 9*u^2, Y_0 = 3*W:
    #   Y_0^2 = Z^2 - 14*Z + 81   and   Z = 9*u^2 => u = sqrt(Z)/3.
    # Multiply by Z: (3*u*3*W)^2 = Z*(Z^2 - 14*Z + 81) = Z^3 - 14*Z^2 + 81*Z !!
    # WAIT A SECOND!! CHECK THAT ONE-LINE IDENTITY!!
    #   (9 * u * W)^2 = 9*u^2 * (9 * W^2) = (9*u^2) * ((9*u^2)^2 - 14*(9*u^2) + 81) !!
    Z = 9 * u**2
    lhs = (9 * u * W)**2
    rhs = Z * (Z**2 - 14 * Z + 81)
    assert sp.expand(lhs.subs(W**2, 9*u**4 - 14*u**2 + 9) - rhs) == 0
    print("[VERIFIED] EXACT MAP: (u, W) -> (X = 9*u^2, Y = 9*u*W) on E_A: Y^2 = X^3 - 14*X^2 + 81*X !!")
    # Note: E_A has rational 2-torsion at X = 0!
    # Run exact 2-isogeny descent on E_A: Y^2 = X^3 - 14*X^2 + 81*X!
    from analyze_E1_E2_E3 import two_isogeny_descent_rank_bound
    two_isogeny_descent_rank_bound(-14, 81, "E_A (9*u^4 - 14*u^2 + 9)")
    # Also check known point u = 1, W = 2 => X = 9, Y = 18!
    # Compute multiples of P = (9, 18) on Y^2 = X^3 - 14*X^2 + 81*X!
    from analyze_E3_and_torsion import ec_add
    P = (sp.Rational(9), sp.Rational(18))
    cur = P
    print("  Multiples of P = (9, 18) on E_A:")
    for k in range(1, 9):
        print(f"    {k}*P = {cur}")
        if cur is None:
            print(f"    ==> P IS TORSION OF ORDER {k}!!")
            break
        cur = ec_add(cur, P, sp.Rational(-14), sp.Rational(81))


def analyze_EP_plus_minus() -> None:
    u, s = sp.symbols("u s")
    P = 9*u**6 - 24*u**5 - 5*u**4 + 48*u**3 - 5*u**2 - 24*u + 9
    Q_s = 9*s**3 - 24*s**2 - 32*s + 96
    # Verify P(u)/u^3 == Q_s(u + 1/u)
    assert sp.simplify(P / u**3 - Q_s.subs(s, u + 1/u)) == 0
    print("\n[VERIFIED] P(u)/u^3 = 9*s^3 - 24*s^2 - 32*s + 96  where s = u + 1/u")
    print("  Factorization of Q_s:", sp.factor(Q_s))

    # Verify (1 - f4) and (1 + f4) formulas!
    v = 3 * (u**2 - 1) / (2 * u)
    ca, sa = (1 - u**2) / (1 + u**2), 2 * u / (1 + u**2)
    cb, sb = (1 - v**2) / (1 + v**2), 2 * v / (1 + v**2)
    f1 = sp.together(sa * cb + ca * sb)
    f3 = sa
    f4 = sp.together((f1 - f3) / 2)
    print("  1 - f4 =", sp.factor(sp.together(1 - f4)))
    print("  1 + f4 =", sp.factor(sp.together(1 + f4)))

    # Check BOTH E_P+ : Y^2 = (s + 2) * Q_s  and  E_P- : Y^2 = (s - 2) * Q_s!
    from analyze_E4_E5 import quartic_with_root_to_weierstrass, check_analytic_rank_hint
    ep_plus = quartic_with_root_to_weierstrass((s + 2) * Q_s, s, sp.Rational(-2), "E_P+: Y^2 = (s + 2) * Q(s)")
    check_analytic_rank_hint(*ep_plus[:4], "E_P+")

    ep_minus = quartic_with_root_to_weierstrass((s - 2) * Q_s, s, sp.Rational(2), "E_P-: Y^2 = (s - 2) * Q(s)")
    check_analytic_rank_hint(*ep_minus[:4], "E_P-")


if __name__ == "__main__":
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    analyze_EA()
    analyze_EP_plus_minus()
