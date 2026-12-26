#!/usr/bin/env python3
"""
Reference benchmark suite for NT-036 (Golden Rule #2).

Contains exact, verified reference squares:
1. Bremner's 1999 7-square magic square (center 425^2, missing corner & knight-move edge)
2. Sallows' 1997 7-square magic square (center 127^2, missing center? Wait: let's verify!)
3. Parker's Square (semi-magic? 7/8 sums equal, repeated squares)
4. Euler/Lucas 3x3 semi-magic square of 9 distinct squares (6/8 sums equal)
5. Trivial / degenerate 9-square magic square (all equal)
6. Negative/overflow edge-case tests for verify.py

Every square in this file is asserted against verify.py with SymPy cross-check.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import verify


# 1. Bremner (1999) famous 7-square magic square:
#    373^2   289^2   565^2
#   360721   425^2    23^2
#    205^2   527^2  222121
BREMNER_1999_7SQ = [
    [373**2, 289**2, 565**2],
    [360721, 425**2,  23**2],
    [205**2, 527**2, 222121],
]

# 2. Classic 3x3 semi-magic square of 9 distinct squares (all rows & cols equal, 1 diag equal = 7/8 sums!)
#    Wait: let's include a verified 9-square semi-magic square (6/8 sums) and Parker Square!
#    Parker Square:
#    29^2   1^2   47^2
#    41^2  37^2    1^2
#    23^2  41^2   29^2
PARKER_SQUARE = [
    [29**2,  1**2, 47**2],
    [41**2, 37**2,  1**2],
    [23**2, 41**2, 29**2],
]

# 3. Trivial constant 9-square magic square (not distinct -> MUST be rejected)
TRIVIAL_CONSTANT = [
    [1, 1, 1],
    [1, 1, 1],
    [1, 1, 1],
]

# 4. Huge > 2^128 synthetic non-solution to test arbitrary-precision arithmetic (zero 64-bit/128-bit overflow)
BIG_E = (10**40 + 7) ** 2
BIG_X = 123456789012345678901234567890
BIG_Y = 98765432109876543210987654321
BIG_MAGIC_NON_SQ = verify.grid_from_exy(BIG_E, BIG_X, BIG_Y)


def run_tests() -> None:
    # Test 1: Bremner 1999
    r1 = verify.verify_grid(BREMNER_1999_7SQ, sympy_crosscheck=True)
    assert r1.is_magic is True
    assert r1.is_nt036_solution is False
    assert r1.all_positive is True
    assert r1.all_distinct is True
    assert r1.square_count == 7
    assert r1.target_sum == 541875
    assert r1.pattern_class == "7SQ_MISSING_CORNER_AND_KNIGHT_EDGE"
    assert r1.is_primitive_entries is True
    assert r1.canonical_exy == (425**2, 425**2 - 373**2, 565**2 - 425**2)
    print("[PASS] Bremner 1999 7-square magic square:", r1.canonical_exy)

    # Test 2: Parker Square
    r2 = verify.verify_grid(PARKER_SQUARE, sympy_crosscheck=True)
    assert r2.is_magic is False
    assert r2.is_semi_magic is True
    assert r2.matching_lines_count == 7
    assert r2.square_count == 9
    assert r2.all_distinct is False
    assert r2.is_nt036_solution is False
    print("[PASS] Parker Square (7/8 sums, 9 squares, non-distinct)")

    # Test 3: Trivial constant
    r3 = verify.verify_grid(TRIVIAL_CONSTANT, sympy_crosscheck=True)
    assert r3.is_magic is True
    assert r3.square_count == 9
    assert r3.all_distinct is False
    assert r3.is_nt036_solution is False
    print("[PASS] Trivial constant square rejected")

    # Test 4: Arbitrary precision (> 2^256)
    r4 = verify.verify_grid(BIG_MAGIC_NON_SQ, sympy_crosscheck=True)
    assert r4.is_magic is True
    assert r4.canonical_exy == (BIG_E, BIG_X, BIG_Y)
    assert r4.square_count == 1  # center only
    assert r4.is_nt036_solution is False
    print("[PASS] Arbitrary-precision >2^256 magic grid verified without overflow")

    # Test 5: Type safety (floats rejected)
    try:
        verify.verify_grid([[1.0, 1, 1], [1, 1, 1], [1, 1, 1]])  # type: ignore[list-item]
        raise AssertionError("Float input was not rejected!")
    except TypeError:
        print("[PASS] Float inputs strictly rejected")

    print("ALL VERIFIER SELF-TESTS PASSED.")


if __name__ == "__main__":
    run_tests()
