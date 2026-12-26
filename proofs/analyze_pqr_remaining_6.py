#!/usr/bin/env python3
"""
Exact 2x2 determinant elimination on Orbits 4, 5, 6, 7 of square-free e = p*q*r
(all 4 have a zero-free coordinate, so all 4 sines are homogeneous linear in (cos t, sin t)!!).

Also inspect the exact structure of Orbits 3 and 9 (zeros = [1, 1, 1]).
"""

from __future__ import annotations

import itertools
import sympy as sp


def analyze_homogeneous_orbit(name: str, quad: tuple[tuple[int, int, int], ...], elim_coord: int) -> None:
    """
    All 4 vectors in quad have |v[elim_coord]| == 1!
    Normalize each vector's global sign so v[elim_coord] == +1 (valid since |sin(-theta)| = |sin(theta)|).
    Then each vector has angle alpha_k + theta, where alpha_k depends ONLY on the other 2 coordinates!
    Wait:
      sin(alpha_k + theta) = sin(alpha_k)*cos(theta) + cos(alpha_k)*sin(theta) !
    Let the other 2 coordinates be angles a, b with u = tan(a/2), v = tan(b/2).
    For EVERY partition of {0,1,2,3} into ((i,j), (k,l)) (6 ordered partitions)
    and EVERY sign triple (sg_j, sg_k, sg_l) in {+1, -1}^3 (8 signs):
      eq1: (s_i + sg_j*s_j) - sg_k*s_k = 0
      eq2: (s_i - sg_j*s_j) - sg_l*s_l = 0
    is a 2x2 homogeneous linear system in (cos(theta), sin(theta))!
    Its determinant MUST VANISH for a nontrivial (cos(theta), sin(theta)) to exist!
    """
    print(f"\n=== {name}: {quad} (eliminating coord {elim_coord}) ===")
    other_coords = [c for c in range(3) if c != elim_coord]
    # Normalize so v[elim_coord] == +1
    alphas = []
    for vec in quad:
        s = vec[elim_coord]
        assert s in (1, -1)
        alphas.append((s * vec[other_coords[0]], s * vec[other_coords[1]]))
    print("  Normalized (a, b) angles for +theta:", alphas)

    a, b = sp.symbols("a b")
    # Also rational half-angle u = tan(a/2), v = tan(b/2)
    u, v = sp.symbols("u v")
    ca, sa = (1 - u**2) / (1 + u**2), 2 * u / (1 + u**2)
    cb, sb = (1 - v**2) / (1 + v**2), 2 * v / (1 + v**2)

    def trig_pair(ca_coeff: int, cb_coeff: int):
        # Compute (sin(ca_coeff*a + cb_coeff*b), cos(ca_coeff*a + cb_coeff*b))
        # Using rational (u, v) AND symbolic (a, b)
        sa1 = ca_coeff * sa
        ca1 = ca if ca_coeff != 0 else sp.Integer(1)
        sb1 = cb_coeff * sb
        cb1 = cb if cb_coeff != 0 else sp.Integer(1)
        s_uv = sp.together(sa1 * cb1 + ca1 * sb1)
        c_uv = sp.together(ca1 * cb1 - sa1 * sb1)
        ang = ca_coeff * a + cb_coeff * b
        return (s_uv, c_uv), (sp.sin(ang), sp.cos(ang))

    C_uv = []
    C_tr = []
    for c_a, c_b in alphas:
        p_uv, p_tr = trig_pair(c_a, c_b)
        C_uv.append(p_uv)
        C_tr.append(p_tr)

    # 3 unordered partitions * 2 choices of which pair is {X, Y} = 6 ordered partitions
    # Wait: swapping {i,j} <-> {k,l} in ((i,j),(k,l)) gives:
    #   s_k + s_l = s_i, s_k - s_l = s_j  <=>  s_i + s_j = 2*s_k, s_i - s_j = 2*s_l (DIFFERENT factors of 2!)
    # Check! Yes! Because (s_i + s_j = s_k, s_i - s_j = s_l) is {i,j}={X,Y}, {k,l}={X+Y,X-Y};
    # while {k,l}={X,Y}, {i,j}={X+Y,X-Y} is (s_k + s_l = s_i, s_k - s_l = s_j).
    # So all 6 ordered partitions * 8 sign triples = 48 cases cover 100%!
    partitions = [
        ((0, 1), (2, 3)),
        ((2, 3), (0, 1)),
        ((0, 2), (1, 3)),
        ((1, 3), (0, 2)),
        ((0, 3), (1, 2)),
        ((1, 2), (0, 3)),
    ]

    unique_dets = {}
    for (i, j), (k, l) in partitions:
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
                key = "ZERO_IDENTICALLY"
                unique_dets.setdefault(key, []).append(((i, j, k, l), (sg_j, sg_k, sg_l), det_tr))
                continue
            facs = [f for f, _ in sp.factor_list(num)[1]
                    if f not in (u, v, u - 1, u + 1, v - 1, v + 1, u**2 + 1, v**2 + 1)]
            key = str(sorted(str(f) for f in facs))
            if key not in unique_dets:
                unique_dets[key] = (det_tr, facs, ((i, j, k, l), (sg_j, sg_k, sg_l)))

    print(f"  Distinct determinant factor sets across all 48 cases: {len(unique_dets)}")
    for key, info in unique_dets.items():
        if key == "ZERO_IDENTICALLY":
            print(f"    !!! IDENTICALLY ZERO DET in {len(info)} cases: sample={info[0]}")
        else:
            det_tr, facs, sample = info
            degs = [(sp.Poly(f, u).degree(), sp.Poly(f, v).degree()) for f in facs]
            print(f"    det_trig = {det_tr}")
            print(f"      nontrivial factors (deg_u, deg_v)={degs}: {facs}")


if __name__ == "__main__":
    analyze_homogeneous_orbit("Orbit 4", ((0, 1, -1), (1, -1, -1), (1, -1, 0), (1, 1, -1)), 1)
    analyze_homogeneous_orbit("Orbit 5", ((0, 1, -1), (1, -1, -1), (1, -1, 0), (1, 1, 1)), 1)
    analyze_homogeneous_orbit("Orbit 6", ((0, 1, -1), (1, -1, -1), (1, -1, 1), (1, 0, 1)), 2)
    analyze_homogeneous_orbit("Orbit 7", ((0, 1, -1), (1, -1, -1), (1, -1, 1), (1, 1, 1)), 1)
