#!/usr/bin/env python3
"""
End-to-End Reproducible Verification & Audit Suite for NT-036 Research.

Verifies all 3 Golden Rules automatically:
  - Golden Rule #1: Independent exact-arithmetic verifier (verify.py + sympy) and unit tests.
  - Golden Rule #2: Non-regression tests on every compiled C++20 search engine.
  - Golden Rule #3: Re-execution of all fast symbolic/2-descent/exact-rational theorem certificates
                    (Theorems 1, 2, 3, 4-Strong, 5, 10, 12, 14, 15, 16, 17 + local audits).
"""

from __future__ import annotations

import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def run_step(label: str, cmd: list[str], expect_substring: str | None = None, expected_rc: int = 0) -> float:
    t0 = time.perf_counter()
    proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
    dt = time.perf_counter() - t0
    if proc.returncode != expected_rc:
        print(f"[FAIL] {label} (exit={proc.returncode}, expected={expected_rc}, {dt:.2f}s)")
        print("STDOUT:", proc.stdout[-1000:])
        print("STDERR:", proc.stderr[-1000:])
        sys.exit(1)
    combined = proc.stdout + "\n" + proc.stderr
    if expect_substring is not None and expect_substring not in combined:
        print(f"[FAIL] {label}: expected substring {expect_substring!r} not found! ({dt:.2f}s)")
        print("STDOUT:", proc.stdout[-1000:])
        sys.exit(1)
    print(f"[PASS] {label:<62s} ({dt:6.2f}s)")
    return dt


def main() -> None:
    print("=============================================================================")
    print("NT-036 FULL REPRODUCIBLE AUDIT SUITE (GOLDEN RULES #1, #2, #3)")
    print("=============================================================================")
    total_t = 0.0

    print("\n--- GOLDEN RULE #1: EXACT ARITHMETIC VERIFIER ---")
    total_t += run_step("Unit test suite (tests/test_verify.py)", [sys.executable, str(ROOT / "tests/test_verify.py")])
    total_t += run_step(
        "CLI --sympy cross-check on Bremner 1999 (e=425)",
        [sys.executable, str(ROOT / "verify.py"), "--e-root-xy", "425", "41496", "138600", "--sympy"],
        "7SQ_MISSING_CORNER_AND_KNIGHT_EDGE",
        expected_rc=2,
    )
    total_t += run_step(
        "CLI --sympy cross-check on NonSq 6-sq (E=25345)",
        [sys.executable, str(ROOT / "verify.py"), "--exy", "25345", "13464", "10920", "--sympy"],
        "6/9 squares, FULL MAGIC",
        expected_rc=2,
    )

    print("\n--- GOLDEN RULE #2: C++20 ENGINE NON-REGRESSION TESTS ---")
    total_t += run_step(
        "nt036_engine_v2 7sq (recovers Bremner E=180625=425^2)",
        [str(ROOT / "nt036_engine_v2"), "7sq", "1000", "4"],
        "E=180625",
    )
    total_t += run_step(
        "nt036_pell_7iv (recovers Bremner h=527, e=425)",
        [str(ROOT / "nt036_pell_7iv"), "1000", "4", "4"],
        "h=527 e=425",
    )
    total_t += run_step(
        "nt036_pell_7iii --selftest",
        [str(ROOT / "nt036_pell_7iii"), "--selftest"],
        "SELFTEST PASS",
    )
    total_t += run_step(
        "nt036_8sq_center nonsq6 (recovers E=25345)",
        [str(ROOT / "nt036_8sq_center"), "nonsq6", "50000", "4"],
        "E=25345",
    )
    total_t += run_step(
        "nt036_ts_7iv_fast (recovers Bremner E=180625 at M=40)",
        [str(ROOT / "nt036_ts_7iv_fast"), "40", "4"],
        "E=180625",
    )
    total_t += run_step(
        "proofs/verify_7v_7vi_param.py (symbolic 7.V + 7.VI check)",
        [sys.executable, str(ROOT / "proofs/verify_7v_7vi_param.py")],
    )
    total_t += run_step(
        "nt036_ts_7v_7vi smoke test (M=20)",
        [str(ROOT / "nt036_ts_7v_7vi"), "20", "4"],
        "[DONE] 8-Prime Unified 7.V + 7.VI M=20",
    )

    print("\n--- GOLDEN RULE #3: MACHINE-CERTIFIED THEOREM CERTIFICATES ---")
    proofs = [
        ("Local congruences & Prime Lemma (audit_local_and_pq.py)", "proofs/audit_local_and_pq.py"),
        ("Theorem 2: e = p*q real inequalities", "proofs/prove_pq_and_omega2.py"),
        ("Theorem 3: Conjugate-Triple Obstruction (4 rank-0 ECs)", "proofs/verify_conjugate_triple_theorem.py"),
        ("Theorem 4-Strong: Multiplicative-Quadruple (E_1, E_pqr)", "proofs/verify_strong_theorem4.py"),
        ("Theorem 5: Multiplicative-Triple (E_add1, E_add2)", "proofs/verify_multiplicative_triple_theorem.py"),
        ("Theorem 10: NonSq Pseudo-Square 12-Prime QR Obstruction", "proofs/audit_nonsq_E_qr_obstruction.py"),
        ("Theorem 12: Rank-1 Subgroup Triples (52 triples, k3<=8)", "proofs/prove_rank1_triples.py"),
        ("Theorem 14: Explicit Mod-56 18.75% Density for e=pqr", "proofs/verify_theorem14_pqr_density.py"),
        ("Theorem 15: Universal Zero-Density (3-Pair + exact e=pqr)", "proofs/verify_theorem15_zero_density.py"),
        ("Theorem 16: Universal Zero-Density (ALL 12 >=7-sq orbits)", "proofs/verify_theorem16_7sq_zero_density.py"),
        ("Theorem 17a: Elementary Mod-56 Infinite-Exp omega(e)=2", "proofs/verify_theorem17_omega2_infinite_exp.py"),
        ("Theorem 17b: Full 95% (19/20) Infinite-Exp omega(e)=2", "proofs/verify_theorem17_95pct.py"),
    ]
    for label, rel in proofs:
        total_t += run_step(label, [sys.executable, str(ROOT / rel)])

    print("\n=============================================================================")
    print(f"ALL AUDIT CHECKS PASSED 100% ({len(proofs)} theorems + 6 engines + verifier) in {total_t:.1f}s!")
    print("=============================================================================")


if __name__ == "__main__":
    main()
