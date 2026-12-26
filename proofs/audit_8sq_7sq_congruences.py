#!/usr/bin/env python3
"""
Exhaustive local congruence & mandatory divisibility audit for ALL 3 orbits of 8-square magic squares
(8SQ_MISSING_CENTER, 8SQ_MISSING_CORNER, 8SQ_MISSING_EDGE) AND 7.I (Magic Hourglass) / 7.II!

Checks mod 4, 8, 16, 3, 9, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47!
"""

from __future__ import annotations

import sympy as sp


def audit_orbit_mod_p(p: int, mode: str) -> tuple[int, int]:
    """
    Count solutions (E, x, y) mod p with:
      - primitive mod p (not all 9 cells == 0 mod p)
      - returns (total_sols, all_4_diffs_nonzero_sols)
    Modes:
      '9SQ'                : all 9 cells squares
      '8SQ_MISSING_CENTER' : all 8 outer cells squares (E arbitrary, E!=0 or E==0)
      '8SQ_MISSING_CORNER' : E=sq, all outer except E-x are squares
      '8SQ_MISSING_EDGE'   : E=sq, all outer except E-x-y are squares
      '7SQ_HOURGLASS_7I'   : E=sq, all except E+x+y and E-x-y are squares (3 pairs: x, y, x-y)
      '7SQ_OPP_CORNERS_7II': E=sq, all except E+x and E-x are squares (3 pairs: y, x+y, x-y)
    """
    sq = [False] * p
    for r in range(p):
        sq[(r * r) % p] = True

    # To keep O(p^2) instead of O(p^3), fix E by scaling:
    #   - If E == 0 mod p: test E = 0 (primitive => not (x==0 and y==0))
    #   - If E != 0 mod p and E is a QR: scale to E = 1
    #   - If E != 0 mod p and E is a NQR (only for 8SQ_MISSING_CENTER): scale to smallest NQR g
    nqr = next((r for r in range(1, p) if not sq[r]), None)
    E_list = [0, 1] if mode != "8SQ_MISSING_CENTER" else ([0, 1, nqr] if nqr is not None else [0, 1])

    tot = 0
    nz4 = 0
    for E in E_list:
        for x in range(p):
            c_mx = (E - x) % p
            c_px = (E + x) % p
            if mode in ("9SQ", "8SQ_MISSING_CENTER", "8SQ_MISSING_EDGE", "7SQ_HOURGLASS_7I"):
                if not (sq[c_mx] and sq[c_px]):
                    continue
            elif mode == "8SQ_MISSING_CORNER":
                if not sq[c_px]:
                    continue
            for y in range(p):
                if E == 0 and x == 0 and y == 0:
                    continue
                c_my = (E - y) % p
                c_py = (E + y) % p
                if not (sq[c_my] and sq[c_py]):
                    continue
                s1 = (x + y) % p
                s2 = (x - y) % p
                c_ms1 = (E - s1) % p
                c_ps1 = (E + s1) % p
                c_ms2 = (E - s2) % p
                c_ps2 = (E + s2) % p
                if not (sq[c_ms2] and sq[c_ps2]):
                    continue
                if mode in ("9SQ", "8SQ_MISSING_CENTER", "8SQ_MISSING_CORNER", "7SQ_OPP_CORNERS_7II"):
                    if not (sq[c_ms1] and sq[c_ps1]):
                        continue
                elif mode == "8SQ_MISSING_EDGE":
                    if not sq[c_ps1]:
                        continue
                tot += 1
                if x != 0 and y != 0 and s1 != 0 and s2 != 0:
                    nz4 += 1
    return tot, nz4


def audit_mod_small_prime_powers() -> None:
    print("=== MOD 4, 8, 9, 16 AUDIT FOR 8-SQUARE ORBITS ===")
    for mode in ("9SQ", "8SQ_MISSING_CENTER", "8SQ_MISSING_CORNER", "8SQ_MISSING_EDGE"):
        print(f"\nMode: {mode}")
        for m, p in [(4, 2), (8, 2), (16, 2), (3, 3), (9, 3), (5, 5)]:
            sq = set((r * r) % m for r in range(m))
            tot = 0
            nz4 = 0
            e_mod_p_vals = set()
            x_mod_m_vals = set()
            for E in range(m):
                if mode != "8SQ_MISSING_CENTER" and E not in sq:
                    continue
                for x in range(m):
                    if mode in ("9SQ", "8SQ_MISSING_CENTER", "8SQ_MISSING_EDGE"):
                        if (E - x) % m not in sq or (E + x) % m not in sq:
                            continue
                    elif mode == "8SQ_MISSING_CORNER":
                        if (E + x) % m not in sq:
                            continue
                    for y in range(m):
                        if (E - y) % m not in sq or (E + y) % m not in sq:
                            continue
                        s1 = (x + y) % m
                        s2 = (x - y) % m
                        if (E - s2) % m not in sq or (E + s2) % m not in sq:
                            continue
                        if mode in ("9SQ", "8SQ_MISSING_CENTER", "8SQ_MISSING_CORNER"):
                            if (E - s1) % m not in sq or (E + s1) % m not in sq:
                                continue
                        elif mode == "8SQ_MISSING_EDGE":
                            if (E + s1) % m not in sq:
                                continue
                        # Primitivity mod p
                        cells = [E, (E-x)%m, (E+x)%m, (E-y)%m, (E+y)%m, (E-s1)%m, (E+s1)%m, (E-s2)%m, (E+s2)%m]
                        if all(c % p == 0 for c in cells):
                            continue
                        tot += 1
                        e_mod_p_vals.add(E % m)
                        x_mod_m_vals.add(x)
                        if x % p != 0 and y % p != 0 and s1 % p != 0 and s2 % p != 0:
                            nz4 += 1
            print(f"  mod {m:2d}: tot={tot:5d}, all4_nz_mod_{p}={nz4:5d}, E_mod_{m}={sorted(e_mod_p_vals)[:8]}")


if __name__ == "__main__":
    audit_mod_small_prime_powers()
    print("\n=== MANDATORY PRIME DIVISORS OF x*y*(x+y)*(x-y) FOR 8-SQUARE & 7.I/7.II (p <= 47) ===")
    for mode in ("8SQ_MISSING_CENTER", "8SQ_MISSING_CORNER", "8SQ_MISSING_EDGE", "7SQ_HOURGLASS_7I", "7SQ_OPP_CORNERS_7II"):
        mand = []
        for p in sp.primerange(3, 50):
            tot, nz4 = audit_orbit_mod_p(p, mode)
            if nz4 == 0:
                mand.append(p)
        print(f"  {mode:22s}: mandatory primes dividing xy(x+y)(x-y) = {mand}")
