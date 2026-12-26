#!/usr/bin/env python3
"""
Independent exact-arithmetic verifier for NT-036 (3x3 magic square of distinct perfect squares).

Golden Rule #1:
- Arbitrary-precision Python integers only (zero floats, zero 64-bit overflow).
- Independent cross-check with sympy.Integer / exact arithmetic when requested.
- Verifies:
  1. Exact perfect squares (math.isqrt(n)**2 == n, n >= 0)
  2. Strict positivity (> 0) and pairwise distinctness (9 distinct values)
  3. Exact equality of all 8 sums (3 rows, 3 cols, 2 diagonals)
  4. Primitivity (gcd == 1) and canonical (E, x, y) parameterization
  5. Exact D4-orbit classification of near-misses (7-square, 8-square, semi-magic, hourglass)
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from dataclasses import dataclass, asdict
from typing import Iterable, List, Optional, Sequence, Tuple


def is_exact_square(n: int) -> bool:
    if not isinstance(n, int) or isinstance(n, bool):
        raise TypeError(f"Expected exact int, got {type(n).__name__}")
    if n < 0:
        return False
    r = math.isqrt(n)
    return r * r == n


def exact_isqrt_if_square(n: int) -> Optional[int]:
    if not isinstance(n, int) or isinstance(n, bool):
        raise TypeError(f"Expected exact int, got {type(n).__name__}")
    if n < 0:
        return None
    r = math.isqrt(n)
    return r if r * r == n else None


def normalize_grid(grid: Sequence[Sequence[int]] | Sequence[int]) -> List[List[int]]:
    """Convert a 9-element flat sequence or 3x3 nested sequence into a validated 3x3 list of ints."""
    if len(grid) == 9 and not isinstance(grid[0], (list, tuple)):
        flat = list(grid)  # type: ignore[arg-type]
        mat = [flat[0:3], flat[3:6], flat[6:9]]
    elif len(grid) == 3 and all(isinstance(row, (list, tuple)) and len(row) == 3 for row in grid):
        mat = [list(row) for row in grid]  # type: ignore[union-attr]
    else:
        raise ValueError("Input must be a 3x3 grid or a flat 9-element sequence.")

    for r in range(3):
        for c in range(3):
            v = mat[r][c]
            if not isinstance(v, int) or isinstance(v, bool):
                raise TypeError(f"Cell ({r},{c}) is not an exact int: {v!r}")
    return mat


def grid_from_exy(E: int, x: int, y: int) -> List[List[int]]:
    """Construct canonical 3x3 magic square from (E, x, y)."""
    return [
        [E - x,     E + x - y, E + y    ],
        [E + x + y, E,         E - x - y],
        [E - y,     E - x + y, E + x    ],
    ]


def _d4_transforms(coords: Iterable[Tuple[int, int]]) -> List[Tuple[Tuple[int, int], ...]]:
    """Return all 8 dihedral D4 images of a set of coordinates on the 3x3 grid."""
    pts = list(coords)
    images = []
    for rot in range(4):
        cur = []
        for r, c in pts:
            rr, cc = r, c
            for _ in range(rot):
                rr, cc = cc, 2 - rr
            cur.append((rr, cc))
        images.append(tuple(sorted(cur)))
        images.append(tuple(sorted((rr, 2 - cc) for rr, cc in cur)))
    return images


def classify_non_square_orbit(non_sq_coords: List[Tuple[int, int]]) -> str:
    """Classify the pattern of non-square cells up to D4 symmetry."""
    k = len(non_sq_coords)
    if k == 0:
        return "ALL_9_SQUARES"
    if k == 1:
        r, c = non_sq_coords[0]
        if (r, c) == (1, 1):
            return "8SQ_MISSING_CENTER"
        if r in (0, 2) and c in (0, 2):
            return "8SQ_MISSING_CORNER"
        return "8SQ_MISSING_EDGE"
    if k == 2:
        canon = min(_d4_transforms(non_sq_coords))
        orbit_names = {
            ((0, 0), (1, 1)): "7SQ_MISSING_CENTER_AND_CORNER",
            ((0, 1), (1, 1)): "7SQ_MISSING_CENTER_AND_EDGE",
            ((0, 0), (2, 2)): "7SQ_MISSING_OPPOSITE_CORNERS",
            ((0, 0), (0, 2)): "7SQ_MISSING_ADJACENT_CORNERS",
            ((0, 1), (2, 1)): "7SQ_MISSING_OPPOSITE_EDGES",
            ((0, 1), (1, 0)): "7SQ_MISSING_ADJACENT_EDGES",
            ((0, 0), (0, 1)): "7SQ_MISSING_CORNER_AND_ADJ_EDGE",
            ((0, 0), (1, 2)): "7SQ_MISSING_CORNER_AND_KNIGHT_EDGE",
        }
        return orbit_names.get(canon, f"7SQ_UNKNOWN_{canon}")
    return f"{9 - k}SQ_PATTERN_{min(_d4_transforms(non_sq_coords))}"


@dataclass
class VerificationReport:
    is_nt036_solution: bool
    is_magic: bool
    is_semi_magic: bool
    matching_lines_count: int
    target_sum: int
    row_sums: List[int]
    col_sums: List[int]
    diag_sums: List[int]
    all_positive: bool
    all_nonnegative: bool
    all_distinct: bool
    distinct_count: int
    square_count: int
    square_roots: List[List[Optional[int]]]
    non_square_positions: List[Tuple[int, int]]
    pattern_class: str
    gcd_entries: int
    is_primitive_entries: bool
    canonical_exy: Optional[Tuple[int, int, int]]
    grid: List[List[int]]


def verify_grid(
    grid: Sequence[Sequence[int]] | Sequence[int],
    sympy_crosscheck: bool = False,
) -> VerificationReport:
    """Perform complete exact verification of a 3x3 integer grid."""
    mat = normalize_grid(grid)
    flat = [mat[r][c] for r in range(3) for c in range(3)]

    row_sums = [sum(mat[r]) for r in range(3)]
    col_sums = [mat[0][c] + mat[1][c] + mat[2][c] for c in range(3)]
    diag_sums = [
        mat[0][0] + mat[1][1] + mat[2][2],
        mat[0][2] + mat[1][1] + mat[2][0],
    ]
    all_8 = row_sums + col_sums + diag_sums
    # Most frequent line sum (equals 3 * center whenever all 8 lines agree)
    target_sum = max(set(all_8), key=lambda s: (all_8.count(s), s == 3 * mat[1][1]))

    is_semi_magic = len(set(row_sums + col_sums)) == 1
    is_magic = len(set(all_8)) == 1
    matching_lines_count = sum(1 for s in all_8 if s == target_sum)

    all_positive = all(v > 0 for v in flat)
    all_nonnegative = all(v >= 0 for v in flat)
    distinct_count = len(set(flat))
    all_distinct = distinct_count == 9

    roots: List[List[Optional[int]]] = [[None] * 3 for _ in range(3)]
    non_sq_pos: List[Tuple[int, int]] = []
    sq_count = 0

    for r in range(3):
        for c in range(3):
            rt = exact_isqrt_if_square(mat[r][c])
            roots[r][c] = rt
            if rt is not None:
                sq_count += 1
            else:
                non_sq_pos.append((r, c))

    if sympy_crosscheck:
        import sympy as sp
        for r in range(3):
            for c in range(3):
                v = sp.Integer(mat[r][c])
                sp_is_sq = (v >= 0) and (sp.integer_nthroot(v, 2)[1])
                if sp_is_sq != (roots[r][c] is not None):
                    raise AssertionError(f"SymPy mismatch at ({r},{c}) for {mat[r][c]}")
        sp_all8 = [
            sum(sp.Integer(x) for x in mat[r]) for r in range(3)
        ] + [
            sp.Integer(mat[0][c]) + sp.Integer(mat[1][c]) + sp.Integer(mat[2][c]) for c in range(3)
        ] + [
            sp.Integer(mat[0][0]) + sp.Integer(mat[1][1]) + sp.Integer(mat[2][2]),
            sp.Integer(mat[0][2]) + sp.Integer(mat[1][1]) + sp.Integer(mat[2][0]),
        ]
        if (len(set(sp_all8)) == 1) != is_magic:
            raise AssertionError("SymPy magic-sum mismatch")

    g = 0
    for v in flat:
        g = math.gcd(g, abs(v))

    canonical_exy: Optional[Tuple[int, int, int]] = None
    if is_magic:
        E = mat[1][1]
        x = E - mat[0][0]
        y = mat[0][2] - E
        expected = grid_from_exy(E, x, y)
        if expected != mat:
            raise AssertionError(
                f"Internal algebraic inconsistency: magic grid {mat} != grid_from_exy({E},{x},{y})"
            )
        canonical_exy = (E, x, y)

    is_solution = bool(
        is_magic and all_positive and all_distinct and sq_count == 9
    )

    return VerificationReport(
        is_nt036_solution=is_solution,
        is_magic=is_magic,
        is_semi_magic=is_semi_magic,
        matching_lines_count=matching_lines_count,
        target_sum=target_sum,
        row_sums=row_sums,
        col_sums=col_sums,
        diag_sums=diag_sums,
        all_positive=all_positive,
        all_nonnegative=all_nonnegative,
        all_distinct=all_distinct,
        distinct_count=distinct_count,
        square_count=sq_count,
        square_roots=roots,
        non_square_positions=non_sq_pos,
        pattern_class=classify_non_square_orbit(non_sq_pos),
        gcd_entries=g,
        is_primitive_entries=(g == 1),
        canonical_exy=canonical_exy,
        grid=mat,
    )


def format_report(rep: VerificationReport) -> str:
    lines = []
    status = "VALID NT-036 SOLUTION (9 DISTINCT POSITIVE SQUARES, FULL MAGIC)" if rep.is_nt036_solution else (
        f"NEAR-MISS / PARTIAL ({rep.square_count}/9 squares, "
        f"{'FULL MAGIC' if rep.is_magic else ('SEMI-MAGIC' if rep.is_semi_magic else f'{rep.matching_lines_count}/8 lines')}, "
        f"{rep.pattern_class})"
    )
    lines.append(f"Status: {status}")
    lines.append(f"Positive: {rep.all_positive} | Distinct: {rep.all_distinct} ({rep.distinct_count}/9) | gcd: {rep.gcd_entries} (primitive={rep.is_primitive_entries})")
    lines.append(f"Row sums:  {rep.row_sums}")
    lines.append(f"Col sums:  {rep.col_sums}")
    lines.append(f"Diag sums: {rep.diag_sums} (3*center = {rep.target_sum})")
    if rep.canonical_exy is not None:
        lines.append(f"Canonical (E, x, y) = {rep.canonical_exy}")
    lines.append("Grid:")
    for r in range(3):
        row_str = []
        for c in range(3):
            v = rep.grid[r][c]
            rt = rep.square_roots[r][c]
            if rt is not None:
                row_str.append(f"{rt}^2 ({v})")
            else:
                row_str.append(f"[{v}]")
        lines.append("  " + " | ".join(row_str))
    return "\n".join(lines)


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Exact verifier for NT-036 3x3 magic squares of squares.")
    parser.add_argument("--grid", nargs=9, type=int, help="9 integer entries in row-major order.")
    parser.add_argument("--roots", nargs=9, type=int, help="9 integer roots (will be squared) in row-major order.")
    parser.add_argument("--exy", nargs=3, type=int, metavar=("E", "X", "Y"), help="Canonical (E, x, y) parameters.")
    parser.add_argument("--e-root-xy", nargs=3, type=int, metavar=("e", "X", "Y"), help="Center root e (E=e^2) and (x, y).")
    parser.add_argument("--sympy", action="store_true", help="Enable independent SymPy cross-check.")
    parser.add_argument("--json", action="store_true", help="Output JSON report.")
    parser.add_argument("--stdin-exy", action="store_true", help="Read lines of 'E x y' from stdin and verify each.")
    args = parser.parse_args(argv)

    if args.stdin_exy:
        found = 0
        count = 0
        for line in sys.stdin:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            parts = line.split()
            if len(parts) == 3:
                E, x, y = int(parts[0]), int(parts[1]), int(parts[2])
                mat = grid_from_exy(E, x, y)
            elif len(parts) == 9:
                mat = normalize_grid([int(p) for p in parts])
            else:
                raise ValueError(f"Expected 3 or 9 integers per line, got: {line!r}")
            rep = verify_grid(mat, sympy_crosscheck=args.sympy)
            count += 1
            if rep.is_nt036_solution:
                found += 1
                print(format_report(rep))
        print(f"Verified {count} candidates; {found} valid NT-036 solutions.")
        return 0

    if args.grid is not None:
        mat = normalize_grid(args.grid)
    elif args.roots is not None:
        mat = normalize_grid([r * r for r in args.roots])
    elif args.exy is not None:
        mat = grid_from_exy(*args.exy)
    elif args.e_root_xy is not None:
        e, x, y = args.e_root_xy
        mat = grid_from_exy(e * e, x, y)
    else:
        parser.error("Provide one of --grid, --roots, --exy, --e-root-xy, or --stdin-exy.")

    rep = verify_grid(mat, sympy_crosscheck=args.sympy)
    if args.json:
        print(json.dumps(asdict(rep), indent=2))
    else:
        print(format_report(rep))
    return 0 if rep.is_nt036_solution else 2


if __name__ == "__main__":
    raise SystemExit(main())
