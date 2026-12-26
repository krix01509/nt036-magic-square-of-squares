#!/usr/bin/env python3
"""
Probe 1: Exact symbolic analysis of e = p^2 * q^2 (the smallest remaining omega(e)=2 case
after our Conjugate-Triple Obstruction Theorem eliminated ALL e = p^a * q and all c=a or d=b!).

For e = p^2 * q^2 with c = 1, d = 1:
Let theta = 2*arg(pi^2) (so u = tan(theta/2) in Q, 1+u^2 = sq),
    phi   = 2*arg(rho^2) (so v = tan(phi/2) in Q, 1+v^2 = sq).
Wait: check angles carefully!
  pi^2 / p = e^{i * alpha_0}   (tan(alpha_0) = 2mn/(m^2-n^2), so sin(alpha_0), cos(alpha_0) in Q!)
  z_k has D_k / e^2 = |Im(z_k^2)| = |sin(2 * arg(z_k))|!
  For e = p^2 * q^2:
    z_1 = (pi^4 * rho^4) / (p^2 q^2)        => 2*arg(z_1) = 4*alpha_0 + 4*beta_0 = 2*A + 2*B
    z_2 = (pi^4 * rhobar^4) / (p^2 q^2)     => 2*arg(z_2) = 2*A - 2*B
    z_p = (p * pi^2 * rho^4) / (p^2 q^2)    => 2*arg(z_p) = A + 2*B   (symmetry B -> -B covers A - 2*B!)
    z_q = (q * pi^4 * rho^2) / (p^2 q^2)    => 2*arg(z_q) = 2*A + B   (OR 2*A - B! Must test BOTH signs!)
  where A = 2*alpha_0 = arg(pi^4), B = 2*beta_0 = arg(rho^4),
  so u = tan(A/2) = tan(alpha_0) in Q with 1+u^2 = sq,
  and v = tan(B/2) = tan(beta_0) in Q with 1+v^2 = sq!

Notice:
  f1 = sin(2A + 2B)
  f2 = sin(2A - 2B)
  f3 = sin(A + 2B)
  f4 = sin(2A + B)   [Branch +]  OR  sin(2A - B)  [Branch -]

WAIT A SECOND!! Look at the 3-term subset {f1, f2, f3}:
  f1 = sin(2A + 2B)
  f2 = sin(2A - 2B)
  f3 = sin(A + 2B)
ALL THREE ONLY DEPEND ON (A, 2B)!!
Let B2 = 2*B (so cos(B2), sin(B2) are rational AND 1 + tan^2(B2/2) = sq)!
Then f1, f2, f3 are ALL LINEAR in (cos(2B), sin(2B)) — NO! f1, f2, f3 have NO constant term,
so ANY 3-term linear relation c1*f1 + c2*f2 + c3*f3 = 0 immediately determines tan(2B) AS A RATIONAL FUNCTION OF A!!
WAIT A SECOND!! STOP AND READ THAT AGAIN!!
Let's check that!
  f1 = sin(2A)*cos(2B) + cos(2A)*sin(2B)
  f2 = sin(2A)*cos(2B) - cos(2A)*sin(2B)
  f3 = sin(A)*cos(2B)  + cos(A)*sin(2B)
Every 3-term relation c1*f1 + c2*f2 + c3*f3 = 0 is HOMOGENEOUS LINEAR IN (cos(2B), sin(2B))!!
  [(c1 + c2)*sin(2A) + c3*sin(A)] * cos(2B) + [(c1 - c2)*cos(2A) + c3*cos(A)] * sin(2B) = 0 !!
THEREFORE:
  tan(2B) = - [(c1 + c2)*sin(2A) + c3*sin(A)] / [(c1 - c2)*cos(2A) + c3*cos(A)] !!
AND SINCE B IS A RATIONAL ANGLE, tan(2B) MUST HAVE:
  1) 1 + tan^2(2B) = rational square  (so cos(2B), sin(2B) in Q!)
  2) AND EVEN STRONGER: 2B is a DOUBLE angle of B (with 1 + tan^2(B/2) = sq),
     AND f4 = sin(2A +- B) MUST ALSO SATISFY THE SECOND LINEAR EQUATION!!
WAIT A MINUTE!!
Let's check ALL 16 signed 3-term relations on {f1, f2, f3} = {sin(2A+2B), sin(2A-2B), sin(A+2B)}
AND check BOTH `1 + tan^2(2B) = sq` AND the full 2-equation system for (A, B) right now!!
"""

