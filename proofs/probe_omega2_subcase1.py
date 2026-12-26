#!/usr/bin/env python3
"""
Test Subcase 1a and Subcase 1b of GENERAL omega(e) = 2 (e = p^a * q^b for ALL a, b >= 1)!!

Recall: For ANY e = p^a * q^b (omega(e) = 2), let:
  sin(alpha) = 2*|U*V| / p^(2a),   cos(alpha) = |U^2 - V^2| / p^(2a)
  sin(beta)  = 2*|R*S| / q^(2b),   cos(beta)  = |R^2 - S^2| / q^(2b)
  (where alpha, beta in (0, pi/2) are DOUBLE rational angles!).
The TWO primitive differences (coprime to p*q) are:
  D1 / e^2 = sin(alpha + beta)  = sin(alpha)*cos(beta) + cos(alpha)*sin(beta)
  D2 / e^2 = |sin(alpha - beta)| = |sin(alpha)*cos(beta) - cos(alpha)*sin(beta)|

In Case 1 ({D1, D2} = {x, y} OR {D1, D2} = {x+y, |x-y|}):
  - Subcase 1a ({D1, D2} = {x, y}):
      D_p / e^2 = 2 * sin(alpha) * cos(beta)   AND   D_q / e^2 = 2 * cos(alpha) * sin(beta)
  - Subcase 1b ({D1, D2} = {x+y, |x-y|}):
      D_p / e^2 = sin(alpha) * cos(beta)       AND   D_q / e^2 = cos(alpha) * sin(beta)

WAIT A SECOND!! Look at Subcase 1a AND Subcase 1b:
  Each of D_p/e^2 and D_q/e^2 MUST be a 3-AP-of-squares difference!
  That means:
    (Subcase 1a) ALL FOUR of:
      1 + 2*sin(a)*cos(b),  1 - 2*sin(a)*cos(b),  1 + 2*cos(a)*sin(b),  1 - 2*cos(a)*sin(b)
      MUST BE RATIONAL SQUARES!!
    (Subcase 1b) ALL FOUR of:
      1 + sin(a)*cos(b),    1 - sin(a)*cos(b),    1 + cos(a)*sin(b),    1 - cos(a)*sin(b)
      MUST BE RATIONAL SQUARES!!

WAIT A SECOND!! STOP AND CHECK WHAT SUBCASE 1a AND 1b ACTUALLY ARE!!
  Look at Subcase 1a:
    x = sin(a+b), y = sin(a-b), x+y = 2*sin(a)*cos(b), x-y = 2*cos(a)*sin(b)!
    THAT IS JUST A GENERAL 3x3 MAGIC SQUARE OF SQUARES!!
    Because for ANY two angles (theta1, theta2) of (x, y), you can ALWAYS write
      theta1 = alpha + beta, theta2 = alpha - beta  with alpha = (theta1+theta2)/2, beta = (theta1-theta2)/2!!
    EXCEPT HERE, alpha AND beta ARE THEMSELVES DOUBLE RATIONAL ANGLES (sin(a), cos(a), sin(b), cos(b) in Q
    with 1 +- sin(a) = sq AND 1 +- sin(b) = sq)!!
    WAIT A SECOND!!
    LOOK AT THAT EXTRA CONDITION:
      For a GENERAL 3x3 magic square of squares, alpha = (theta1+theta2)/2 and beta = (theta1-theta2)/2
      are ONLY half-angles (so sin(a), cos(a) are NOT necessarily rational — they live in Q(sqrt(d))!).
      FOR omega(e) = 2 (Case 1), BOTH alpha AND beta ARE RATIONAL DOUBLE ANGLES!!
      Even stronger: let's check if ANY rational double angles (a, b) satisfy Subcase 1a or Subcase 1b
      by testing ALL pairs of small Pythagorean triples (p1, q1, r1), (p2, q2, r2) with r1, r2 <= 5000!
"""

from __future__ import annotations

import math


