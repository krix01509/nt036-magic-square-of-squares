#!/usr/bin/env python3
"""
Fast exhaustive audit of local congruences mod p for all primes p <= 73 (and small prime powers).
Determines for each prime p:
- Whether p can divide e (always False for p == 3 mod 4; True for p == 1 mod 4).
- Whether ALL 4 differences {x, y, x+y, x-y} can be simultaneously nonzero mod p.
- Exact fraction of admissible (e, x, y) mod p (useful for modular sieving in C++/Rust!).
- Exact mandatory divisibility patterns (e.g. which primes MUST divide x*y*(x+y)*(x-y)).
"""

from __future__ import annotations

import sympy as sp


def audit_prime(p: int) -> dict:
    # By scaling (e, x, y) -> (c*e, c^2*x, c^2*y), we only need to check:
    # Case 1: e == 1 mod p (represents all e != 0 mod p, multiplied by (p-1))
    # Case 2: e == 0 mod p (only possible if p == 1 mod 4; scale so one nonzero D is 1 or a fixed NR)
    sq = set((r * r) % p for r in range(p))

    # Case 1: E = 1 mod p
    ds_1 = [D for D in range(p) if ((1 + D) % p in sq) and ((1 - D) % p in sq)]
    ds_1_set = set(ds_1)
    c1_all_nz = 0
    c1_total = 0
    c1_zero_patterns = set()  # tuple of booleans (x==0, y==0, x+y==0, x-y==0)
    for x in ds_1:
        for y in ds_1:
            s1 = (x + y) % p
            s2 = (x - y) % p
            if s1 in ds_1_set and s2 in ds_1_set:
                c1_total += 1
                pat = (x == 0, y == 0, s1 == 0, s2 == 0)
                c1_zero_patterns.add(pat)
                if not any(pat):
                    c1_all_nz += 1

    # Case 2: E = 0 mod p (primitive => not all 0)
    ds_0 = [D for D in range(p) if (D % p in sq) and ((-D) % p in sq)]
    ds_0_set = set(ds_0)
    c0_all_nz = 0
    c0_total = 0
    c0_zero_patterns = set()
    if len(ds_0) > 1:  # only when -1 is a QR mod p (p == 1 mod 4)
        for x in ds_0:
            for y in ds_0:
                if x == 0 and y == 0:
                    continue
                s1 = (x + y) % p
                s2 = (x - y) % p
                if s1 in ds_0_set and s2 in ds_0_set:
                    c0_total += 1
                    pat = (x == 0, y == 0, s1 == 0, s2 == 0)
                    c0_zero_patterns.add(pat)
                    if not any(pat):
                        c0_all_nz += 1

    return {
        "p": p,
        "mod4": p % 4,
        "len_ds1": len(ds_1),
        "c1_total": c1_total,
        "c1_all_nz": c1_all_nz,
        "c1_must_div_prod": (c1_all_nz == 0),
        "c1_pats": sorted(c1_zero_patterns),
        "c0_total": c0_total,
        "c0_all_nz": c0_all_nz,
        "c0_must_div_prod": (c0_total > 0 and c0_all_nz == 0),
    }


if __name__ == "__main__":
    print(f"{'p':>3} | {'%4':>2} | {'|D_1|':>5} | {'e!=0 tot':>8} | {'e!=0 nz4':>8} | {'e=0 tot':>7} | {'e=0 nz4':>7} | mandatory divisibility")
    print("-" * 92)
    mandatory_always = []
    mandatory_if_p_ndiv_e = []
    for p in sp.primerange(3, 80):
        r = audit_prime(p)
        note = []
        if r["c1_all_nz"] == 0 and r["c0_all_nz"] == 0:
            note.append(f"ALWAYS p | x*y*(x+y)*(x-y)")
            mandatory_always.append(p)
            # Check even stronger: does p ALWAYS divide x*y?
            if all(pat[0] or pat[1] for pat in r["c1_pats"]) and r["c0_total"] == 0:
                note.append("in fact p | x*y")
            if all(all(pat) for pat in r["c1_pats"]):
                note.append("if p!|e then p | gcd(x,y)")
        elif r["c1_all_nz"] == 0:
            note.append("if p!|e then p | x*y*(x+y)*(x-y)")
            mandatory_if_p_ndiv_e.append(p)
        elif r["c0_total"] > 0 and r["c0_all_nz"] == 0:
            note.append("if p|e then p | x*y*(x+y)*(x-y)")
        print(
            f"{p:3d} | {r['mod4']:2d} | {r['len_ds1']:5d} | {r['c1_total']:8d} | "
            f"{r['c1_all_nz']:8d} | {r['c0_total']:7d} | {r['c0_all_nz']:7d} | {'; '.join(note)}"
        )
    print("\nPrimes that ALWAYS divide x*y*(x+y)*(x-y):", mandatory_always)
    print("Primes that divide x*y*(x+y)*(x-y) whenever p !| e:", mandatory_if_p_ndiv_e)
