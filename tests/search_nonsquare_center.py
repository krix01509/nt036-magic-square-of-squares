#!/usr/bin/env python3
"""
Fast prototype to explore NON-SQUARE centers E = P_k^2 + Q_k^2 for:
  - 7SQ_MISSING_CENTER_AND_CORNER (3 complete pairs + 1 single square, E non-square)
  - 7SQ_MISSING_CENTER_AND_EDGE   (3 complete pairs + 1 single square, E non-square)
  - 8SQ_MISSING_CENTER            (4 complete pairs, E non-square!!)

Wait: notice that for ANY primitive 7-square or 8-square magic square with NON-SQUARE center E:
  If 3 pairs (E +- D_k) are complete squares, then 2*E = u_k^2 + v_k^2 => E = P_k^2 + Q_k^2!
  Wait: can 2 | E? If 2 | E (say E = 2*E0, E0 odd):
    2*E = 4*E0 = u^2 + v^2 => u, v both even => 4 | u^2, v^2 => 4 | D_k for all 3 complete pairs => 2 | x, y => ALL 9 cells even => IMPRIMITIVE!
  Can p == 3 (mod 4) divide E?
    If p | E (odd prime == 3 mod 4), then p | u_k, v_k for all 3 complete pairs => p^2 | D_k => p | x, y => ALL 9 cells divisible by p => IMPRIMITIVE!
  THEREFORE: Even for NON-SQUARE centers E, every primitive 8SQ_MISSING_CENTER or
  7SQ_MISSING_CENTER_* magic square MUST have E ODD with ALL prime factors p == 1 (mod 4)!!
  (And for 3 complete pairs, E needs >= 3 distinct representations P^2 + Q^2 = E with 0 < Q < P,
   so prod(alpha_j + 1) >= 6 (or >= 7 if E is square, >= 6 if E is non-square)!)
  Example: E = 5 * 13 * 17 = 1105 has 2^(3-1) = 4 representations P^2 + Q^2 = 1105!!

Let's search ALL odd E <= 100,000 (all primes == 1 mod 4) right now in Python to find
benchmark non-square-center 7-square (and check for 8-square!) magic squares!
"""

from __future__ import annotations

import math
import sys
from collections import defaultdict
from pathlib import Path
import sympy as sp

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import verify


def gaussian_prime(p: int) -> tuple[int, int]:
    r_max = math.isqrt(p)
    for a in range(1, r_max + 1):
        rem = p - a * a
        b = math.isqrt(rem)
        if b * b == rem:
            return (max(a, b), min(a, b))
    raise ValueError(p)


