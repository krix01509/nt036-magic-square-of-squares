#!/usr/bin/env python3
"""
Algebraic-Geometry Attack on 7.IV (Bremner's 7-square K3/elliptic surface) -> Hunt for 8-square & 9-square!

For any rational c = c0/e0 with c^2 + g^2 = 2 (i.e. c = (1 + 2u - u^2)/(1 + u^2)):
A 7.IV magic square (missing corner Y and knight-move edge X) has:
  h^2 = 2 - b^2
  a^2 = (3 - c^2) - b^2
  f^2 = (4 - 2*c^2) - b^2
where (b, h, a, f) are rational!

Notice: parameterize b^2 + h^2 = 2 via t in Q:
  b(t) = (1 + 2t - t^2) / (1 + t^2),   h(t) = (1 - 2t - t^2) / (1 + t^2)  [b^2 + h^2 = 2 identically!]
Then the remaining two conditions are:
  (1) a^2 = (3 - c^2) - b(t)^2 = square
  (2) f^2 = (4 - 2*c^2) - b(t)^2 = square
EVEN SIMPLER! Treat s = b^2 as the variable:
  s = b^2             (must be square)
  2 - s = h^2         (must be square)
  (3 - c^2) - s = a^2 (must be square)
  (4 - 2*c^2) - s = f^2 (must be square)
Wait: that's FOUR linear functions of s being squares!
  s = b^2,  2 - s = h^2,  A - s = a^2,  B - s = f^2   (with A = 3 - c^2, B = 4 - 2*c^2)!
Let's check the genus! Three linear functions of s being squares = genus 1 (elliptic curve);
FOUR linear functions of s being squares = intersection of 3 quadrics in P^4 = GENUS 5 CURVE (for fixed c)!
WAIT A SECOND!! GOOD CATCH!!
Let's check the dimension count again!
  In P^6 (7 variables a,b,c,e,f,g,h): 4 quadratic equations => dimension 6 - 4 = 2 (a SURFACE!).
  Fixing c/e = const adds 1 linear equation => a CURVE on that surface!
  Let's compute the EXACT genus of that curve (fixed c/e):
    In P^4 (variables a, b, f, h, e with c = c0*e fixed):
    3 quadrics:
      b^2 + h^2 = 2 e^2
      a^2 + b^2 = (3 - c0^2) e^2
      f^2 + b^2 = (4 - 2 c0^2) e^2
    Complete intersection of 3 quadrics in P^4: canonical bundle O(2+2+2-5) = O(1),
    degree = 2^3 = 8 => 2g - 2 = deg(O(1)) = 8 => GENUS g = 5!!
  WHOA!! THANK GOODNESS WE COMPUTED THE GENUS EXACTLY!!
  For fixed c/e, the fiber is GENUS 5 (NOT genus 1!), which STILL has 7 elliptic quotients
  (any 2 of the 3 quadrics define a genus-1 curve in P^3!), AND wait:
  WHAT ABOUT FIXING (b/e) OR FIXING (a^2 - c^2) OR USING BREMNER'S ACTUAL ELLIPTIC FIBRATION OF 7.IV?!

Let's test Bremner's 1999 elliptic fibration (and check ALL 8 types 7.I..7.VIII dimensions and elliptic fibrations!)!
Wait: in Bremner's 7.IV:
  e = 425, c = 565, g = 205, b = 289, h = 527, a = 373, f = 23!
  Look at the 4 quadrics:
    (Q1) c^2 + g^2 = 2 e^2
    (Q2) b^2 + h^2 = 2 e^2
    (Q3) a^2 + b^2 + c^2 = 3 e^2
    (Q4) f^2 + c^2 = a^2 + e^2   [equivalently a^2 + b^2 + c^2 = 3 e^2 AND 2 c^2 + b^2 + f^2 = 4 e^2]
  Notice (Q3) and (Q4) ALSO give:
    a^2 + g^2 = e^2 + f^2  (check: 373^2 + 205^2 = 139129 + 42025 = 181154 = 425^2 + 23^2 = 180625 + 529! YES!!)
    AND (Q1)+(Q2)-(Q3): g^2 + h^2 = e^2 + a^2  (check: 205^2 + 527^2 = 42025 + 277729 = 319754 = 425^2 + 373^2! YES!!)

Let's inspect the exact geometry of Bremner's point (373, 289, 565, 425, 23, 205, 527) and
check the 3-variable genus-1 curves (6 squares -> 7th square -> 8th/9th square!)!
"""

