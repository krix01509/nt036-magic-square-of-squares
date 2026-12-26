#!/usr/bin/env python3
"""
Pell / Z[sqrt(2)] Hunter for 7.IV (Bremner's 7-square magic square — Boyer's Enigma #1!)
AND potential 8-square / 9-square hits at HUGE centers e >> 10^10!!

Using our verified algebraic reduction of 7.IV:
  b^2 = 2*e^2 - h^2   <=>  2*e^2 - b^2 = h^2
  f^2 = 2*a^2 - h^2   <=>  2*a^2 - f^2 = h^2
  c^2 = e^2 - a^2 + h^2
  g^2 = e^2 + a^2 - h^2

Every primitive 7.IV magic square has h odd with all prime factors p == +-1 (mod 8)
(since h^2 = 2*e^2 - b^2 => 2 is a QR mod p!).
Wait: check if 2 | h -> then 2 | b, f -> 4 | 2*e^2 -> 2 | e, a -> all even -> imprimitive!
Check if p == +-3 (mod 8) divides h -> then p | e, b, a, f -> p | c, g -> all divisible by p -> imprimitive!
SO h MUST BE ODD WITH ALL PRIME FACTORS p == 1 or 7 (mod 8)!!

For each such h, all solutions of 2*X^2 - Y^2 = h^2 come from factoring h in Z[sqrt(2)]
(a UFD! Fundamental unit epsilon = 3 + 2*sqrt(2), norm +1; wait: 1 + sqrt(2) has norm -1!
Check: N(Y + X*sqrt(2)) = Y^2 - 2*X^2 = -h^2!
So (Y + X*sqrt(2)) = (1 + sqrt(2)) * prod (alpha_i) where N(alpha_i) = +-p_i^2,
and multiplying by (3 + 2*sqrt(2))^k preserves N = -h^2!)

Even simpler: find all fundamental solutions with 0 <= Y < X*sqrt(2) (wait: every orbit has a
unique representative with |Y| <= X*sqrt(2) and minimal X, in fact X <= sqrt(2)*h or similar —
specifically, multiplying by (3 - 2*sqrt(2)) shrinks X whenever X > sqrt(2)*h!
Check: if (Y', X') = (3Y - 4X, 3X - 2Y) with Y > 0, X > 0:
  X' < X <=> 2Y > 2X <=> Y > X <=> 2*X^2 - h^2 > X^2 <=> X > h!
  WHOA!! EVERY SINGLE ORBIT OF 2*X^2 - Y^2 = h^2 HAS A UNIQUE FUNDAMENTAL SOLUTION WITH
  h/sqrt(2) <= X <= h (with Y >= 0), AND ALL OTHER SOLUTIONS ARE OBTAINED BY MULTIPLYING
  (+-Y + X*sqrt(2)) BY (3 + 2*sqrt(2))^k FOR k = 0, 1, 2, ...!!)

CHECK BREMNER'S SQUARE (h = 527):
  (b, e) = (289, 425): X = 425 <= 527! (k = 0 fundamental solution!!)
  (f, a) = (23, 373):  X = 373 <= 527! (k = 0 fundamental solution!!)
  BOTH ARE k = 0 FUNDAMENTAL SOLUTIONS!!

Let's verify this exact Z[sqrt(2)] fundamental-orbit theorem AND search ALL h <= 50,000
with k = 0..6 (reaching e up to ~50,000 * 5.83^6 ~ 2 * 10^9, and even k <= 12 -> e ~ 10^14!!)!!
"""

from __future__ import annotations

import math
import sys
from pathlib import Path
import sympy as sp

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import verify