def gen_prim_pyth(max_hyp: int) -> list[tuple[int, int, int]]:
    """Return primitive Pythagorean triples (a, b, c) with a^2 + b^2 = c^2, c <= max_hyp."""
    res = []
    m_lim = math.isqrt(max_hyp)
    for m in range(2, m_lim + 1):
        for n in range(1, m):
            if ((m - n) & 1) == 0 or math.gcd(m, n) != 1:
                continue
            c = m * m + n * n
            if c > max_hyp:
                break
            a = m * m - n * n
            b = 2 * m * n
            res.append((a, b, c))
    return res


def test_subcases_1a_1b(max_hyp: int = 1500) -> None:
    triples = gen_prim_pyth(max_hyp)
    print(f"Generated {len(triples)} primitive Pythagorean triples (hyp <= {max_hyp})")
    # Remember: for double rational angle alpha = 2*arg(pi^{2a}) = arg((u+iv)^2) where u^2+v^2 = p^{2a}:
    #   cos(alpha) = |u^2 - v^2| / c^2? Wait: u+iv = (m+in)^2 => u = m^2-n^2, v = 2mn, c = m^2+n^2 (odd)!
    #   Wait: p_k^2 + q_k^2 = c^2 => P = a, Q = b, hyp = c => sin(alpha) = 2*a*b/c^2, cos(alpha) = |a^2-b^2|/c^2!
    #   Let's check BOTH single-angle (sin=b/c, cos=a/c) AND double-angle (sin=2ab/c^2, cos=|a^2-b^2|/c^2)!
    #   Even single-angle is MORE general (if single-angle has 0 hits, double-angle has 0 hits too!).

    # Single-angle test: sin(a) = s1/r1, cos(a) = c1/r1 (allowing swap a<->b!)
    angles = []
    for a, b, c in triples:
        angles.append((a, b, c))  # (cos, sin, hyp)
        angles.append((b, a, c))
    print(f"Testing {len(angles)} rational angles ({len(angles)*(len(angles)-1)//2} pairs) for Subcase 1a & 1b...")

    hits_1a = []
    hits_1b = []
    n = len(angles)
    for i in range(n):
        c1, s1, r1 = angles[i]
        for j in range(i + 1, n):
            c2, s2, r2 = angles[j]
            R = r1 * r2
            # Subcase 1b: num1 = s1*c2, num2 = c1*s2; need R +- num1 = sq AND R +- num2 = sq?
            # Wait: check! 1 +- (num1 / R) = (R +- num1) / R is a rational square iff R*(R +- num1) = sq!
            # Wait: R*(R+num1) = sq AND R*(R-num1) = sq => (R+num1)*(R-num1) = R^2 - num1^2 = sq!!
            # Check R^2 - num1^2 = sq FIRST (fast filter)!
            R2 = R * R
            v1 = s1 * c2
            v2 = c1 * s2

            # Subcase 1b:
            t1 = R2 - v1 * v1
            rt1 = math.isqrt(t1)
            if rt1 * rt1 == t1:
                t2 = R2 - v2 * v2
                rt2 = math.isqrt(t2)
                if rt2 * rt2 == t2:
                    hits_1b.append(((c1, s1, r1), (c2, s2, r2)))

            # Subcase 1a: 2*v1, 2*v2
            if 2 * v1 < R and 2 * v2 < R:
                u1 = R2 - 4 * v1 * v1
                ru1 = math.isqrt(u1)
                if ru1 * ru1 == u1:
                    u2 = R2 - 4 * v2 * v2
                    ru2 = math.isqrt(u2)
                    if ru2 * ru2 == u2:
                        hits_1a.append(((c1, s1, r1), (c2, s2, r2)))

    print(f"Subcase 1a hits (R^2 - 4*v1^2 = sq AND R^2 - 4*v2^2 = sq): {len(hits_1a)}")
    for h in hits_1a[:10]:
        print("  1a:", h)
    print(f"Subcase 1b hits (R^2 - v1^2 = sq AND R^2 - v2^2 = sq):     {len(hits_1b)}")
    for h in hits_1b[:10]:
        print("  1b:", h)


if __name__ == "__main__":
    test_subcases_1a_1b(400)
