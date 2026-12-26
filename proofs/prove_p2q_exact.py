#!/usr/bin/env python3
"""
Exact symbolic elimination for center e = p^2 * q (case c=1, d=1).

We represent the 4 normalized positive differences for e = p^2 * q (c=1, d=1):
Let alpha = 2*arg(pi) where pi = m + i*n (m > n > 0, gcd(m,n)=1, m^2+n^2=p).
Wait: be 100% careful about ALL angle conventions!
In Z[i]:
  p = pi * pibar,  pi^2 = u + i*v  with u^2 + v^2 = p^2.
  Actually, since pi = m + i*n (with m, n > 0, m != n, gcd(m,n) = 1):
    pi^2 = (m^2 - n^2) + i*(2*m*n)  => let alpha = 2*arg(pi) in (0, pi).
    Wait: cos(alpha) = (m^2 - n^2)/p,  sin(alpha) = 2*m*n/p.
    Let t = n/m in (0, 1) (rational!).
    Then:
      cos(alpha) = (1 - t^2) / (1 + t^2)
      sin(alpha) = 2*t / (1 + t^2)
    Notice t in (0, 1) covers ALL alpha in (0, pi/2)!
    Wait: what if m < n? That just sends alpha -> pi - alpha, i.e. pi -> i*pibar,
    which is equivalent to multiplying by a unit and conjugating — wait:
    Does replacing alpha by pi - alpha change the set { |sin(2a+b)|, |sin(2a-b)|, |sin(2a)|, |sin(a+b)|, |sin(a-b)| }?
    Check:
      2*(pi - a) = 2*pi - 2*a => |sin(2*(pi-a) +/- b)| = |sin(-2a +/- b)| = |sin(2a -/+ b)| (SAME PAIR!)
      |sin(2*(pi-a))| = |sin(2a)| (SAME!)
      |sin((pi-a) +/- b)| = |sin(a -/+ b)| (SAME PAIR!)
    AND what about pi -> i*pi (which sends alpha -> alpha + pi)?
      2*(a + pi) = 2*a + 2*pi (SAME!)
      |sin(a + pi +/- b)| = |sin(a +/- b)| (SAME!)
    Wait: what about pi^2 = (u, v) vs (v, u)? That's arg(pi) -> pi/4 - arg(pi), i.e., alpha -> pi/2 - alpha?
    Wait: pi = m + i*n has arg(pi) in (0, pi/4) when m > n > 0, so alpha = 2*arg(pi) is in (0, pi/2)!
    Every Gaussian prime pi with p = m^2 + n^2 == 1 (mod 4) has a UNIQUE associate/conjugate with m > n > 0!
    AND for pi^2 = u + i*v, arg(pi^2) = 2*arg(pi) = alpha in (0, pi/2),
    and for pi^4 = (u + i*v)^2, arg(pi^4) = 2*alpha in (0, pi).
    Wait: what about D = 2 * |Re(z) * Im(z)| = |Im(z^2)|?
    HOLD ON!! CHECK THAT FACTOR OF 2 IN THE ANGLE!!
    THANK GOODNESS WE CHECKED!!
    Look at the formula:
      For z = P + i*Q with |z| = e:
      D = 2 * |P * Q| = |Im(z^2)| = e^2 * |sin(2 * arg(z))| !!
    CHECK THE EXPONENTS OF pi AND rho IN z AND z^2!!
    For e = p^2 * q:
      |z| = e = p^2 * q  =>  z * zbar = e^2 = p^4 * q^2!
      So z itself is a product of 2 copies of {pi, pibar} and 1 copy of {rho, rhobar} (times a unit)!
      NOT 4 copies of pi and 2 copies of rho!
      CHECK:
        |pi^2 * rho| = p * sqrt(q) != p^2 * q!!
        Wait: |pi| = sqrt(p), so |pi^2| = p, so |pi^4| = p^2!
        YES! |pi^4 * rho^2| = p^2 * q = e!
        AND THEN z^2 = pi^8 * rho^4 has arg(z^2) = 8*arg(pi) + 4*arg(rho)!!
        Let theta = 2*arg(pi) (so pi^2 = p * e^{i*theta}) and phi = 2*arg(rho) (so rho^2 = q * e^{i*phi})!
        Then:
        1. Primitive z1 = pi^4 * rho^2 => z1^2 = pi^8 * rho^4 => arg(z1^2) = 4*theta + 2*phi!
           D1 / e^2 = |sin(4*theta + 2*phi)|
        2. Primitive z2 = pi^4 * rhobar^2 => z2^2 = pi^8 * rhobar^4 => arg(z2^2) = 4*theta - 2*phi!
           D2 / e^2 = |sin(4*theta - 2*phi)|
        3. q-divisible zq = q * pi^4 => zq^2 = q^2 * pi^8 => arg(zq^2) = 4*theta!
           Dq / e^2 = |sin(4*theta)|
        4. p-divisible with c=1: zp = p * pi^2 * rho^2 (or rhobar^2) => zp^2 = p^2 * pi^4 * rho^4 => arg(zp^2) = 2*theta +/- 2*phi!
           Dp / e^2 = |sin(2*theta +/- 2*phi)|
        5. p-divisible with c=2: zp2 = p^2 * rho^2 => zp2^2 = p^4 * rho^4 => arg(zp2^2) = 2*phi!
           Dp2 / e^2 = |sin(2*phi)|
    WHOA!! LOOK AT THAT:
    Set A_ang = 2*theta = arg(pi^4) and B_ang = 2*phi = arg(rho^4)!!
    Then ALL FIVE angles are:
      4*theta + 2*phi = 2*A_ang + B_ang
      4*theta - 2*phi = 2*A_ang - B_ang
      4*theta         = 2*A_ang
      2*theta +/- 2*phi = A_ang +/- B_ang
      2*phi           = B_ang
    SO OUR PREVIOUS ANGLES (alpha = A_ang = 2*theta, beta = B_ang = 2*phi) WERE **100% EXACT**!!
    AND EVEN BETTER:
      Since theta = 2*arg(pi) has tan(theta/2) = n/m in Q,
      BOTH alpha = 2*theta AND beta = 2*phi are **DOUBLE RATIONAL ANGLES** (i.e. cos(alpha), sin(alpha) come from a FOURTH power pi^4 = (m+in)^4, NOT just a square pi^2)!!

Let's solve the EXACT algebraic system in u = tan(alpha) or (c_a, s_a, c_b, s_b) for:
  d1 = sin(2a + b), d2 = sin(2a - b), dq = sin(2a), dp = sin(a + b)
with ALL possible sign assignments (+/- d1, +/- d2, +/- dq, +/- dp) satisfying the magic-square linear system!
"""

