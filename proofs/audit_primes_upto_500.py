#!/usr/bin/env python3
"""
Check all primes up to 500 to find the COMPLETE set of primes p where
p MUST divide x*y*(x+y)*(x-y) (either always, or whenever p !| e).
"""
from __future__ import annotations
import sympy as sp

def check_prime_fast(p: int) -> tuple[bool, bool, bool]:
    # Returns (has_nz4_when_e_ne_0, has_nz4_when_e_eq_0, p_always_divides_xy_when_e_ne_0)
    sq = [False] * p
    for r in range(p):
        sq[(r * r) % p] = True

    # Case e != 0 (scale to E = 1)
    ds1 = [D for D in range(1, p) if sq[(1 + D) % p] and sq[(1 - D) % p]]
    in_ds1 = [False] * p
    for D in ds1:
        in_ds1[D] = True

    has_nz4_e1 = False
    has_x_ne_0_y_ne_0_e1 = False
    for x in ds1:
        for y in ds1:
            s1 = (x + y) % p
            s2 = (x - y) % p
            if (s1 == 0 or in_ds1[s1]) and (s2 == 0 or in_ds1[s2]):
                has_x_ne_0_y_ne_0_e1 = True
                if s1 != 0 and s2 != 0:
                    has_nz4_e1 = True
                    break
        if has_nz4_e1:
            break

    has_nz4_e0 = False
    if p % 4 == 1:
        ds0 = [D for D in range(1, p) if sq[D] and sq[p - D]]
        in_ds0 = [False] * p
        for D in ds0:
            in_ds0[D] = True
        for x in ds0:
            for y in ds0:
                s1 = (x + y) % p
                s2 = (x - y) % p
                if s1 != 0 and s2 != 0 and in_ds0[s1] and in_ds0[s2]:
                    has_nz4_e0 = True
                    break
            if has_nz4_e0:
                break

    return has_nz4_e1, has_nz4_e0, (not has_x_ne_0_y_ne_0_e1)

always_div_prod = []
div_prod_if_p_ndiv_e = []
always_div_xy_if_p_ndiv_e = []

for p in sp.primerange(3, 500):
    nz1, nz0, div_xy = check_prime_fast(p)
    if not nz1 and not nz0:
        always_div_prod.append(p)
    elif not nz1:
        div_prod_if_p_ndiv_e.append(p)
    if div_xy:
        always_div_xy_if_p_ndiv_e.append(p)

print("Primes <= 500 that ALWAYS divide x*y*(x+y)*(x-y):", always_div_prod)
print("Primes <= 500 that divide x*y*(x+y)*(x-y) whenever p !| e:", div_prod_if_p_ndiv_e)
print("Primes <= 500 that ALWAYS divide x*y whenever p !| e:", always_div_xy_if_p_ndiv_e)
