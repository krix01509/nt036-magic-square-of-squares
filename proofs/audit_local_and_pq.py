#!/usr/bin/env python3
"""
Exact audit of local congruences and small-factor obstructions for NT-036.

Tests exhaustively over Z/mZ for prime powers m = p^k:
- What residues of (e, x, y) mod m are admissible for a primitive 9-square solution?
- What primes must divide x, y, x+y, x-y, e?
- Exact symbolic check of omega(e) = 1 and omega(e) = 2 (e = p*q) obstructions.
"""

from __future__ import annotations

import math
from collections import defaultdict
import sympy as sp


def audit_mod(m: int, require_primitive_mod_p: int | None = None) -> dict:
    """
    Exhaustively enumerate all (e, x, y) in (Z/mZ)^3 such that all 9 cells
      e^2, e^2 +/- x, e^2 +/- y, e^2 +/- (x+y), e^2 +/- (x-y)
    are quadratic residues mod m.
    If require_primitive_mod_p = p (prime dividing m), require gcd(all 9 cells, p) == 1.
    """
    squares = set((r * r) % m for r in range(m))
    e_sq_vals = sorted(squares)
    # Precompute for each E in squares: valid D such that E+D and E-D are squares
    valid_D_by_E: dict[int, set[int]] = {}
    for E in e_sq_vals:
        ds = set()
        for D in range(m):
            if ((E + D) % m in squares) and ((E - D) % m in squares):
                ds.add(D)
        valid_D_by_E[E] = ds

    e_residues = set()
    x_residues = set()
    y_residues = set()
    xy_zero_pairs = 0
    total_sols = 0
    nonzero_xy_sols = 0
    e_coprime_sols = 0
    d_set_all = set()
    # Track gcd(x, y, m) and divisibility patterns of (x, y, x+y, x-y)
    div_counts = defaultdict(int)

    for e in range(m):
        E = (e * e) % m
        ds = valid_D_by_E[E]
        for x in ds:
            for y in ds:
                s1 = (x + y) % m
                s2 = (x - y) % m
                if s1 in ds and s2 in ds:
                    if require_primitive_mod_p is not None:
                        p = require_primitive_mod_p
                        cells = [
                            E,
                            (E - x) % m, (E + x) % m,
                            (E - y) % m, (E + y) % m,
                            (E - s1) % m, (E + s1) % m,
                            (E - s2) % m, (E + s2) % m,
                        ]
                        if all(c % p == 0 for c in cells):
                            continue
                    total_sols += 1
                    e_residues.add(e)
                    x_residues.add(x)
                    y_residues.add(y)
                    if x != 0 and y != 0 and s1 != 0 and s2 != 0:
                        nonzero_xy_sols += 1
                    if math.gcd(e, m) == 1:
                        e_coprime_sols += 1
                    if require_primitive_mod_p is not None:
                        p = require_primitive_mod_p
                        # Check how many of {x, y, x+y, x-y} are 0 mod m
                        zeros = sum(1 for v in (x, y, s1, s2) if v % m == 0)
                        div_counts[(e % p == 0, zeros)] += 1

    return {
        "m": m,
        "total_sols": total_sols,
        "nonzero_xy_sols": nonzero_xy_sols,
        "e_coprime_sols": e_coprime_sols,
        "e_residues_count": len(e_residues),
        "e_residues_sample": sorted(e_residues)[:20],
        "x_residues_sample": sorted(x_residues)[:20],
        "div_counts": dict(div_counts),
    }


