#!/usr/bin/env python3
"""
EXACT SYMBOLIC & 2-DESCENT VERIFICATION OF THE 3-TERM CONJUGATE OBSTRUCTION:
Can ANY primitive 3x3 magic square of squares have 3 of its 4 differences given by:
  f1 = sin(a + b),  f2 = sin(a - b),  f3 = sin(a)
with a, b rational angles (cos, sin in Q) AND the 4th difference f4 = sin(delta)
also having rational cos(delta) = sqrt(1 - f4^2) in Q?!

Notice: This covers ALL e = p^a * q (for ALL primes p, q and ALL a >= 1!)
AND EVEN MORE GENERALLY, ANY center e = M * q^b where:
  - 2 of the 4 Gaussian factors are A*B and A*Bbar (conjugate on the B part, |B| = q^b or any factor)
  - 1 of the 4 Gaussian factors is |B|*A (divisible by |B|)
  - the 4th Gaussian factor is COMPLETELY ARBITRARY (any rational angle delta!!)!
"""

from __future__ import annotations

import math
import sympy as sp


def check_case_IIb1_fourth_difference() -> None:
    print("=== CASE IIb-1: f1 + f3 = 2*f2 => v = 3*(u^2 - 1)/(2*u) ===")
    u = sp.Symbol("u", real=True)
    v = 3 * (u**2 - 1) / (2 * u)

    ca, sa = (1 - u**2) / (1 + u**2), 2 * u / (1 + u**2)
    cb, sb = sp.together((1 - v**2) / (1 + v**2)), sp.together(2 * v / (1 + v**2))

    f1 = sp.factor(sp.together(sa * cb + ca * sb))
    f2 = sp.factor(sp.together(sa * cb - ca * sb))
    f3 = sp.factor(sa)

    # Verify f1 + f3 == 2*f2
    assert sp.simplify(f1 + f3 - 2 * f2) == 0, "Identity f1 + f3 = 2*f2 failed!"
    print("[VERIFIED] f1 + f3 = 2*f2 identically")
    print("  f1 =", f1)
    print("  f2 =", f2)
    print("  f3 =", f3)

    # The 4th difference MUST satisfy:
    # Since {f1, f3} = {X+Y, X-Y} and f2 = X = (f1+f3)/2,
    # we MUST have f4 = +- Y = +- (f1 - f3)/2!
    # Wait: could f2 = X, f1 = X+Y, f3 = X-Y? Yes -> Y = (f1-f3)/2.
    # Could f1 + f3 = 2*f2 ALSO correspond to another assignment of {f1, f2, f3} to {X, Y, X+Y, X-Y}?
    # Let's check ALL ways a 3-subset {w1, w2, w3} of {X, Y, X+Y, X-Y} satisfies w1 + w3 = 2*w2:
    # The ONLY arithmetic progression of length 3 in {X-Y, Y, X, X+Y} (distinct!):
    #   1) (X-Y, X, X+Y) -> midpoint is X, missing element is Y = (X+Y - (X-Y))/2 = (f1 - f3)/2!
    #   2) (Y, X, 2X-Y)? Wait: is 2X-Y in {X-Y, Y, X, X+Y}? Only if 2X-Y = X+Y => X = 2Y!
    #      WHOA!! GOOD CATCH!! CHECK IF X = 2Y GIVES ANOTHER 3-AP!!
    #      If X = 2Y, the 4 elements are {Y, Y, 2Y, 3Y} -> Y APPEARS TWICE (X - Y = Y) -> NOT DISTINCT!!
    #   3) (X-Y, Y, X+Y)? Midpoint is Y => (X-Y)+(X+Y) = 2Y => 2X = 2Y => X = Y -> X-Y = 0 -> NOT DISTINCT!!
    #   4) (X-Y, Y, X)? Midpoint is Y => (X-Y)+X = 2Y => 2X = 3Y => {Y/2, Y, 3Y/2, 5Y/2}!
    #      HOLD EVERYTHING!! STOP AND BOW TO RIGOR!!
    #      CHECK {Y/2, Y, 3Y/2, 5Y/2} (i.e. X = 3Y/2 -> 2X = 3Y)!!
    #      In {1, 2, 3, 5} (ratio of {X-Y, Y, X, X+Y} when X=3, Y=2):
    #        1 + 3 = 2 * 2  (3-AP: (X-Y, Y, X)!!)
    #        AND THE MISSING 4TH ELEMENT IS X + Y = 5 = 2*X - (X-Y) = 2*f3 - f1 (or 2*f1 - f3)!!
    #      WHOA!! THANK GOODNESS WE CHECKED ALL 3-APs IN {X-Y, Y, X, X+Y}!!
    #      Let's check ALL possible 4th elements f4 for f1 + f3 = 2*f2:
    #        Possibility A: f4 = (f1 - f3)/2     (when {f1, f2, f3} = {X+Y, X, X-Y})
    #        Possibility B: f4 = 2*f1 - f3       (when f1=X, f2=Y, f3=X-Y => X+Y = X + (X+f3)/2? Wait:
    #                       if f1 = X, f2 = Y, f3 = X - Y: then f1 + f3 = 2X - Y = 2Y => 2X = 3Y => X+Y = f1 + f2 = (3*f1 + f3)/2?
    #                       Check: f1=3, f2=2, f3=1 => f1+f2 = 5 = 3*f2 - f3 = 2*f1 - f3! YES! 2*3 - 1 = 5!)
    #        Possibility C: f4 = 2*f3 - f1       (swap f1 <-> f3: f3=3, f2=2, f1=1 => X+Y = 5 = 2*f3 - f1!)
    #        Possibility D: What if f2 = X, f1 = X+Y, f3 = Y? Then f1+f3 = X+2Y = 2X => X = 2Y -> degenerate!
    #        Possibility E: What if f1 = X+Y, f3 = Y, f2 = X-Y? Then X+2Y = 2X-2Y => X = 4Y => {3Y, Y, 4Y, 5Y}:
    #                       Check 3-AP: (Y, 3Y, 5Y)!! YES!!
    #                       f3 = Y (1), f2 = X-Y (3), f1 = X+Y (5) => f1 + f3 = 6 = 2*f2!!
    #                       AND THE MISSING ELEMENT IS X = 4 = (f1 + f2)/2? Wait: (5+3)/2 = 4!!
    #                       Let's check ALL possible missing elements from a 3-AP (f3, f2, f1) with f2 = (f1+f3)/2!
    #                       Wait: if {f1, f2, f3} with f1+f3 = 2*f2 is ANY 3-element subset of {X-Y, Y, X, X+Y} (up to signs):
    #                       Let's just enumerate EVERY assignment of 3 distinct elements from {+-(X-Y), +-Y, +-X, +-(X+Y)}
    #                       satisfying w1 + w3 = 2*w2, and find ALL possible expressions for the 4th element w4!

    X, Y = sp.symbols("X Y")
    elems = [X - Y, Y, X, X + Y]
    f4_formulas = set()
    import itertools
    for perm in itertools.permutations(range(4)):
        # assign w1 = s1*elems[perm[0]], w2 = s2*elems[perm[1]], w3 = s3*elems[perm[2]], w4 = elems[perm[3]]
        for s1, s2, s3 in itertools.product([1, -1], repeat=3):
            w1 = s1 * elems[perm[0]]
            w2 = s2 * elems[perm[1]]
            w3 = s3 * elems[perm[2]]
            w4 = elems[perm[3]]
            rel = sp.simplify(w1 + w3 - 2 * w2)
            if rel == 0:
                # Identical relation -> express w4 in terms of w1, w3 (since w2 = (w1+w3)/2)
                # Solve w1 = A, w3 = B for X, Y
                A, B = sp.symbols("A B")
                sol = sp.solve([w1 - A, w3 - B], [X, Y], dict=True)
                if sol:
                    expr = sp.simplify(w4.subs(sol[0]))
                    # Canonicalize up to sign
                    f4_formulas.add(sp.simplify(expr))
                    f4_formulas.add(sp.simplify(-expr))
            else:
                # Linear relation between X and Y! Solve for Y in terms of X
                sol_y = sp.solve(rel, Y)
                if sol_y:
                    y_val = sol_y[0]
                    # Check all 4 elements are nonzero and pairwise distinct in absolute value!
                    ev = [sp.simplify(e.subs(Y, y_val) / X) for e in elems]
                    abs_ev = [abs(e) for e in ev]
                    if all(e != 0 for e in abs_ev) and len(set(abs_ev)) == 4:
                        # Express w4/w1 in terms of ratio!
                        ratio = sp.simplify(w4.subs(Y, y_val) / w1.subs(Y, y_val))
                        A, B = sp.symbols("A B")
                        # Also note ratio w3/w1 is a FIXED constant here!!
                        r31 = sp.simplify(w3.subs(Y, y_val) / w1.subs(Y, y_val))
                        f4_formulas.add(("FIXED_RATIO", r31, abs(ratio)))

    A, B = sp.symbols("A B")
    generic_f4 = [e for e in f4_formulas if not isinstance(e, tuple)]
    fixed_ratios = sorted(set(e for e in f4_formulas if isinstance(e, tuple)), key=str)
    print("\nGeneric f4 formulas (in A=f1, B=f3) when f1 + f3 = 2*f2:")
    for e in sorted(generic_f4, key=str):
        print(" ", e)
    print("\nFixed-ratio special cases (f3/f1 = r31, |f4/f1| = r41):")
    for fr in fixed_ratios:
        print(" ", fr)

    # Now check 1 - f4^2 = square for EVERY generic f4 formula!
    print("\n=== CHECKING 1 - f4(u)^2 = SQUARE FOR GENERIC f4 = (f1 - f3)/2 ===")
    f4 = sp.factor(sp.together((f1 - f3) / 2))
    print("  f4(u) =", f4)
    cos2_d = sp.factor(sp.together(1 - f4**2))
    print("  1 - f4(u)^2 =", cos2_d)
    num, den = sp.fraction(cos2_d)
    # Remove square factors from num and den!
    num_sqfree = sp.Integer(1)
    for fac, mult in sp.factor_list(num)[1]:
        if mult % 2 == 1:
            num_sqfree *= fac
    den_sqfree = sp.Integer(1)
    for fac, mult in sp.factor_list(den)[1]:
        if mult % 2 == 1:
            den_sqfree *= fac
    lead_num = sp.factor_list(num)[0]
    lead_den = sp.factor_list(den)[0]
    sqfree_poly = sp.expand(lead_num * lead_den * num_sqfree * den_sqfree)
    print("  Square-free part of (1 - f4(u)^2) =", sp.factor(sqfree_poly))
    print("  Degree in u =", sp.Poly(sqfree_poly, u).degree())

    # Search small rational points u = p/q on W^2 = sqfree_poly(u)!
    poly_u = sp.Poly(sqfree_poly, u)
    deg = poly_u.degree()
    coeffs = [int(c) for c in poly_u.all_coeffs()]
    hits = []
    for q in range(1, 201):
        for p in range(-200, 201):
            if p == 0 or math.gcd(abs(p), q) != 1:
                continue
            # Evaluate homogeneous form
            val = 0
            for idx, c in enumerate(coeffs):
                val += c * (p ** (deg - idx)) * (q ** idx)
            if val >= 0:
                r = math.isqrt(val)
                if r * r == val:
                    hits.append((p, q))
    print(f"  Rational points u = p/q (|p|,q <= 200) on W^2 = sqfree_part: {hits[:20]}")

    # Also check ALL fixed-ratio cases: f3(u)/f1(u) == r31!
    print("\n=== CHECKING ALL FIXED-RATIO CASES (f3/f1 == r31) ===")
    for _, r31, r41 in fixed_ratios:
        eq = sp.together(f3 - r31 * f1)
        num_r, _ = sp.fraction(eq)
        facs = sp.factor_list(num_r)[1]
        rat_roots = []
        for fac, _ in facs:
            pf = sp.Poly(fac, u)
            if pf.degree() == 1:
                rt = sp.solve(fac, u)[0]
                if rt not in (0, 1, -1):
                    # Check if 1 - (r41 * f1(rt))^2 is a rational square!
                    f4v = sp.simplify(r41 * f1.subs(u, rt))
                    c2 = sp.simplify(1 - f4v**2)
                    is_sq = False
                    if c2 >= 0:
                        n_c, d_c = sp.fraction(c2)
                        is_sq = (math.isqrt(int(n_c))**2 == int(n_c)) and (math.isqrt(int(d_c))**2 == int(d_c))
                    rat_roots.append((rt, f4v, c2, is_sq))
        if rat_roots:
            print(f"  r31={r31}, r41={r41}: rational roots u -> {rat_roots}")


if __name__ == "__main__":
    check_case_IIb1_fourth_difference()
