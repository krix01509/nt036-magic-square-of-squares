#!/usr/bin/env python3
"""
Exact resultant solver for Theorem 13: e = p^4 * q^3!
Completes ALL omega(e) <= 2 exponent pairs (a, b) with a + b <= 7 (and all min(a,b) <= 1)!

Remaining cases after Theorem 3:
  k in {1, 2, 3}   (f3 = sin(k*A + 3*B))
  m in {+1, -1, +2, -2} (f4 = sin(4*A + m*B))
Total: 12 blocks * 48 systems = 576 exact systems over Z[u, v]!
"""

from __future__ import annotations

import multiprocessing as mp
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from prove_pa_q2_parallel import solve_block


if __name__ == "__main__":
    n_workers = int(sys.argv[1]) if len(sys.argv) > 1 else 2
    tasks_43 = [(4, 3, k, m) for k in (1, 2, 3) for m in (1, -1, 2, -2)]
    print(f"=== EXACT RESULTANT SOLVER: e = p^4 * q^3 (12 blocks, 576 systems, workers={n_workers}) ===", flush=True)
    total_zr = 0
    total_hits = 0
    with mp.Pool(n_workers) as pool:
        for task, zr, hits, dt in pool.imap_unordered(solve_block, tasks_43):
            total_zr += zr
            total_hits += len(hits)
            print(f"  e = p^{task[0]}*q^{task[1]} (k={task[2]}, m={task[3]:+d}): zero_res={zr}, hits={len(hits)} ({dt:.1f}s)", flush=True)
            if hits:
                print("   HITS:", hits, flush=True)
    print(f"SUMMARY e = p^4 * q^3: total_zero_res={total_zr}, total_nondeg_hits={total_hits}", flush=True)
