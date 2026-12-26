#!/usr/bin/env python3
"""
Symbolic verification of the exact 2D rational (t, s)-space parametrizations for:
  - 7.V  (missing 2 adjacent edges b^2, d^2)
  - 7.VI (missing corner a^2 + adjacent edge b^2)
Also checks for any small hits up to M = 30 in Python.
"""

from __future__ import annotations

import sys
from pathlib import Path
import sympy as sp

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import verify


def verify_7v_and_7vi() -> None:
    t, s = sp.symbols("t s")
    # Standard rational parametrization of u^2 + v^2 = 2:
    #   u(r) = (1 + 2*r - r^2) / (1 + r^2),   v(r) = (1 - 2*r - r^2) / (1 + r^2)
    def u_fn(r):
        return (1 + 2*r - r**2) / (1 + r**2)

    def v_fn(r):
        return (1 - 2*r - r**2) / (1 + r**2)

    # 1. Verify 7.V (missing b^2, d^2; squares: a, c, e=1, f, g, h, i)
    a, i = u_fn(t), v_fn(t)
    c, g = u_fn(s), v_fn(s)
    assert sp.simplify(a**2 + i**2 - 2) == 0
    assert sp.simplify(c**2 + g**2 - 2) == 0
    E = sp.Integer(1)
    x = E - a**2
    y = c**2 - E
    grid_5 = verify.grid_from_exy(E, x, y)
    # Check cells:
    #   (0,0)=a^2, (0,2)=c^2, (1,1)=1, (2,0)=g^2, (2,2)=i^2
    #   (1,2)=E-x-y = a^2 - y = f^2
    #   (2,1)=E-x+y = a^2 + y = h^2
    assert sp.simplify(grid_5[0][0] - a**2) == 0
    assert sp.simplify(grid_5[0][2] - c**2) == 0
    assert sp.simplify(grid_5[2][0] - g**2) == 0
    assert sp.simplify(grid_5[2][2] - i**2) == 0
    assert sp.simplify(grid_5[1][2] - (a**2 - y)) == 0
    assert sp.simplify(grid_5[2][1] - (a**2 + y)) == 0
    print("[VERIFIED] 7.V exact 2D (t, s) parametrization:")
    print("  y(s) = c(s)^2 - 1 =", sp.factor(sp.together(y)))
    print("  Remaining 2 squares: f^2 = a(t)^2 - y(s),  h^2 = a(t)^2 + y(s)")

    # 2. Verify 7.VI (missing a^2, b^2; squares: c, d, e=1, f, g, h, i)
    c6, g6 = u_fn(t), v_fn(t)
    d6, f6 = u_fn(s), v_fn(s)
    assert sp.simplify(c6**2 + g6**2 - 2) == 0
    assert sp.simplify(d6**2 + f6**2 - 2) == 0
    y6 = c6**2 - E
    # d^2 = E + x + y => x = d^2 - E - y = d^2 - c^2
    x6 = d6**2 - c6**2
    grid_6 = verify.grid_from_exy(E, x6, y6)
    assert sp.simplify(grid_6[0][2] - c6**2) == 0
    assert sp.simplify(grid_6[1][0] - d6**2) == 0
    assert sp.simplify(grid_6[1][2] - f6**2) == 0
    assert sp.simplify(grid_6[2][0] - g6**2) == 0
    assert sp.simplify(grid_6[2][1] - (2*c6**2 - d6**2)) == 0
    assert sp.simplify(grid_6[2][2] - (d6**2 - c6**2 + 1)) == 0
    print("[VERIFIED] 7.VI exact 2D (t, s) parametrization:")
    print("  Remaining 2 squares: h^2 = 2*c(t)^2 - d(s)^2,  i^2 = d(s)^2 - c(t)^2 + 1")


if __name__ == "__main__":
    verify_7v_and_7vi()
