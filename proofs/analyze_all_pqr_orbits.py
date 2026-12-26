#!/usr/bin/env python3
"""
EXHAUSTIVE CLASSIFICATION & ELIMINATION OF ALL ORBITS OF SQUARE-FREE e = p * q * r (omega(e) = 3)!!

Represent each Gaussian factor z of (p*q*r)^2 (0 < Q < P) by a canonical vector
v in {-1, 0, +1}^3 / {+-1}, v != (0,0,0), where:
  v_i = +1 means pi_i^2 | z   (contributes +theta_i to 2*arg(z))
  v_i = -1 means pibar_i^2 | z (contributes -theta_i to 2*arg(z))
  v_i =  0 means p_i | z      (contributes 0 to 2*arg(z))
So D(v) / e^2 = |sin(v_1 * a + v_2 * b + v_3 * c)|,
where a, b, c are double rational angles (u=tan(a/2), v=tan(b/2), w=tan(c/2) in Q, 1+u^2=sq, etc.)!

Step 1: Enumerate all 13 canonical vectors.
Step 2: Enumerate all C(13, 4) = 715 quadruples {v1, v2, v3, v4}.
Step 3: Filter by:
  (a) Prime Lemma: in each coordinate i in {0,1,2}, at most ONE vector has v_i == 0.
  (b) Theorem 3 (Conjugate-Triple Obstruction): no 3 vectors form {A+B, A-B, A} (mod global +-1)
      for any nonzero A, B in {-1,0,+1}^3 with disjoint supports!
      Wait: check! Does Theorem 3 forbid {A+B, A-B, A} for ANY disjoint-support A, B?!
      YES!! Because A has angle alpha = sum_{i in supp(A)} v_i theta_i (rational double angle!)
      and B has angle beta = sum_{j in supp(B)} v_j theta_j (rational double angle!),
      so {A+B, A-B, A} has sines {|sin(alpha+beta)|, |sin(alpha-beta)|, |sin(alpha)|}!!
      THAT ALSO KILLS WEIGHT-1 VECTORS LIKE {(+,+,+), (+,-,-), (+,0,0)} WITH A=(+,0,0), B=(0,+,+)!!
  (c) Theorem 4 (All-4-Primitive Obstruction): not {(+,+,+), (+,+,-), (+,-,+), (-,+,+)}.
Step 4: Group all surviving quadruples into orbits under the hyperoctahedral group B_3 (order 48:
        permutations of the 3 primes * independent sign flips of each prime)!
Step 5: For EVERY surviving orbit, check whether ANY angle eliminates linearly (2x2 determinant)
        and analyze the resulting algebraic curve / surface!
"""

from __future__ import annotations

import itertools
import sympy as sp


def canon_vec(v: tuple[int, int, int]) -> tuple[int, int, int]:
    for x in v:
        if x != 0:
            return v if x > 0 else (-v[0], -v[1], -v[2])
    return v


def all_13_vectors() -> list[tuple[int, int, int]]:
    vecs = set()
    for v in itertools.product([-1, 0, 1], repeat=3):
        if v == (0, 0, 0):
            continue
        vecs.add(canon_vec(v))
    return sorted(vecs)


def has_conjugate_triple(quad: tuple[tuple[int, int, int], ...]) -> bool:
    """
    Check if any 3 vectors {u1, u2, u3} in quad (with appropriate +- signs) satisfy:
      u1 + u2 = 2 * u3  (equivalently u1 = A + B, u2 = A - B, u3 = A with A, B nonzero!)
    Wait: check! If u1, u2, u3 in {-1, 0, 1}^3 satisfy u1 + u2 = 2*u3 (as vectors in Z^3!),
    let A = u3 (nonzero) and B = (u1 - u2)/2 (nonzero since u1 != u2!).
    Check that B in {-1, 0, 1}^3: since u1, u2, u3 in {-1, 0, 1}:
      - if u3_i = +1, then u1_i + u2_i = 2 => u1_i = u2_i = +1 => B_i = 0!
      - if u3_i = -1, then u1_i + u2_i = -2 => u1_i = u2_i = -1 => B_i = 0!
      - if u3_i =  0, then u1_i + u2_i = 0 => {u1_i, u2_i} = {+1, -1} (or {0,0}) => B_i in {-1, 0, +1}!
    SO u1 + u2 = 2*u3 IN Z^3 AUTOMATICALLY GUARANTEES DISJOINT SUPPORTS OF A AND B AND
    u1 = A + B, u2 = A - B, u3 = A WITH A, B NONTRIVIAL RATIONAL DOUBLE ANGLES!!
    """
    for triple in itertools.combinations(quad, 3):
        # Try each element as u3, and all sign flips for u1, u2
        for idx3 in range(3):
            u3 = triple[idx3]
            others = [triple[k] for k in range(3) if k != idx3]
            for s1 in (1, -1):
                for s2 in (1, -1):
                    v1 = tuple(s1 * x for x in others[0])
                    v2 = tuple(s2 * x for x in others[1])
                    if all(v1[c] + v2[c] == 2 * u3[c] for c in range(3)):
                        return True
    return False


def b3_orbit_canon(quad: tuple[tuple[int, int, int], ...]) -> tuple[tuple[int, int, int], ...]:
    best = None
    for perm in itertools.permutations(range(3)):
        for signs in itertools.product([1, -1], repeat=3):
            img = tuple(sorted(
                canon_vec(tuple(signs[k] * v[perm[k]] for k in range(3)))
                for v in quad
            ))
            if best is None or img < best:
                best = img
    assert best is not None
    return best


def main() -> None:
    vecs = all_13_vectors()
    print(f"Total canonical Gaussian vectors for e = p*q*r: {len(vecs)}")

    all_quads = list(itertools.combinations(vecs, 4))
    print(f"Total quadruples C(13,4): {len(all_quads)}")

    after_prime = []
    for q in all_quads:
        if all(sum(1 for v in q if v[c] == 0) <= 1 for c in range(3)):
            after_prime.append(q)
    print(f"After Prime Lemma (<=1 zero per coord): {len(after_prime)}")

    after_thm3 = [q for q in after_prime if not has_conjugate_triple(q)]
    print(f"After Theorem 3 (Conjugate-Triple Obstruction): {len(after_thm3)}")

    # Group into B_3 orbits!
    orbits: dict[tuple, list] = {}
    for q in after_thm3:
        c = b3_orbit_canon(q)
        orbits.setdefault(c, []).append(q)

    print(f"\nTOTAL SURVIVING B_3 ORBITS (before Theorem 4): {len(orbits)} !!")
    for idx, (orb, members) in enumerate(sorted(orbits.items()), 1):
        # Count zeros per vector
        weights = sorted(sum(1 for x in v if x != 0) for v in orb)
        is_all_prim = (weights == [3, 3, 3, 3])
        tag = "  <-- KILLED BY THEOREM 4 (ALL-4-PRIMITIVE)!!" if is_all_prim else ""
        print(f"  Orbit {idx} (size {len(members):2d}, weights={weights}): {orb}{tag}")


if __name__ == "__main__":
    main()