def sqrt2_prime_factor(p: int) -> tuple[int, int]:
    """
    Find (u, v) in Z^2 with u^2 - 2*v^2 = +-p (using Cornacchia-like Pell reduction / Tonelli-Shanks).
    For small p <= 50000, we can find r0 with r0^2 == 2 (mod p) and run Euclidean algorithm!
    Check: Euclidean algorithm on (p, r0) stops when r_k < sqrt(p); then r_k^2 - 2*t_k^2 = +-p?
    Wait: for D = 2 (class number 1, norm -1 exists), standard Cornacchia for x^2 - 2*y^2 = +-p
    actually needs simple continued fraction or lattice reduction (Gauss 2D reduction on [(p, 0), (r0, 1)]
    with indefinite form? No, positive-definite norm x^2 + 2*y^2? Wait: x^2 + 2*y^2 doesn't give x^2-2*y^2!).
    Even easier & 100% exact for p == +-1 (mod 8):
    In Z[sqrt(2)], there is ALWAYS a solution of u^2 - 2*v^2 = +-p with 0 < v <= sqrt(p)!
    Check! Since fundamental unit is 1+sqrt(2), any element can be scaled so |u/v - sqrt(2)| minimal,
    specifically for u^2 - 2*v^2 = +p: minimal solution has 0 < v < sqrt(p) (check: if v >= sqrt(p),
    then multiplying by 3 - 2*sqrt(2) gives v' = 3v - 2u; since u = sqrt(2v^2+p) > sqrt(2)*v,
    3v - 2u < (3 - 2*sqrt(2))*v = 0.1716*v < v, and v' > 0 <=> 3v > 2u <=> 9v^2 > 8v^2 + 4p <=> v^2 > 4p <=> v > 2*sqrt(p)!).
    SO THERE IS ALWAYS A SOLUTION WITH 1 <= v <= 2*sqrt(p) (for u^2 - 2*v^2 = +p)!
    """
    lim = 2 * math.isqrt(p) + 2
    for v in range(1, lim + 1):
        u2 = p + 2 * v * v
        u = math.isqrt(u2)
        if u * u == u2:
            return (u, v)
    raise RuntimeError(f"Failed to factor {p} in Z[sqrt(2)]")


def fundamental_solutions_2X2_m_Y2_eq_h2(h: int, factor_cache: dict[int, tuple[int, int]]) -> list[tuple[int, int]]:
    """
    Return ALL fundamental solutions (X, Y) with Y >= 0, h/sqrt(2) <= X <= h, 2*X^2 - Y^2 = h^2!
    Using exact factorization in Z[sqrt(2)]:
      Y^2 - 2*X^2 = -h^2 = N(1 + sqrt(2)) * prod N(pi_i)^(2*exp_i)
    Since N(u + v*sqrt(2)) = u^2 - 2*v^2 = +p, we multiply:
      (1 + sqrt(2)) * prod_{p^e || h} (pi_p^(2e-k) * pibar_p^k)  for k = 0..2e,
    and reduce EVERY product by (3 +- 2*sqrt(2)) into the unique fundamental box 0 <= Y <= X <= h!
    """
    fac = sp.factorint(h)
    # Start with (1 + sqrt(2)) which has norm -1
    cur = {(1, 1)}  # (Y, X) representing Y + X*sqrt(2)

    def zmul(a: tuple[int, int], b: tuple[int, int]) -> tuple[int, int]:
        return (a[0]*b[0] + 2*a[1]*b[1], a[0]*b[1] + a[1]*b[0])

    def zpow(z: tuple[int, int], n: int) -> tuple[int, int]:
        res = (1, 0)
        base = z
        while n > 0:
            if n & 1:
                res = zmul(res, base)
            base = zmul(base, base)
            n >>= 1
        return res

    def reduce_box(y: int, x: int, norm_abs: int) -> tuple[int, int]:
        # Given y^2 - 2*x^2 = -norm_abs^2, reduce by (3 +- 2*sqrt(2)) until x is minimal (> 0) and y >= 0!
        x = abs(x)
        y = abs(y)
        while x > norm_abs:
            # Multiply (y + x*sqrt(2)) by (3 - 2*sqrt(2)):
            # y' = 3*y - 4*x, x' = 3*x - 2*y
            ny = 3 * y - 4 * x
            nx = 3 * x - 2 * y
            x, y = abs(nx), abs(ny)
        return (x, y)

    cur_norm = 1
    for p, exp in fac.items():
        if p % 8 not in (1, 7):
            return []
        if p not in factor_cache:
            factor_cache[p] = sqrt2_prime_factor(p)
        u, v = factor_cache[p]
        pi = (u, v)
        pibar = (u, -v)
        # Factors of norm +p^(2*exp): pi^(2*exp-k) * pibar^k for k = 0..2*exp
        opts = [zmul(zpow(pi, 2*exp - k), zpow(pibar, k)) for k in range(2*exp + 1)]
        cur_norm *= p**exp
        nxt = set()
        for y0, x0 in cur:
            for oy, ox in opts:
                ny, nx = zmul((y0, x0), (oy, ox))
                rx, ry = reduce_box(ny, nx, cur_norm)
                nxt.add((ry, rx))
        cur = nxt

    # cur now holds unique fundamental (Y, X) with 0 <= Y <= X <= h and 2*X^2 - Y^2 = h^2!
    h2 = h * h
    res = []
    for y, x in cur:
        assert 2 * x * x - y * y == h2
        res.append((x, y))
    res.sort()
    return res