from __future__ import annotations

import itertools
import math
import sympy as sp


def probe_p2q2_and_general_ak() -> None:
    """
    Notice something INSANE!!
    In general e = p^a * q^b (ANY a >= 2, b >= 2, 1 <= k = a-c < a, 1 <= m = b-d < b):
    The three differences f1 = sin(a*A + b*B), f2 = sin(a*A - b*B), f3 = sin(k*A + b*B)
    ALWAYS have NO constant term in (cos(b*B), sin(b*B))!!
    SO ANY 3-term relation c1*f1 + c2*f2 + c3*f3 = 0 ALWAYS gives:
      tan(b*B) = - [(c1 + c2)*sin(a*A) + c3*sin(k*A)] / [(c1 - c2)*cos(a*A) + c3*cos(k*A)] !!
    Let's test e = p^2 * q^2 (a=2, k=1, b=2, m=+-1) completely right now!
    """
    u = sp.Symbol("u")
    # Parameterize A via u = tan(A/2):
    c1 = (1 - u**2) / (1 + u**2)
    s1 = (2 * u) / (1 + u**2)
    c2 = sp.together(c1**2 - s1**2)
    s2 = sp.together(2 * s1 * c1)

    # All 16 signed 3-term relations (c_1, c_2, c_3) on (f1, f2, f3)
    rels = [
        (1, -2, -1), (1, -2, 1), (1, -1, -2), (1, -1, -1),
        (1, -1, 1),  (1, -1, 2), (1, 1, -2),  (1, 1, -1),
        (1, 1, 1),   (1, 1, 2),  (1, 2, -1),  (1, 2, 1),
        (2, -1, -1), (2, -1, 1), (2, 1, -1),  (2, 1, 1),
    ]

    print("=== PROBE OF e = p^2 * q^2: 1 + tan^2(2B) = SQUARE FOR ALL 16 RELATIONS ===")
    for k1, k2, k3 in rels:
        num_t = sp.together(-((k1 + k2) * s2 + k3 * s1))
        den_t = sp.together((k1 - k2) * c2 + k3 * c1)
        if den_t == 0:
            print(f"  rel=({k1:2d},{k2:2d},{k3:2d}): den=0 (trivial)")
            continue
        tan2B = sp.factor(sp.together(num_t / den_t))
        sec2_2B = sp.factor(sp.together(1 + tan2B**2))
        num_s, den_s = sp.fraction(sec2_2B)
        # Extract square-free part of num_s * den_s
        sqf = sp.Integer(1)
        lc = int(sp.factor_list(num_s)[0]) * int(sp.factor_list(den_s)[0])
        lc_sqf = 1
        for pr, ex in sp.factorint(abs(lc)).items():
            if ex % 2 == 1:
                lc_sqf *= pr
        if lc < 0:
            lc_sqf = -lc_sqf
        sqf *= lc_sqf
        for ff, mm in sp.factor_list(num_s)[1]:
            if mm % 2 == 1:
                sqf *= ff
        for ff, mm in sp.factor_list(den_s)[1]:
            if mm % 2 == 1:
                sqf *= ff
        deg = sp.Poly(sqf, u).degree() if sqf.has(u) else 0
        print(f"  rel=({k1:2d},{k2:2d},{k3:2d}): deg(sqf(1+tan^2(2B)))={deg:2d} | sqf = {sp.factor(sqf)}")


if __name__ == "__main__":
    probe_p2q2_and_general_ak()