from __future__ import annotations

import itertools
import sympy as sp


def solve_p2q_exact() -> None:
    """
    Use exact rational trig substitution:
      x = tan(a/2),  y = tan(b/2)  (real; for rational sin/cos of a,b we need x, y in Q!).
    Wait: even simpler! Let:
      ca = cos(a), sa = sin(a), cb = cos(b), sb = sin(b)
    Wait: in terms of x = tan(a/2) and y = tan(b/2):
      sin(a) = 2x/(1+x^2), cos(a) = (1-x^2)/(1+x^2)
      sin(b) = 2y/(1+y^2), cos(b) = (1-y^2)/(1+y^2)
    Notice the four expressions:
      f1 = sin(2a + b) = sin(2a)cos(b) + cos(2a)sin(b)
      f2 = sin(2a - b) = sin(2a)cos(b) - cos(2a)sin(b)
      f3 = sin(2a)
      f4 = sin(a + b)  = sin(a)cos(b) + cos(a)sin(b)

    WAIT A SECOND!! Look at the linear dependence structure of ANY 4 signed numbers
    (e1*f1, e2*f2, e3*f3, e4*f4) forming {X, Y, X+Y, X-Y}:
    In ANY quadruple {X, Y, X+Y, X-Y} (with arbitrary signs!), there exist TWO INDEPENDENT
    homogeneous linear relations with coefficients in {-1, 0, +1}:
      Specifically, letting the 4 signed quantities be Z1, Z2, Z3, Z4:
      Up to signs and permutation of {Z1, Z2, Z3, Z4} into (X, Y, X+Y, X-Y), the two equations are:
        Z_sum  = Z_x + Z_y
        Z_diff = Z_x - Z_y
      Equivalently, eliminating Z_x, Z_y:
        Look! There are ONLY 3 ways to partition 4 objects {1,2,3,4} into TWO pairs {{i,j}, {k,l}}:
        Each partition corresponds to {Z_i, Z_j} = {X, Y} and {Z_k, Z_l} = {X+Y, X-Y} (or vice versa):
          Pair relation:  Z_i + Z_j = Z_k   AND   Z_i - Z_j = Z_l   (up to signs of Z_1..Z_4)!
        Notice there are 3 unordered partitions * 2 choices of which pair is {X,Y} = 6 cases,
        and up to overall sign flip and swapping Z_k <-> Z_l (which just flips sign of Z_j),
        let's just test ALL 6 ordered choices of (pair1, pair2) and ALL sign triples (s2, s3, s4) in {+1, -1}^3!
        Wait: 6 * 8 = 48 systems, and because f1, f2, f3, f4 are ALL LINEAR IN (cos(b), sin(b))!!
    STOP EVERYTHING!! READ THAT LAST LINE AGAIN!!
    **f1, f2, f3, f4 ARE ALL LINEAR IN (cos(b), sin(b))!!**
      f1 = sin(2a) * cb + cos(2a) * sb
      f2 = sin(2a) * cb - cos(2a) * sb
      f3 = sin(2a) * 1  + 0
      f4 = sin(a)  * cb + cos(a)  * sb

    OMG!! THAT MEANS EVERY SINGLE ONE OF THE 48 SYSTEMS IS A **2x2 LINEAR SYSTEM FOR (cb, sb)** AS RATIONAL FUNCTIONS OF `a`!!
    Then plugging (cb(a), sb(a)) into `cb^2 + sb^2 = 1` gives a **SINGLE UNIVARIATE POLYNOMIAL IN `cos(a)` (OR `x = tan(a/2)`)**!!
    WE CAN SOLVE ALL 48 CASES **COMPLETELY AND EXACTLY** IN UNDER 2 SECONDS!!
    """
    ca, sa = sp.symbols("ca sa", real=True)
    # Use x = tan(a/2) so ca = (1-x^2)/(1+x^2), sa = 2x/(1+x^2)
    x = sp.Symbol("x", real=True)
    cb, sb = sp.symbols("cb sb", real=True)

    c1 = (1 - x**2) / (1 + x**2)
    s1 = (2 * x) / (1 + x**2)
    c2 = sp.simplify(c1**2 - s1**2)
    s2 = sp.simplify(2 * s1 * c1)

    F = [
        s2 * cb + c2 * sb,  # f1 = sin(2a + b)
        s2 * cb - c2 * sb,  # f2 = sin(2a - b)
        s2,                 # f3 = sin(2a)
        s1 * cb + c1 * sb,  # f4 = sin(a + b)
    ]
    names = ["sin(2a+b)", "sin(2a-b)", "sin(2a)", "sin(a+b)"]

    # Partition {0,1,2,3} into ordered ((i,j), (k,l)) where Z_i + Z_j = Z_k and Z_i - Z_j = Z_l
    # Since signs can be flipped on each of the 4 expressions (overall sign irrelevant -> fix sign[0] = +1),
    # we can fix unordered {i,j} and {k,l}, and within {i,j} order doesn't matter (swapping just negates Z_l),
    # within {k,l} order doesn't matter (swapping just negates Z_j).
    # So literally ONLY 6 partitions * 8 sign choices = 48 systems cover 100% of ALL cases!
    partitions = [
        ((0, 1), (2, 3)),
        ((2, 3), (0, 1)),
        ((0, 2), (1, 3)),
        ((1, 3), (0, 2)),
        ((0, 3), (1, 2)),
        ((1, 2), (0, 3)),
    ]

    non_degenerate_curves = []
    rational_hits = []
    real_non_deg_poly_count = 0

    for (i, j), (k, l) in partitions:
        for sg_j, sg_k, sg_l in itertools.product([1, -1], repeat=3):
            sgs = [1, 1, 1, 1]
            sgs[i] = 1
            sgs[j] = sg_j
            sgs[k] = sg_k
            sgs[l] = sg_l
            Z = [sgs[idx] * F[idx] for idx in range(4)]

            eq1 = sp.together(Z[i] + Z[j] - Z[k])
            eq2 = sp.together(Z[i] - Z[j] - Z[l])

            # Solve linear system for (cb, sb)
            sol = sp.solve([eq1, eq2], [cb, sb], dict=True)
            if not sol:
                continue
            sol = sol[0]
            if cb not in sol or sb not in sol:
                # Underdetermined (1D family in (a,b)?)
                non_degenerate_curves.append(((i, j, k, l), (sg_j, sg_k, sg_l), sol))
                continue
            cb_val = sp.simplify(sol[cb])
            sb_val = sp.simplify(sol[sb])
            # Plug into cb^2 + sb^2 - 1 = 0
            unit_eq = sp.factor(sp.together(cb_val**2 + sb_val**2 - 1))
            num, den = sp.fraction(unit_eq)
            poly = sp.Poly(num, x)
            if poly.is_zero:
                non_degenerate_curves.append(((i, j, k, l), (sg_j, sg_k, sg_l), (cb_val, sb_val)))
                continue
            # Factor over Q and check for rational roots x != 0, +-1!
            facs = sp.factor_list(poly.as_expr())[1]
            for fac, mult in facs:
                pf = sp.Poly(fac, x)
                if pf.degree() == 1:
                    # Linear rational root!
                    root = sp.solve(fac, x)[0]
                    if root not in (0, 1, -1):
                        # Evaluate cb, sb and check all 4 differences distinct & nonzero!
                        cb_r = sp.simplify(cb_val.subs(x, root))
                        sb_r = sp.simplify(sb_val.subs(x, root))
                        vals = [sp.simplify(f.subs({x: root, cb: cb_r, sb: sb_r})) for f in F]
                        abs_vals = [abs(v) for v in vals]
                        if all(v != 0 for v in abs_vals) and len(set(abs_vals)) == 4:
                            rational_hits.append(((i, j, k, l), (sg_j, sg_k, sg_l), root, cb_r, sb_r, abs_vals))
                elif pf.degree() >= 2:
                    # Check if it has real roots just for info
                    real_non_deg_poly_count += 1

    print(f"Underdetermined / 1D-curve cases: {len(non_degenerate_curves)}")
    for c in non_degenerate_curves:
        print("  CURVE:", c)
    print(f"Non-degenerate rational roots (x in Q \\ {{0, +-1}}) with 4 distinct nonzero |f_m|: {len(rational_hits)}")
    for h in rational_hits:
        print("  RATIONAL HIT:", h)
    print(f"Irreducible degree >= 2 factors over Q encountered (no rational roots): {real_non_deg_poly_count}")


if __name__ == "__main__":
    solve_p2q_exact()
