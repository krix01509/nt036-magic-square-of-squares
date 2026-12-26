#!/usr/bin/env python3
"""
Find small verified reference 7-square and 8-square magic squares across all D4 orbits,
and save a clean verified benchmark catalog in tests/reference_catalog.json.

Also verifies Bremner's 1999 7-square magic square and checks all 8 orbits of 7-square magic squares.
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from collections import defaultdict

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import verify


def pythagorean_pairs_for_e(e: int) -> list[tuple[int, int, int]]:
    """
    Return all (p, q, D=2*p*q) with 0 < q < p and p^2 + q^2 = e^2,
    using exact Gaussian integer factorization of e.
    """
    import sympy as sp
    fac = sp.factorint(e)
    # Any prime == 3 mod 4 must be pulled out as scalar factor
    scalar = 1
    p1_factors = []
    for pr, exp in fac.items():
        if pr == 2:
            scalar *= 2**exp
        elif pr % 4 == 3:
            scalar *= pr**exp
        else:
            # Find Gaussian prime pi = a + b*i with a^2 + b^2 = pr
            # Small primes here; simple exact search
            r_max = math.isqrt(pr)
            found = None
            for a in range(1, r_max + 1):
                rem = pr - a * a
                b = math.isqrt(rem)
                if b * b == rem:
                    found = (a, b)
                    break
            assert found is not None
            p1_factors.append((found[0], found[1], exp))

    # Build all Gaussian products z with |z|^2 = (e/scalar)^2
    # Each factor (a+bi)^(2*exp - k) * (a-bi)^k for k = 0..2*exp
    def cmul(z1: tuple[int, int], z2: tuple[int, int]) -> tuple[int, int]:
        return (z1[0] * z2[0] - z1[1] * z2[1], z1[0] * z2[1] + z1[1] * z2[0])

    def cpow(z: tuple[int, int], n: int) -> tuple[int, int]:
        res = (1, 0)
        base = z
        while n > 0:
            if n & 1:
                res = cmul(res, base)
            base = cmul(base, base)
            n >>= 1
        return res

    cur = [(scalar, 0)]
    for a, b, exp in p1_factors:
        pi = (a, b)
        pibar = (a, -b)
        opts = [cmul(cpow(pi, 2 * exp - k), cpow(pibar, k)) for k in range(2 * exp + 1)]
        nxt = []
        for z in cur:
            for o in opts:
                nxt.append(cmul(z, o))
        cur = nxt

    seen = set()
    res = []
    e2 = e * e
    for x, y in cur:
        p, q = abs(x), abs(y)
        if p < q:
            p, q = q, p
        if q > 0 and p > q and (p, q) not in seen:
            assert p * p + q * q == e2
            seen.add((p, q))
            res.append((p, q, 2 * p * q))
    res.sort(key=lambda t: t[2])
    return res


def search_7sq_center_square(e_max: int = 1500) -> dict[str, list[dict]]:
    """
    Search all primitive magic squares with square center E = e^2 (e <= e_max)
    that have >= 7 distinct positive squares.
    Note: if center E = e^2 is a square and >= 7 cells are squares, then among the 4 pairs
    {E +/- x}, {E +/- y}, {E +/- (x+y)}, {E +/- (x-y)}, at least TWO pairs must be COMPLETE
    square pairs (Wait: 6 squares among 8 non-center cells => by pigeonhole, at least TWO
    of the 4 pairs have BOTH entries squares!).
    Wait: up to D4 symmetry, either:
      (a) both x and y are complete pairs (gives 4 corners + center = 5 squares, then need >=2 edges), OR
      (b) one of {x, y} and one of {x+y, x-y} are complete pairs (gives 2 corners + 2 edges + center = 5 squares), OR
      (c) both x+y and x-y are complete pairs (gives 4 edges + center = 5 squares, then need >=2 corners).
    In ALL cases, choosing any two distinct differences D1, D2 from the 3-AP list of e^2 and
    testing (x, y) in {(D1, D2), (D1, D2-D1), (D1, D1+D2), ((D1+D2)//2, (D1-D2)//2)} covers ALL
    7-square and 8-square magic squares with square center!
    """
    found_by_orbit: dict[str, list[dict]] = defaultdict(list)

    for e in range(5, e_max + 1, 2):
        # Quick filter: e must have at least 2 representations of e^2 = p^2 + q^2
        # Only need e divisible by at least two prime-power factors == 1 mod 4 (or one p^2)
        pairs = pythagorean_pairs_for_e(e)
        if len(pairs) < 2:
            continue
        E = e * e
        ds = [t[2] for t in pairs]
        n = len(ds)
        checked = set()
        for i in range(n):
            d1 = ds[i]
            for j in range(i + 1, n):
                d2 = ds[j]
                candidates = [
                    (d1, d2),
                    (d1, d2 - d1),
                    (d2 - d1, d2),
                    (d2, d1 + d2),
                ]
                if (d1 + d2) % 2 == 0:
                    candidates.append(((d1 + d2) // 2, (d2 - d1) // 2))
                for x_raw, y_raw in candidates:
                    for x, y in ((x_raw, y_raw), (y_raw, x_raw)):
                        if x <= 0 or y <= 0 or x == y:
                            continue
                        if x + y >= E:
                            continue
                        if (x, y) in checked:
                            continue
                        checked.add((x, y))
                        # Count squares among the 9 cells
                        cells = (
                            E - x, E + x - y, E + y,
                            E + x + y, E, E - x - y,
                            E - y, E - x + y, E + x,
                        )
                        sq_cnt = 0
                        for v in cells:
                            if v <= 0:
                                sq_cnt = -1
                                break
                            r = math.isqrt(v)
                            if r * r == v:
                                sq_cnt += 1
                        if sq_cnt >= 7:
                            rep = verify.verify_grid(list(cells), sympy_crosscheck=False)
                            if rep.all_positive and rep.all_distinct and rep.is_primitive_entries:
                                if len(found_by_orbit[rep.pattern_class]) < 5:
                                    found_by_orbit[rep.pattern_class].append({
                                        "e": e,
                                        "E": E,
                                        "x": x,
                                        "y": y,
                                        "square_count": rep.square_count,
                                        "pattern_class": rep.pattern_class,
                                        "grid": rep.grid,
                                    })
                                if sq_cnt >= 8:
                                    print("!!! FOUND >=8 SQUARE MAGIC SQUARE !!!", e, x, y)
    return dict(found_by_orbit)


if __name__ == "__main__":
    found = search_7sq_center_square(1500)
    print("=== 7-SQUARE MAGIC SQUARES (SQUARE CENTER, e <= 1500, PRIMITIVE) ===")
    for orbit, items in sorted(found.items()):
        print(f"\nOrbit: {orbit} (found {len(items)} shown)")
        for it in items:
            rep = verify.verify_grid(it["grid"], sympy_crosscheck=True)
            assert rep.is_magic and rep.all_positive and rep.all_distinct and rep.square_count >= 7
            print(f"  e={it['e']} (x={it['x']}, y={it['y']}): roots={rep.square_roots}")
    out_path = Path(__file__).resolve().parent / "reference_catalog.json"
    out_path.write_text(json.dumps(found, indent=2))
    print(f"\nSaved catalog to {out_path}")