def reps_sum_two_squares(E: int, gp_cache: dict[int, tuple[int, int]]) -> list[int]:
    """Return sorted unique positive differences D = 2*P*Q with P^2 + Q^2 = E, 0 < Q < P."""
    fac = sp.factorint(E)
    cur = [(1, 0)]
    first = True
    for p, exp in fac.items():
        if p % 4 != 1:
            return []
        if p not in gp_cache:
            gp_cache[p] = gaussian_prime(p)
        a, b = gp_cache[p]
        pi = (a, b)
        pibar = (a, -b)

        def cmul(z1, z2):
            return (z1[0]*z2[0] - z1[1]*z2[1], z1[0]*z2[1] + z1[1]*z2[0])

        def cpow(z, n):
            res = (1, 0)
            base = z
            while n > 0:
                if n & 1:
                    res = cmul(res, base)
                base = cmul(base, base)
                n >>= 1
            return res

        # For E = |z|^2: factors are pi^(exp-k) * pibar^k for k = 0..exp
        limit_k = (exp // 2 + 1) if first else (exp + 1)
        first = False
        opts = [cmul(cpow(pi, exp - k), cpow(pibar, k)) for k in range(limit_k)]
        nxt = []
        for z in cur:
            for o in opts:
                nxt.append(cmul(z, o))
        cur = nxt

    ds = set()
    for re, im in cur:
        p, q = abs(re), abs(im)
        if p > 0 and q > 0 and p != q:
            ds.add(2 * p * q)
    return sorted(ds)


def search_nonsquare_center(E_max: int = 100_000) -> None:
    primes = [p for p in sp.primerange(5, E_max // 5 + 1) if p % 4 == 1]
    gp_cache: dict[int, tuple[int, int]] = {}
    # Generate all E <= E_max with all primes == 1 mod 4 and >= 3 representations
    candidates_E: list[int] = []

    def dfs(idx: int, cur_E: int, prod_div: int):
        # Number of representations P^2 + Q^2 = E (0 < Q < P) is floor(prod_div / 2)
        if prod_div >= 6:
            # Skip perfect squares (handled by square-center engine)
            r = math.isqrt(cur_E)
            if r * r != cur_E:
                candidates_E.append(cur_E)
        lim = E_max // cur_E
        for j in range(idx, len(primes)):
            p = primes[j]
            if p > lim:
                break
            pe = p
            exp = 1
            while pe <= lim:
                dfs(j + 1, cur_E * pe, prod_div * (exp + 1))
                pe *= p
                exp += 1

    dfs(0, 1, 1)
    candidates_E.sort()
    print(f"Non-square centers E <= {E_max} with >=3 representations: {len(candidates_E)}")

    hits_by_orbit: dict[str, list] = defaultdict(list)
    for E in candidates_E:
        D = reps_sum_two_squares(E, gp_cache)
        m = len(D)
        if m < 3:
            continue
        # Find ALL triples with D_l + D_r == D_k or D_l + D_r == 2*D_k!
        triples_xy = []
        for k in range(2, m):
            target = D[k]
            l, r = 0, k - 1
            while l < r:
                s = D[l] + D[r]
                if s < target:
                    l += 1
                elif s > target:
                    r -= 1
                else:
                    triples_xy.append((D[r], D[l]))
                    if D[k] + D[r] < E:
                        triples_xy.append((D[k], D[r]))
                    if D[k] + D[l] < E:
                        triples_xy.append((D[k], D[l]))
                    l += 1
                    r -= 1
        for k in range(1, m - 1):
            target = 2 * D[k]
            l, r = 0, m - 1
            while l < k < r:
                s = D[l] + D[r]
                if s < target:
                    l += 1
                elif s > target:
                    r -= 1
                else:
                    x = D[k]
                    y = (D[r] - D[l]) // 2
                    triples_xy.append((x, y))
                    triples_xy.append((y, x))
                    if D[k] == 3 * D[l] and D[r] == 5 * D[l]:
                        triples_xy.append((4 * D[l], D[l]))
                    l += 1
                    r -= 1

        for x, y in set(triples_xy):
            if x <= 0 or y <= 0 or x == y or x + y >= E:
                continue
            if math.gcd(E, math.gcd(x, y)) != 1:
                continue
            grid = verify.grid_from_exy(E, x, y)
            rep = verify.verify_grid(grid, sympy_crosscheck=False)
            if rep.all_positive and rep.all_distinct and rep.square_count >= 7:
                if len(hits_by_orbit[rep.pattern_class]) < 5:
                    hits_by_orbit[rep.pattern_class].append((E, x, y, rep.square_count, rep.square_roots))
                if rep.square_count >= 8:
                    print("!!! FOUND 8-SQUARE NON-SQUARE CENTER !!!", E, x, y)

    print("\n=== NON-SQUARE CENTER >=7-SQUARE MAGIC SQUARES (E <= 100,000, PRIMITIVE) ===")
    for orb, items in sorted(hits_by_orbit.items()):
        print(f"Orbit {orb}: {len(items)} shown")
        for E, x, y, cnt, roots in items:
            print(f"  [{cnt}/9] E={E} (fac={sp.factorint(E)}), x={x}, y={y} | roots={roots}")


if __name__ == "__main__":
    search_nonsquare_center(100_000)