def hunt_7iv(h_max: int = 10_000, max_pell_k: int = 5) -> None:
    # Generate all odd h <= h_max with primes == 1 or 7 mod 8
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
    print(f"Admissible h <= {h_max} (primes == +-1 mod 8): {len(hs)}")

    cache: dict[int, tuple[int, int]] = {}
    hits = []
    for h in hs:
        fund = fundamental_solutions_2X2_m_Y2_eq_h2(h, cache)
        # Expand each fundamental solution (X, +-Y) by (3 + 2*sqrt(2))^k for k = 0..max_pell_k!
        # Wait: for a given fundamental (X0, Y0) with Y0 > 0:
        #   Both (+Y0 + X0*sqrt(2)) and (-Y0 + X0*sqrt(2)) generate distinct positive chains!
        #   Let's collect all (X, Y) in the first max_pell_k Pell steps!
        sols = set()
        for x0, y0 in fund:
            for sgn in (1, -1):
                x, y = x0, sgn * y0
                for k in range(max_pell_k + 1):
                    if x > 0 and y != 0:
                        sols.add((x, abs(y)))
                    # Multiply (y + x*sqrt(2)) by (3 + 2*sqrt(2)):
                    y, x = 3 * y + 4 * x, 3 * x + 2 * y
        sol_list = sorted(sols)
        h2 = h * h
        n = len(sol_list)
        # Test pairs (e, b) and (a, f) with a != e:
        # Need c^2 = e^2 - a^2 + h^2 > 0 AND g^2 = e^2 + a^2 - h^2 > 0!
        # Notice: e^2 > |a^2 - h^2|!
        # For large k, e^2 > a^2 - h^2 means either a < e, OR a is JUST slightly above e (impossible since ratio of consecutive solutions > 1 unless same k with different orbits!).
        for i in range(n):
            a, f = sol_list[i]
            a2 = a * a
            diff_ah = a2 - h2  # can be negative or positive
            for j in range(n):
                if i == j:
                    continue
                e, b = sol_list[j]
                e2 = e * e
                c2 = e2 - diff_ah
                if c2 <= 0:
                    continue
                g2 = e2 + diff_ah
                if g2 <= 0:
                    continue
                # Fast mod 64 check
                if (c2 & 63) not in (0,1,4,9,16,17,25,33,36,41,49,57):
                    continue
                if (g2 & 63) not in (0,1,4,9,16,17,25,33,36,41,49,57):
                    continue
                rc = math.isqrt(c2)
                if rc * rc != c2:
                    continue
                rg = math.isqrt(g2)
                if rg * rg != g2:
                    continue
                # FOUND A 7.IV (OR 8/9 SQUARE) MAGIC SQUARE!!
                x = e2 - a2
                y = c2 - e2
                if math.gcd(e2, math.gcd(abs(x), abs(y))) != 1:
                    continue
                grid = verify.grid_from_exy(e2, x, y)
                rep = verify.verify_grid(grid, sympy_crosscheck=True)
                if rep.all_positive and rep.all_distinct and rep.square_count >= 7:
                    key = (e, abs(x), abs(y))
                    if key not in [ht[0] for ht in hits]:
                        hits.append((key, h, rep.square_count, rep.pattern_class, rep.square_roots))
                        print(f"[HIT {rep.square_count}/9] h={h}, e={e}, x={x}, y={y} | {rep.pattern_class} | roots={rep.square_roots}")
    print(f"\nTotal primitive 7.IV+ hits for h <= {h_max}, Pell k <= {max_pell_k}: {len(hits)}")


if __name__ == "__main__":
    hunt_7iv(5000, max_pell_k=5)