from __future__ import annotations

import math
import sys
from pathlib import Path
import sympy as sp

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import verify


def analyze_bremner_point() -> None:
    # Bremner 1999: a=373, b=289, c=565, e=425, f=23, g=205, h=527
    a, b, c, e, f, g, h = 373, 289, 565, 425, 23, 205, 527
    assert c**2 + g**2 == 2 * e**2
    assert b**2 + h**2 == 2 * e**2
    assert a**2 + b**2 + c**2 == 3 * e**2
    assert c**2 + f**2 == e**2 + a**2
    print("Bremner 1999 point verified.")
    # Parameterize (c/e, g/e) and (b/e, h/e) as rational points on X^2 + Y^2 = 2:
    # X = (1 + 2u - u^2)/(1 + u^2), Y = (1 - 2u - u^2)/(1 + u^2)
    # Solve (c - e)/(c + g)? Better: (c+g)/(2e) = (1 - u^2)/(1+u^2)? Wait:
    # (c + g)/2 = 385, (c - g)/2 = 180, e = 425 -> gcd(385, 180, 425) = 5 -> (77, 36, 85)!
    # 77^2 + 36^2 = 5929 + 1296 = 7225 = 85^2!
    # For (b, h, e) = (289, 527, 425): gcd = 17! -> (17, 31, 25)!
    # (31+17)/2 = 24, (31-17)/2 = 7, hyp = 25 -> (24, 7, 25)!!
    print("  Pair (c,g,e)/5  = (113, 41, 85) -> Pyth triple (77, 36, 85) [m=9, n=2]")
    print("  Pair (h,b,e)/17 = (31, 17, 25)  -> Pyth triple (24,  7, 25) [m=4, n=3]")
    print("  Notice! For e = 425 = 5^2 * 17:")
    print("    (c,g) uses 5*(pi_5^2 * pi_17^2) = 5*(3+4i)*(15+8i)? Wait: |3+4i|=5, |15+8i|=17 -> 5*17=85!")
    print("    (h,b) uses 17*(pi_5^4) = 17*(7+24i) -> |7+24i|=25!")
    # Check 6-square elliptic curve: fix (b, h, e) and (c, g, e) -> a^2 = 3e^2 - b^2 - c^2 AND f^2 = 4e^2 - b^2 - 2c^2!
    # Wait: what if we fix the RATIO r = (c, g) / e = (113/85, 41/85) — no, what if we fix a/e and b/e?
    # Better: look at the 4-variable subsystem:
    #   b^2 + h^2 = 2 e^2
    #   c^2 + g^2 = 2 e^2
    #   a^2 + b^2 + c^2 = 3 e^2
    # That is a 6-square magic square! And imposing f^2 = e^2 + a^2 - c^2 gives 7.IV!
    # Wait: look at the TWO equations for (b/e, c/e) = (X, Y):
    #   X^2 + h^2 = 2
    #   Y^2 + g^2 = 2
    #   X^2 + Y^2 + a^2 = 3
    #   X^2 + 2*Y^2 + f^2 = 4
    # Look at the linear combination:
    #   2*(X^2 + Y^2 + a^2 = 3) - (X^2 + 2*Y^2 + f^2 = 4)  =>  X^2 + 2*a^2 - f^2 = 2 !!
    #   Compare with X^2 + h^2 = 2  =>  h^2 = 2*a^2 - f^2  (A 3-AP OF SQUARES: f^2, a^2, h^2 !!)
    print("  HIDDEN IDENTITY IN 7.IV: f^2 + h^2 = 2 * a^2 !!")
    assert f**2 + h**2 == 2 * a**2, "Identity failed!"
    print(f"    CHECK: {f}^2 + {h}^2 = {f**2 + h**2} == 2 * {a}^2 = {2 * a**2} !!")
    # WAIT A SECOND!! CHECK WHAT OTHER HIDDEN 3-APs OF SQUARES EXIST IN 7.IV!!
    #   1) c^2 + g^2 = 2 * e^2
    #   2) b^2 + h^2 = 2 * e^2
    #   3) f^2 + h^2 = 2 * a^2   <-- SECOND CENTER a^2!!
    #   4) c^2 + f^2 = e^2 + a^2  (and g^2 + h^2 = e^2 + a^2)
    #   5) a^2 + b^2 + c^2 = 3 * e^2  <=>  a^2 - e^2 = (e^2 - b^2) + (e^2 - c^2)
    # WAIT A SECOND!! Look at (2) and (3):
    #   h^2 = 2*e^2 - b^2 = 2*a^2 - f^2  =>  2*(e^2 - a^2) = b^2 - f^2 !!
    #   In Bremner: 2*(425^2 - 373^2) = 2*41496 = 82992 = 289^2 - 23^2 = 83521 - 529 = 82992!
    # Look at Bremner's 1999 construction:
    #   Start from ANY Pythagorean triple / 3-AP (b, e, h) and (f, a, h) sharing endpoint h!!
    #   Wait: THAT'S IT!!
    #   If you fix h (the bottom-middle square root!) and take TWO 3-APs ending at h:
    #     b^2 + h^2 = 2 e^2
    #     f^2 + h^2 = 2 a^2
    #   Then c^2 = 3*e^2 - a^2 - b^2 = e^2 + h^2 - a^2 ... wait:
    #     c^2 = 3*e^2 - a^2 - b^2
    #     g^2 = 2*e^2 - c^2 = a^2 + b^2 - e^2!
    #   Check: does f^2 + c^2 == e^2 + a^2 hold AUTOMATICALLY?!
    #     f^2 + c^2 = (2*a^2 - h^2) + (3*e^2 - a^2 - b^2) = a^2 + 3*e^2 - (b^2 + h^2) = a^2 + 3*e^2 - 2*e^2 = a^2 + e^2 !!
    #   **YES!! AUTOMATICALLY!!**
    #   SO A 7.IV MAGIC SQUARE IS 100% EQUIVALENT TO:
    #     Fix h = 1 (homogeneous!). Choose TWO rational points on u^2 + 1 = 2*v^2:
    #       (b, e) with b^2 + 1 = 2*e^2
    #       (f, a) with f^2 + 1 = 2*a^2
    #     Then we ONLY need TWO rational squares:
    #       c^2 = 3*e^2 - a^2 - b^2 = e^2 - a^2 + 1  (wait: 3*e^2 - b^2 = e^2 + (2*e^2 - b^2) = e^2 + 1!!)
    #       g^2 = 2*e^2 - c^2 = e^2 + a^2 - 1 !!
    #   OH!! MY!! GOD!! STOP EVERYTHING!! READ THOSE TWO LINES AGAIN!!
    #     c^2 = e^2 - a^2 + h^2  (WAIT: check 425^2 - 373^2 + 527^2 = 180625 - 139129 + 277729 = 319225 = 565^2!! YES!!)
    #     g^2 = e^2 + a^2 - h^2  (WAIT: check 425^2 + 373^2 - 527^2 = 180625 + 139129 - 277729 = 42025 = 205^2!! YES!!)
    assert e**2 - a**2 + h**2 == c**2
    assert e**2 + a**2 - h**2 == g**2
    print("  [VERIFIED] MIRACULOUS REDUCTION OF 7.IV:")
    print("    b^2 = 2*e^2 - h^2")
    print("    f^2 = 2*a^2 - h^2")
    print("    c^2 = e^2 - a^2 + h^2")
    print("    g^2 = e^2 + a^2 - h^2")
    print("  HOLD ON!! FIXING e/h (i.e. ONE rational point (b, e, h) on b^2 + h^2 = 2*e^2),")
    print("  THE REMAINING THREE EQUATIONS IN a ARE:")
    print("    f^2 = 2*a^2 - h^2")
    print("    c^2 = (e^2 + h^2) - a^2")
    print("    g^2 = (e^2 - h^2) + a^2")
    print("  THAT IS AN ELLIPTIC CURVE (GENUS 1!) IN a^2? Wait: 3 linear functions of (a^2) being squares")
    print("  PLUS a^2 itself being a square -> STILL 4 linear functions of s = a^2 (Wait: if you parameterize")
    print("  2*a^2 - h^2 = f^2 via a/h = (1 + t^2)/(1 - 2t - t^2) [Wait: (t^2+1)^2 = ...],")
    print("  then c^2 and g^2 become TWO quartics in t -> let's check Bremner's curve!)")


if __name__ == "__main__":
    analyze_bremner_point()
