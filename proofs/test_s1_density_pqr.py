#!/usr/bin/env python3
"""
Test the S^1(F_ell) local obstruction density for ALL 6 surviving B_3-orbits
(76 quadruples) of square-free e = p * q * r, across primes ell = 7, 11, 13, 17, 19, 23, 29, 31!

For each prime ell (ell >= 7):
  Let G = S^1(F_ell) / {+-1}, cyclic of order M = (ell+1)//2 if ell==3(4) else (ell-1)//2.
  Wait: for w = (r, s) in S^1(F_ell), t(w) = 2*r*s mod ell is well-defined on G = S^1(F_ell)/{+-1}!
  Wait: check that t(-w) = 2*(-r)*(-s) = 2*r*s = t(w)! YES!
  And t(i*w) = -t(w), t(w^{-1}) = -t(w).
  If we pick a generator g of S^1(F_ell) (order 2*M), then g^M = (-1, 0), so
  k in Z/M*Z -> w = g^k -> t(k) = 2*r*s mod ell is well-defined!
  Note also: what does a vector v = (a, b, c) in {-1, 0, 1}^3 map to?
  Given (k_p, k_q, k_r) in (Z/M*Z)^3:
    The angle of v is k(v) = (a*k_p + b*k_q + c*k_r) mod M.
    Its normalized step is +- t(k(v)) mod ell!
  A quadruple Q = (v1, v2, v3, v4) is LOCALLY ADMISSIBLE mod ell for (k_p, k_q, k_r) iff
  there exists a permutation (d1, d2, d3, d4) of (t(k(v1)), t(k(v2)), t(k(v3)), t(k(v4)))
  and signs s2, s3, s4 in {+1, -1} such that:
    d1 + s2*d2 == s3*d3 (mod ell)  AND  d1 - s2*d2 == s4*d4 (mod ell) !
  WAIT: Note that choosing signs of d1, d2, d3, d4 accounts for BOTH:
    - +-1 sign of each step x, y, x+y, x-y
    - any factor of i in z_k (since t(i*w) = -t(w))!
  AND what about which prime p, q, r could divide ell? For density as p,q,r -> inf, p,q,r != ell!

Let's measure:
  1. For each of the 6 surviving orbits O, the exact fraction P_ell(O) of (k_p, k_q, k_r) in (Z/M*Z)^3
     for which AT LEAST ONE quadruple in orbit O is locally admissible mod ell.
  2. For ALL 76 surviving quadruples combined, the exact fraction P_ell(ALL) of (k_p, k_q, k_r)
     for which AT LEAST ONE of the 76 quadruples is locally admissible mod ell!
  3. Whether P_ell(O) -> 0 as ell grows (which would prove DENSITY 1 = 100% IMPOSSIBILITY for e = pqr!!).
"""

from __future__ import annotations

import itertools
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from analyze_all_pqr_orbits import all_13_vectors, has_conjugate_triple


def canonical_orbit_rep(quad):
    best = None
    for perm in itertools.permutations(range(3)):
        for signs in itertools.product((1, -1), repeat=3):
            img = []
            for v in quad:
                w = tuple(signs[i] * v[perm[i]] for i in range(3))
                # canonical sign of vector: first nonzero positive
                for x in w:
                    if x != 0:
                        if x < 0:
                            w = tuple(-y for y in w)
                        break
                img.append(w)
            cand = tuple(sorted(img))
            if best is None or cand < best:
                best = cand
    return best


def build_surviving_orbits():
    vecs = all_13_vectors()
    surviving = []
    for quad in itertools.combinations(vecs, 4):
        if not all(sum(1 for v in quad if v[c] == 0) <= 1 for c in range(3)):
            continue
        if has_conjugate_triple(quad):
            continue
        if all(all(x != 0 for x in v) for v in quad):
            continue
        has_add = False
        for tr in itertools.combinations(quad, 3):
            for s1, s2, s3 in itertools.product([1, -1], repeat=3):
                if all(s1*tr[0][c] + s2*tr[1][c] + s3*tr[2][c] == 0 for c in range(3)):
                    has_add = True
                    break
            if has_add:
                break
        if has_add:
            continue
        surviving.append(quad)

    by_orbit: dict[tuple, list] = {}
    for q in surviving:
        rep = canonical_orbit_rep(q)
        by_orbit.setdefault(rep, []).append(q)
    return surviving, by_orbit


def s1_table(ell: int):
    """Return M = |S^1(F_ell)/{+-1}| and t_arr[k] = 2*r*s mod ell for k = 0..M-1."""
    pts = [(r, s) for r in range(ell) for s in range(ell) if (r*r + s*s) % ell == 1]
    order = len(pts)
    assert order == (ell + 1 if ell % 4 == 3 else ell - 1)

    def mul(p1, p2):
        return ((p1[0]*p2[0] - p1[1]*p2[1]) % ell, (p1[0]*p2[1] + p1[1]*p2[0]) % ell)

    # Find generator of S^1(F_ell)
    gen = None
    for p in pts:
        cur = (1, 0)
        seen = set()
        for _ in range(order):
            seen.add(cur)
            cur = mul(cur, p)
        if len(seen) == order:
            gen = p
            break
    assert gen is not None

    M = order // 2
    t_arr = []
    cur = (1, 0)
    for k in range(order):
        if k < M:
            t_arr.append((2 * cur[0] * cur[1]) % ell)
        else:
            # Verify t(g^{k}) == t(g^{k-M}) since g^M = (-1, 0)
            assert (2 * cur[0] * cur[1]) % ell == t_arr[k - M]
        cur = mul(cur, gen)
    # Also verify that every t_arr[k] satisfies 1 +- t is a square mod ell!
    sq = {(x*x) % ell for x in range(ell)}
    for t in t_arr:
        assert (1 + t) % ell in sq and (1 - t) % ell in sq
    return M, t_arr


