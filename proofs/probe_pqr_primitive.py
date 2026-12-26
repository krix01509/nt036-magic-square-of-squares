#!/usr/bin/env python3
"""
Probe 2: Square-free omega(e) = 3 (e = p*q*r) ALL-4-PRIMITIVE case!
The 4 primitive differences are:
  s1 = sin(a + b + c)
  s2 = sin(a + b - c)
  s3 = sin(a - b + c)
  s4 = sin(-a + b + c)
where a, b, c are double rational angles (cos, sin in Q; 1 + tan^2(a/2) = sq, etc.).

By symmetry of (a, b, c) (permuting a,b,c and negating angles acts transitively on pairs!),
WLOG the two magic-square equations partition {s1, s2, s3, s4} into {s1, s2} and {s3, s4}:
  Either:
    (A) s1 + sg2*s2 = sg3*s3   AND   s1 - sg2*s2 = sg4*s4    ({s1, s2} = {X, Y})
  Or:
    (B) s3 + sg4*s4 = 2*s1     AND   s3 - sg4*s4 = 2*sg2*s2  ({s3, s4} = {X, Y}) -> wait:
        s3+s4 = 2*s1, s3-s4 = 2*s2 is IDENTICAL to (A) with {s3,s4} <-> {s1,s2} (which is just a -> -a, b -> -b, c -> c?
        Check: replacing (a, b, c) -> (a, b, -c) swaps s1 <-> s2 and s3 <-> s4;
               replacing (a, b, c) -> (-a, b, c) sends s1->-s4, s2->s3, s3->s2, s4->-s1 -> swaps {s1,s2} <-> {s3,s4}!!).
SO (A) ALONE (for all 8 sign triples (sg2, sg3, sg4) in {+1, -1}^3) COVERS 100% OF THE ALL-4-PRIMITIVE CASE FOR e = p*q*r!!

AND WATCH THIS MAGIC:
ALL FOUR s1, s2, s3, s4 ARE HOMOGENEOUS LINEAR IN (cos(c), sin(c))!!
  s1 =  sin(a+b)*cc + cos(a+b)*sc
  s2 =  sin(a+b)*cc - cos(a+b)*sc
  s3 =  sin(a-b)*cc + cos(a-b)*sc
  s4 = -sin(a-b)*cc + cos(a-b)*sc
SO THE 2x2 HOMOGENEOUS LINEAR SYSTEM IN (cc, sc) HAS A NONTRIVIAL SOLUTION (cc^2 + sc^2 = 1)
IF AND ONLY IF ITS 2x2 DETERMINANT VANISHES IDENTICALLY!!
THAT DETERMINANT IS A SINGLE EQUATION IN (a, b) ONLY!!
LET'S COMPUTE THAT 2x2 DETERMINANT FOR ALL 8 SIGN CHOICES RIGHT NOW!!
"""

from __future__ import annotations

import itertools
import sympy as sp


def analyze_pqr_all_primitive() -> None:
    u, v = sp.symbols("u v")
    # Parameterize A = a + b, B = a - b directly!
    # Wait: if a, b are rational angles, then A = a+b and B = a-b are ALSO rational angles!
    # Let ca = cos(A), sa = sin(A), cb = cos(B), sb = sin(B)!
    # Better: use half-angle tangents U = tan(A/2), V = tan(B/2) (both rational!).
    U, V = sp.symbols("U V")
    cA, sA = (1 - U**2) / (1 + U**2), 2 * U / (1 + U**2)
    cB, sB = (1 - V**2) / (1 + V**2), 2 * V / (1 + V**2)

    # Coefficients of (cos(c), sin(c)):
    # s1 =  sA*cc + cA*sc
    # s2 =  sA*cc - cA*sc
    # s3 =  sB*cc + cB*sc
    # s4 = -sB*cc + cB*sc
    C = [
        (sA,  cA),  # s1
        (sA, -cA),  # s2
        (sB,  cB),  # s3
        (-sB, cB),  # s4
    ]

    print("=== e = p*q*r ALL-4-PRIMITIVE: DETERMINANT CONDITION ON A = a+b, B = a-b ===")
    for sg2, sg3, sg4 in itertools.product([1, -1], repeat=3):
        # eq1: (s1 + sg2*s2) - sg3*s3 = 0
        # eq2: (s1 - sg2*s2) - sg4*s4 = 0
        m11 = sp.together(C[0][0] + sg2 * C[1][0] - sg3 * C[2][0])
        m12 = sp.together(C[0][1] + sg2 * C[1][1] - sg3 * C[2][1])
        m21 = sp.together(C[0][0] - sg2 * C[1][0] - sg4 * C[3][0])
        m22 = sp.together(C[0][1] - sg2 * C[1][1] - sg4 * C[3][1])
        det = sp.factor(sp.together(m11 * m22 - m12 * m21))
        # Also compute trig form using symbols
        a_sym, b_sym = sp.symbols("A B")
        sa_s, ca_s = sp.sin(a_sym), sp.cos(a_sym)
        sb_s, cb_s = sp.sin(b_sym), sp.cos(b_sym)
        Ct = [(sa_s, ca_s), (sa_s, -ca_s), (sb_s, cb_s), (-sb_s, cb_s)]
        t11 = Ct[0][0] + sg2 * Ct[1][0] - sg3 * Ct[2][0]
        t12 = Ct[0][1] + sg2 * Ct[1][1] - sg3 * Ct[2][1]
        t21 = Ct[0][0] - sg2 * Ct[1][0] - sg4 * Ct[3][0]
        t22 = Ct[0][1] - sg2 * Ct[1][1] - sg4 * Ct[3][1]
        det_trig = sp.trigsimp(t11 * t22 - t12 * t21)
        print(f"  signs=({sg2:2d},{sg3:2d},{sg4:2d}): det_trig = {det_trig}")
        num, _ = sp.fraction(det)
        print(f"                      num(U,V) = {sp.factor(num)}")


if __name__ == "__main__":
    analyze_pqr_all_primitive()
