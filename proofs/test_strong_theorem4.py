#!/usr/bin/env python3
"""
Test the STRONG FORM of Theorem 4 (Multiplicative-Quadruple Obstruction for ALL omega(e)!!):
Can ANY primitive 3x3 magic square of 9 distinct positive rational squares have its 4 unit-circle
Gaussian parameters z_1, z_2, z_3, z_4 in S^1(Q) satisfy:
    z_1 * z_2 = z_3 * z_4   (up to conjugation and +-1, +-i)?!

Equivalently, setting A = arg(z_1*z_2), B = arg(z_1*conj(z_2)), C = arg(z_3*conj(z_4))
(ALL THREE are rational angles: cos, sin in Q, so tan(half-angle) in Q!):
    s1 = sin(A + B)
    s2 = sin(A - B)
    s3 = sin(A + C)
    s4 = sin(A - C)
Notice ALL FOUR are homogeneous linear in (cos(A), sin(A))!!
  s1 = sin(B)*cA + cos(B)*sA
  s2 = -sin(B)*cA + cos(B)*sA
  s3 = sin(C)*cA + cos(C)*sA
  s4 = -sin(C)*cA + cos(C)*sA

Let's check ALL 6 ordered partitions * 8 sign choices = 48 systems (covering BOTH Partition P1
and Partition P2 with ZERO symmetry assumptions!!)!
"""

from __future__ import annotations

import itertools
import sympy as sp


def test_strong_theorem4() -> None:
    u, v = sp.symbols("u v")  # u = tan(B/2), v = tan(C/2) in Q \ {0, +-1}
    cB, sB = (1 - u**2) / (1 + u**2), 2 * u / (1 + u**2)
    cC, sC = (1 - v**2) / (1 + v**2), 2 * v / (1 + v**2)

    B_sym, C_sym = sp.symbols("B C")
    # Coeffs of (cA, sA) in [s1, s2, s3, s4]:
    C_uv = [(sB, cB), (-sB, cB), (sC, cC), (-sC, cC)]
    C_tr = [
        (sp.sin(B_sym), sp.cos(B_sym)),
        (-sp.sin(B_sym), sp.cos(B_sym)),
        (sp.sin(C_sym), sp.cos(C_sym)),
        (-sp.sin(C_sym), sp.cos(C_sym)),
    ]

    partitions = [
        ("P1a: {1,2}={X,Y}",   (0, 1), (2, 3)),
        ("P1b: {3,4}={X,Y}",   (2, 3), (0, 1)),
        ("P2a: {1,3}={X,Y}",   (0, 2), (1, 3)),
        ("P2b: {2,4}={X,Y}",   (1, 3), (0, 2)),
        ("P2c: {1,4}={X,Y}",   (0, 3), (1, 2)),
        ("P2d: {2,3}={X,Y}",   (1, 2), (0, 3)),
    ]

    for pname, (i, j), (k, l) in partitions:
        print(f"\n=== {pname} ===")
        seen = {}
        for sg_j, sg_k, sg_l in itertools.product([1, -1], repeat=3):
            t11 = C_tr[i][0] + sg_j * C_tr[j][0] - sg_k * C_tr[k][0]
            t12 = C_tr[i][1] + sg_j * C_tr[j][1] - sg_k * C_tr[k][1]
            t21 = C_tr[i][0] - sg_j * C_tr[j][0] - sg_l * C_tr[l][0]
            t22 = C_tr[i][1] - sg_j * C_tr[j][1] - sg_l * C_tr[l][1]
            det_tr = sp.trigsimp(t11 * t22 - t12 * t21)

            m11 = C_uv[i][0] + sg_j * C_uv[j][0] - sg_k * C_uv[k][0]
            m12 = C_uv[i][1] + sg_j * C_uv[j][1] - sg_k * C_uv[k][1]
            m21 = C_uv[i][0] - sg_j * C_uv[j][0] - sg_l * C_uv[l][0]
            m22 = C_uv[i][1] - sg_j * C_uv[j][1] - sg_l * C_uv[l][1]
            det_uv = sp.together(m11 * m22 - m12 * m21)
            num, _ = sp.fraction(det_uv)
            if num == 0:
                print(f"  [ZERO DET!] sgs={(sg_j, sg_k, sg_l)}")
                continue
            facs = [f for f, _ in sp.factor_list(num)[1]
                    if f not in (u, v, u - 1, u + 1, v - 1, v + 1, u**2 + 1, v**2 + 1)]
            key = str(facs)
            if key not in seen:
                seen[key] = (det_tr, facs, (sg_j, sg_k, sg_l))
        for _, (det_tr, facs, sgs) in seen.items():
            degs = [(sp.Poly(f, u).degree(), sp.Poly(f, v).degree()) for f in facs]
            print(f"  sgs={sgs}: det_trig = {det_tr}")
            print(f"    nontriv factors {degs}: {facs}")
            # If any factor is degree 2 in u or v, compute discriminant!
            for f in facs:
                pu, pv = sp.Poly(f, u), sp.Poly(f, v)
                if pv.degree() == 2:
                    print(f"      disc_v(u) = {sp.factor(pv.discriminant())}")
                elif pu.degree() == 2:
                    print(f"      disc_u(v) = {sp.factor(pu.discriminant())}")


if __name__ == "__main__":
    test_strong_theorem4()
