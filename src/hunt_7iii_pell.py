#!/usr/bin/env python3
"""
Test our newly derived Pell Z[sqrt(2)] reduction of 7.III (missing 2 adjacent corners g^2, i^2)!

Exact algebraic reduction of 7.III:
  2*e^2 - b^2 = h^2
  2*a^2 - f^2 = h^2
  2*c^2 - d^2 = h^2
  AND  d^2 + f^2 = 2*e^2 !!   (Zero square roots needed — pure hash lookup on 2*X^2!!)

First verify symbolically that those 4 equations produce a genuine 7.III magic square!
Then hunt all admissible h <= 10,000 (primes == +-1 mod 8) with Pell k <= 8!
"""

from __future__ import annotations

import math
import sys
from pathlib import Path
import sympy as sp

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import verify
sys.path.insert(0, str(Path(__file__).resolve().parent))
from hunt_7iv_pell import fundamental_solutions_2X2_m_Y2_eq_h2


def verify_7iii_identity() -> None:
    h, e, b, a, f, c, d = sp.symbols("h e b a f c d")
    # Given: b^2 = 2e^2 - h^2, f^2 = 2a^2 - h^2, d^2 = 2c^2 - h^2, and d^2 + f^2 = 2e^2!
    # Check: E = e^2, x = e^2 - a^2, y = c^2 - e^2!
    # Wait:
    #   E - x = a^2 (sq!)
    #   E + y = c^2 (sq!)
    #   E + x - y = 2e^2 - a^2 - c^2 ... check!
    #     d^2 + f^2 = 2e^2 => (2c^2 - h^2) + (2a^2 - h^2) = 2e^2 => a^2 + c^2 = e^2 + h^2 !!
    #     So E + x - y = 2e^2 - (e^2 + h^2) = e^2 - h^2? WAIT A SECOND!!
    #     CHECK THAT!!
    #       b^2 = 2e^2 - h^2 => e^2 - b^2 = h^2 - e^2!
    #       Wait: in canonical grid:
    #         (0,0) = E - x = a^2
    #         (0,1) = E + x - y = b^2  =>  a^2 + b^2 + c^2 = 3e^2  =>  b^2 = 3e^2 - a^2 - c^2!
    #         With a^2 + c^2 = e^2 + h^2:
    #           b^2 = 3e^2 - (e^2 + h^2) = 2e^2 - h^2 !! YES!!
    #         (2,1) = E - x + y = 2e^2 - b^2 = h^2 !! YES!!
    #         (1,0) = E + x + y = e^2 + (e^2 - a^2) + (c^2 - e^2) = e^2 - a^2 + c^2
    #               = (a^2 + c^2 - h^2) - a^2 + c^2 = 2c^2 - h^2 = d^2 !! YES!!
    #         (1,2) = E - x - y = 2e^2 - d^2 = f^2 !! YES!!
    E = e**2
    x = e**2 - a**2
    y = c**2 - e**2
    # Substitute a^2 = (f^2 + h^2)/2, c^2 = (d^2 + h^2)/2, e^2 = (d^2 + f^2)/2
    subs = {
        a**2: (f**2 + h**2) / 2,
        c**2: (d**2 + h**2) / 2,
        e**2: (d**2 + f**2) / 2,
    }
    grid = verify.grid_from_exy(E, x, y)
    expected = [
        [a**2, 2*e**2 - h**2, c**2],
        [d**2, e**2,          f**2],
        [2*e**2 - c**2, h**2, 2*e**2 - a**2],
    ]
    for r in range(3):
        for col in range(3):
            diff = sp.simplify(grid[r][col].subs(subs) - expected[r][col].subs(subs))
            assert diff == 0, f"Mismatch at ({r},{col}): {diff}"
    print("[VERIFIED] 7.III Pell reduction identity is 100% EXACT!")
    print("  NOTE: From d^2 + f^2 = 2*e^2 AND 2*a^2 - f^2 = h^2 AND 2*c^2 - d^2 = h^2:")
    print("        equivalently a^2 + c^2 = e^2 + h^2  (ZERO square roots!)")


def hunt_7iii(h_max: int = 10_000, max_pell_k: int = 8) -> None:
    primes = [p for p in sp.primerange(7, h_max + 1) if p % 8 in (1, 7)]
    hs = []

    def dfs(idx: int, cur: int):
        if cur > 1:
            hs.append(cur)
        lim = h_max // cur
        for j in range(idx, len(primes)):
            p = primes[j]
            if p > lim:
                break
            pe = p
            while pe <= lim:
                dfs(j + 1, cur * pe)
                pe *= p

    dfs(0, 1)
    hs.sort()
    print(f"Hunting 7.III across {len(hs)} admissible h <= {h_max}, Pell k <= {max_pell_k}...")
    cache: dict[int, tuple[int, int]] = {}
    hits = 0
    for h in hs:
        fund = fundamental_solutions_2X2_m_Y2_eq_h2(h, cache)
        sols = set()
        for x0, y0 in fund:
            for sgn in (1, -1):
                x, y = x0, sgn * y0
                for _ in range(max_pell_k + 1):
                    if x > 0 and y != 0:
                        sols.add((x, abs(y)))
                    y, x = 3 * y + 4 * x, 3 * x + 2 * y
        if len(sols) < 3:
            continue
        sol_list = sorted(sols)
        h2 = h * h
        # Look for 3 distinct solutions (a, f), (c, d), (e, b) with a^2 + c^2 == e^2 + h^2!
        e2_plus_h2 = {x * x + h2: (x, y) for x, y in sol_list}
        n = len(sol_list)
        for i in range(n):
            a, f = sol_list[i]
            a2 = a * a
            for j in range(i + 1, n):
                c, d = sol_list[j]
                s = a2 + c * c
                if s in e2_plus_h2:
                    e, b = e2_plus_h2[s]
                    if e == a or e == c:
                        continue
                    E = e * e
                    xv = E - a2
                    yv = c * c - E
                    if math.gcd(E, math.gcd(abs(xv), abs(yv))) != 1:
                        continue
                    grid = verify.grid_from_exy(E, xv, yv)
                    rep = verify.verify_grid(grid, sympy_crosscheck=True)
                    if rep.all_positive and rep.all_distinct and rep.square_count >= 7:
                        hits += 1
                        print(f"!!! [HIT 7.III {rep.square_count}/9] h={h}, e={e}, a={a}, c={c} | {rep.pattern_class} | roots={rep.square_roots}")
    print(f"Done 7.III hunt (h <= {h_max}, k <= {max_pell_k}): {hits} hits.")


if __name__ == "__main__":
    verify_7iii_identity()
    hunt_7iii(10_000, max_pell_k=8)