def is_admissible_4(a: int, b: int, c: int, d: int, ell: int) -> bool:
    """
    Check if {+-a, +-b, +-c, +-d} can form {x, y, x+y, x-y} mod ell.
    Must check ALL 6 = C(4,2) unordered choices of which two entries are {x, y}
    (the remaining two must match {+-(x+y), +-(x-y)} mod ell).
    Inputs a, b, c, d are already normalized to [0, ell//2].
    """
    for (u, v, w, z) in (
        (a, b, c, d), (a, c, b, d), (a, d, b, c),
        (c, d, a, b), (b, d, a, c), (b, c, a, d),
    ):
        s = u + v
        if s >= ell:
            s -= ell
        if s > ell - s:
            s = ell - s
        df = u - v if u >= v else v - u
        if df > ell - df:
            df = ell - df
        if (s == w and df == z) or (s == z and df == w):
            return True
    return False


def main():
    surviving, by_orbit = build_surviving_orbits()
    print(f"Total surviving quadruples: {len(surviving)} across {len(by_orbit)} B_3-orbits")
    orbit_list = list(by_orbit.items())
    for idx, (rep, qs) in enumerate(orbit_list):
        print(f"  Orbit {idx+1} (size {len(qs):2d}): {rep}")

    primes = [7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43]
    print("\n=== EXACT PASS PROBABILITIES P_ell ON (S^1(F_ell)/{+-1})^3 ===")
    cum_union_bound = [1.0] * len(surviving)
    cum_indep_survival = 1.0  # upper bound on P(exists Q passing all primes so far)

    for ell in primes:
        M, t_arr = s1_table(ell)
        # Normalize t_arr to [0, ell//2]
        tn = [min(t, ell - t) for t in t_arr]

        # Precompute vector-specific indices for speed
        # Total triples = M^3. Use symmetry: k_p <= k_q <= k_r? Careful: orbits aren't symmetric in p,q,r individually,
        # wait: the FULL set of 76 quadruples IS symmetric in p,q,r and under k -> -k!
        # Let's just run over ALL M^3 triples for M <= 22 (22^3 = 10,648 — instant!).
        total = M * M * M
        q_pass_counts = [0] * len(surviving)
        any_pass_count = 0

        # Pre-flatten surviving quadruples
        q_vecs = surviving

        for kp in range(M):
            for kq in range(M):
                for kr in range(M):
                    # Precompute tn for all 13 vectors? Faster!
                    # Just compute on the fly for the 13 vectors:
                    v_val = {}
                    # 1-coord vectors
                    v_val[(1, 0, 0)] = tn[kp]
                    v_val[(0, 1, 0)] = tn[kq]
                    v_val[(0, 0, 1)] = tn[kr]
                    # 2-coord vectors
                    v_val[(1, 1, 0)] = tn[(kp + kq) % M]
                    v_val[(1, -1, 0)] = tn[(kp - kq) % M]
                    v_val[(1, 0, 1)] = tn[(kp + kr) % M]
                    v_val[(1, 0, -1)] = tn[(kp - kr) % M]
                    v_val[(0, 1, 1)] = tn[(kq + kr) % M]
                    v_val[(0, 1, -1)] = tn[(kq - kr) % M]
                    # 3-coord vectors
                    v_val[(1, 1, 1)] = tn[(kp + kq + kr) % M]
                    v_val[(1, 1, -1)] = tn[(kp + kq - kr) % M]
                    v_val[(1, -1, 1)] = tn[(kp - kq + kr) % M]
                    v_val[(1, -1, -1)] = tn[(kp - kq - kr) % M]

                    hit_any = False
                    for qi, (v1, v2, v3, v4) in enumerate(q_vecs):
                        if is_admissible_4(v_val[v1], v_val[v2], v_val[v3], v_val[v4], ell):
                            q_pass_counts[qi] += 1
                            hit_any = True
                    if hit_any:
                        any_pass_count += 1

        max_q_p = max(q_pass_counts) / total
        min_q_p = min(q_pass_counts) / total
        avg_q_p = sum(q_pass_counts) / (len(surviving) * total)
        for qi in range(len(surviving)):
            cum_union_bound[qi] *= q_pass_counts[qi] / total
        ub_sum = sum(cum_union_bound)

        # Also check per-orbit single-quadruple probability (all Q in same orbit have same P_ell(Q))
        orb_ps = []
        for rep, qs in orbit_list:
            qi0 = surviving.index(qs[0])
            orb_ps.append(f"{q_pass_counts[qi0]}/{total}({q_pass_counts[qi0]/total:.4f})")

        print(f"ell={ell:2d} (M={M:2d}, M^3={total:5d}): "
              f"P_ell(ANY_76)={any_pass_count:5d}/{total} ({any_pass_count/total:.4%}) | "
              f"max_Q P_ell(Q)={max_q_p:.4f} | sum_Q prod P(Q)={ub_sum:.6e}")
        print(f"       per-orbit P_ell(single Q): {', '.join(orb_ps)}")


if __name__ == "__main__":
    main()