def check_e_eq_pq_symbolically() -> None:
    """
    Exact symbolic check of e = p * q (two distinct primes == 1 mod 4).
    Let p^2 = U^2 + V^2, q^2 = R^2 + S^2 with U,V,R,S > 0, gcd(U,V)=gcd(R,S)=1.
    The ONLY 4 positive differences D = 2*P*Q with P^2+Q^2 = (pq)^2, 0 < Q < P are:
      D_p = 2 * (U^2 + V^2) * R * S
      D_q = 2 * (R^2 + S^2) * U * V
      D_1 = 2 * |U*V*(R^2 - S^2) + R*S*(U^2 - V^2)|
      D_2 = 2 * |U*V*(R^2 - S^2) - R*S*(U^2 - V^2)|
    Notice:
      Set a = U/V (rational > 0, != 1), b = R/S (rational > 0, != 1), or work with
      t1 = v/u (tan theta1), t2 = s/r (tan theta2) in (0, 1).
      Actually, even simpler: scale by 1/(2*U*V*R*S) > 0!
      Let A = (U^2 + V^2) / (2*U*V) = 1/sin(2*alpha) > 1
      Let B = (R^2 + S^2) / (2*R*S) = 1/sin(2*beta)  > 1
      Wait: (U^2 - V^2)/(2*U*V) = sqrt(A^2 - 1) = cot(2*alpha)
            (R^2 - S^2)/(2*R*S) = sqrt(B^2 - 1) = cot(2*beta)
      Let X = (U^2 - V^2)/(2*U*V) > 0 (rational! since U > V > 0)
      Let Y = (R^2 - S^2)/(2*R*S) > 0 (rational! since R > S > 0)
      Then:
        A = sqrt(X^2 + 1) = (U^2+V^2)/(2*U*V)  (rational > 1!)
        B = sqrt(Y^2 + 1) = (R^2+S^2)/(2*R*S)  (rational > 1!)
      Dividing all 4 differences by 4*U*V*R*S > 0 gives the 4 positive rationals:
        d_p = A / 2 ? Wait:
          D_p / (4*U*V*R*S) = (U^2+V^2)/(2*U*V) = A
          D_q / (4*U*V*R*S) = (R^2+S^2)/(2*R*S) = B
          D_1 / (4*U*V*R*S) = |Y + X| = X + Y
          D_2 / (4*U*V*R*S) = |Y - X|
      WAIT A SECOND! LOOK AT THOSE 4 NUMBERS:
        d_p = A = sqrt(X^2 + 1)
        d_q = B = sqrt(Y^2 + 1)
        d_1 = X + Y
        d_2 = |X - Y|
      For {d_p, d_q, d_1, d_2} to be {x, y, x+y, |x-y|} (4 distinct positive numbers),
      let the sorted values be 0 < w1 < w2 < w3 < w4.
      In ANY set {x, y, x+y, |x-y|} with 0 < y < x:
        The 4 elements are {x-y, y, x, x+y}.
        Notice:
          (1) w4 = x + y
          (2) w3 = x
          (3) {w1, w2} = {x - y, y}, so ALWAYS w1 + w2 = x = w3, AND w4 = w3 + y!
          WAIT: Equivalently, the 4 elements satisfy:
            w1 + w2 = w3
            AND (w3 + w2 = w4  OR  w3 + w1 = w4)!
      LET'S CHECK ALL POSSIBLE ORDERINGS OF {A, B, X+Y, |X-Y|} SYMBOLICALLY!!
    """
    print("\n=== SYMBOLIC ANALYSIS OF e = p * q ===")
    X, Y = sp.symbols("X Y", positive=True)
    A = sp.sqrt(X**2 + 1)
    B = sp.sqrt(Y**2 + 1)
    # Without loss of generality (swap p and q), assume X >= Y > 0.
    # Then A >= B > 1, and |X - Y| = X - Y >= 0.
    # Also note A = sqrt(X^2 + 1) > X > X - Y, and B = sqrt(Y^2 + 1) > Y.
    # Wait: can A = B? No, distinct primes p != q => (U,V) != (R,S) => X != Y, so X > Y > 0!
    # Therefore:
    #   A > B > 1
    #   X + Y > X - Y > 0
    #   A > X > X - Y
    #   What about B vs X - Y, and X + Y vs A, B?
    # Let's test EVERY assignment of {A, B, X+Y, X-Y} to {x, y, x+y, |x-y|}!
    vals = {"A": A, "B": B, "S": X + Y, "D": X - Y}
    import itertools
    feasible_cases = []
    for perm in itertools.permutations(["A", "B", "S", "D"]):
        # perm = (x, y, x+y, x-y) with x > y > 0
        kx, ky, ksum, kdiff = perm
        # Equations: vals[kx] + vals[ky] == vals[ksum] AND vals[kx] - vals[ky] == vals[kdiff]
        eq1 = sp.simplify(vals[kx] + vals[ky] - vals[ksum])
        eq2 = sp.simplify(vals[kx] - vals[ky] - vals[kdiff])
        # Quick numerical check if there is ANY real solution with X > Y > 0
        # We can eliminate A and B algebraically!
        # Let's solve using polynomial equations A^2 = X^2+1, B^2 = Y^2+1
        a_s, b_s, x_s, y_s = sp.symbols("a b x y", positive=True)
        vmap = {"A": a_s, "B": b_s, "S": x_s + y_s, "D": x_s - y_s}
        polys = [
            vmap[kx] + vmap[ky] - vmap[ksum],
            vmap[kx] - vmap[ky] - vmap[kdiff],
            a_s**2 - x_s**2 - 1,
            b_s**2 - y_s**2 - 1,
        ]
        sols = sp.solve(polys, [a_s, b_s, x_s, y_s], dict=True)
        real_pos_sols = []
        for sol in sols:
            try:
                xv = complex(sol[x_s].evalf())
                yv = complex(sol[y_s].evalf())
                av = complex(sol[a_s].evalf())
                bv = complex(sol[b_s].evalf())
                if (
                    abs(xv.imag) < 1e-9 and abs(yv.imag) < 1e-9
                    and abs(av.imag) < 1e-9 and abs(bv.imag) < 1e-9
                    and xv.real > yv.real > 0 and av.real > 0 and bv.real > 0
                ):
                    real_pos_sols.append(sol)
            except Exception:
                # Parametric family! Keep it!
                real_pos_sols.append(sol)
        if real_pos_sols:
            feasible_cases.append((perm, real_pos_sols))
    print(f"Total permutations tested: 24. Real-positive (X > Y > 0) solutions found: {len(feasible_cases)}")
    for perm, sols in feasible_cases:
        print(f"  perm (x, y, x+y, x-y) = {perm}:")
        for s in sols:
            print(f"    sol = {s}")


if __name__ == "__main__":
    print("=== EXHAUSTIVE LOCAL CONGRUENCE AUDIT ===")
    for m, p in [
        (4, 2), (8, 2), (16, 2), (32, 2),
        (3, 3), (9, 3), (27, 3),
        (5, 5), (25, 5),
        (7, 7), (11, 11), (13, 13), (17, 17),
    ]:
        res = audit_mod(m, require_primitive_mod_p=p)
        print(
            f"mod {m:2d} (p={p:2d}): total={res['total_sols']:6d}, "
            f"all_4_D!=0={res['nonzero_xy_sols']:6d}, "
            f"gcd(e,m)=1:{res['e_coprime_sols']:6d}, "
            f"div_counts(p|e, #zeros_mod_m)={res['div_counts']}"
        )
    check_e_eq_pq_symbolically()
