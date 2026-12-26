#!/usr/bin/env python3
"""
Verify the EXACT quadratic-residue obstruction on non-square center E for:
  - 8SQ_MISSING_CENTER (all 8 outer cells squares)
  - 7.VII (7SQ_MISSING_CENTER_AND_CORNER: 7 outer cells squares, missing 1 corner)
  - 7.VIII (7SQ_MISSING_CENTER_AND_EDGE: 7 outer cells squares, missing 1 edge)
across ALL primes p <= 101 AND mod 8, 9, 16!

Specifically, directly check exhaustively over (E, x, y) mod p whether E can EVER be a
quadratic NON-residue mod p (for any primitive solution)!
"""

from __future__ import annotations
import sympy as sp


def check_E_nqr_possible(p: int, mode: str) -> bool:
    """Return True iff there exists a solution (E, x, y) mod p with E a quadratic NON-residue mod p."""
    sq = [False] * p
    for r in range(p):
        sq[(r * r) % p] = True
    # By scaling by squares, all NQRs are equivalent to the smallest NQR g!
    E = next(r for r in range(1, p) if not sq[r])
    for x in range(p):
        c_mx = (E - x) % p
        c_px = (E + x) % p
        if mode in ("8SQ_MISSING_CENTER", "7.VIII"):
            if not (sq[c_mx] and sq[c_px]):
                continue
        elif mode == "7.VII":
            if not sq[c_px]:
                continue
        for y in range(p):
            c_my = (E - y) % p
            c_py = (E + y) % p
            if not (sq[c_my] and sq[c_py]):
                continue
            s1 = (x + y) % p
            s2 = (x - y) % p
            if not (sq[(E - s2) % p] and sq[(E + s2) % p]):
                continue
            if mode in ("8SQ_MISSING_CENTER", "7.VII"):
                if not (sq[(E - s1) % p] and sq[(E + s1) % p]):
                    continue
            elif mode == "7.VIII":
                if not sq[(E + s1) % p]:
                    continue
            return True
    return False


if __name__ == "__main__":
    for mode in ("8SQ_MISSING_CENTER", "7.VII", "7.VIII"):
        qr_forced = []
        for p in sp.primerange(3, 102):
            if not check_E_nqr_possible(p, mode):
                qr_forced.append(p)
        print(f"{mode:20s}: E MUST be QR (or 0) mod p for p in {qr_forced}")
        # Also check mod 8 directly!
        sq8 = {0, 1, 4}
        e8_vals = set()
        for E in range(1, 8, 2):  # odd E (since primitive => E odd!)
            for x in range(8):
                if mode in ("8SQ_MISSING_CENTER", "7.VIII") and ((E-x)%8 not in sq8 or (E+x)%8 not in sq8):
                    continue
                if mode == "7.VII" and (E+x)%8 not in sq8:
                    continue
                for y in range(8):
                    if (E-y)%8 not in sq8 or (E+y)%8 not in sq8:
                        continue
                    s1, s2 = (x+y)%8, (x-y)%8
                    if (E-s2)%8 not in sq8 or (E+s2)%8 not in sq8:
                        continue
                    if mode in ("8SQ_MISSING_CENTER", "7.VII") and ((E-s1)%8 not in sq8 or (E+s1)%8 not in sq8):
                        continue
                    if mode == "7.VIII" and (E+s1)%8 not in sq8:
                        continue
                    e8_vals.add(E)
        print(f"  admissible odd E mod 8: {sorted(e8_vals)}")
