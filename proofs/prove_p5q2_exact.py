#!/usr/bin/env python3
"""
Exact resultant solver for Theorem 11: e = p^5 * q^2 (all 8 remaining blocks: k in 1..4, m in {+1, -1})!
100% exact over Z[u, v] using SymPy resultant + exact rational root certification.
"""

from __future__ import annotations

import multiprocessing as mp
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from prove_pa_q2_parallel import solve_block


if __name__ == "__main__":
    n_workers = int(sys.argv[1]) if len(sys.argv) > 1 else 2
    tasks_52 = [(5, 2, k, m) for k in (1, 2, 3, 4) for m in (1, -1)]
    print(f"=== EXACT RESULTANT SOLVER: e = p^5 * q^2 (8 blocks, 384 systems, workers={n_workers}) ===", flush=True)
    total_zr = 0
    total_hits = 0
    with mp.Pool(n_workers) as pool:
        for task, zr, hits, dt in pool.imap_unordered(solve_block, tasks_52):
            total_zr += zr
            total_hits += len(hits)
            print(f"  e = p^{task[0]}*q^{task[1]} (k={task[2]}, m={task[3]:+d}): zero_res={zr}, hits={len(hits)} ({dt:.1f}s)", flush=True)
            if hits:
                print("   HITS:", hits, flush=True)
    print(f"SUMMARY e = p^5 * q^2: total_zero_res={total_zr}, total_nondeg_hits={total_hits}", flush=True)
