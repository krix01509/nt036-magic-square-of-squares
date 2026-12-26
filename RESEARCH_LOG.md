# NT-036 Research Log — 3×3 Magic Square of Distinct Perfect Squares

**Problem**: UnsolvedMath NT-036 — Does there exist a $3\times 3$ magic square of 9 distinct positive perfect squares?
**Canonical form**:
$$M(E, x, y) = \begin{pmatrix} E-x & E+x-y & E+y \\ E+x+y & E & E-x-y \\ E-y & E-x+y & E+x \end{pmatrix}, \quad x, y > 0, \; x \ne y, \; x+y < E.$$
**Hardware budget**: Linux Solus, 8 CPU threads, strict RAM ceiling $< 2.5$ GiB (all engines kept $< 150$ MiB).

---

## 1. Independent Verification & Non-Regression Suite (Golden Rules #1 & #2)

- [verify.py](file:///home/krisrh/nt036_research/verify.py): Arbitrary-precision exact Python verifier (`int`, `math.isqrt`, `math.gcd`, `--sympy` cross-check, zero float, zero overflow).
- [tests/test_verify.py](file:///home/krisrh/nt036_research/tests/test_verify.py): All unit tests pass (Bremner 1999 7-sq, Parker Square, trivial constant, $>2^{256}$ arbitrary precision, float rejection).
- Every search engine (`nt036_engine`, `nt036_engine_v2`, `nt036_pell_7iv`, `nt036_8sq_center`) passed Golden Rule #2 non-regression checks:
  - Square-center engines recover Bremner's 1999 7-square magic square ($e = 425, E = 180625, x = 41496, y = 138600$, `7.IV`), independently verified with `verify.py --sympy`.
  - Non-square-center engine (`nonsq6`) recovers primitive 6-square 3-complete-pair magic squares (e.g. $E = 25345, x = 13464, y = 10920$), independently verified with `verify.py --sympy`.

---

## 2. Certified Theoretical Theorems (Golden Rule #3 — 100% Machine-Verified)

### Local Congruence & Divisibility Laws
Scripts: [audit_primes_upto_500.py](file:///home/krisrh/nt036_research/proofs/audit_primes_upto_500.py), [audit_8sq_7sq_congruences.py](file:///home/krisrh/nt036_research/proofs/audit_8sq_7sq_congruences.py), [audit_nonsq_E_qr_obstruction.py](file:///home/krisrh/nt036_research/proofs/audit_nonsq_E_qr_obstruction.py).

- **NT-036 (9-square, primitive)**:
  - $e$ odd, all primes $p \mid e$ satisfy $p \equiv 1 \pmod 4$.
  - $24 \mid \gcd(x, y)$ (and $120 \mid \gcd(x, y)$ whenever $5 \nmid e$).
  - **Prime Lemma**: For every $p \mid E$, $p \mid D_k \iff p^2 \mid D_k$ (and $p^2 \mid E$), and at most one of $\{x, y, x+y, |x-y|\}$ is divisible by $p$.
  - **Mandatory prime divisors of $xy(x+y)(x-y)$** (exhaustive over $p \le 500$):
    - Always: $\{3, 5, 7, 11, 13, 17, 19, 23, 31, 43, 47, 67\}$.
    - Whenever $p \nmid e$: additionally $\{29, 37, 41, 53, 61\}$.
    - Corner-pair mandatory divisors ($p \mid xy$ when $p \nmid e$): $\{3, 5, 7, 11, 13, 17, 19, 29, 31, 37\}$.

- **Theorem 10 — Pseudo-Square Obstruction on Non-Square Center $E$**:
  - Any primitive `8SQ_MISSING_CENTER` (8 outer squares, non-square $E$) must satisfy $E \equiv 1 \pmod 8$ AND $\left(\frac{E}{p}\right) \in \{0, +1\}$ for all **12 primes** $\{3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 41, 79\}$ (no further forced primes up to $p = 200$). Exact reduction factor $\approx 5300\times$!
  - Any primitive `7.VII` (missing center + corner): $E \equiv 1 \pmod 8$ and QR mod $\{3, 5, 7, 11, 13, 17\}$.
  - Any primitive `7.VIII` (missing center + edge): $E \equiv 1 \pmod 8$ and QR mod $\{3, 5, 7, 17, 19\}$.

### Infinite-Family Impossibility Theorems (Zero-Gap Symbolic + 2-Descent Proofs)

| # | Theorem / Family Eliminated (for ALL primes up to $\infty$) | Proof Method & Certified Script |
|---|---|---|
| **Thm 1** | $\omega(e) = 1$ ($e = p^a$, $\forall a \ge 1$) for 9-sq, sq-center 8-sq, and `8SQ_MISSING_CENTER` ($E = p^a$) | Prime Lemma + Pigeonhole ($\le 2 < 4$ reps) |
| **Thm 2** | $e = p \cdot q$ (9-sq) | Elementary real inequalities $B+D-A > 0$, $(A-B)-D < 0$ ([prove_pq_and_omega2.py](file:///home/krisrh/nt036_research/proofs/prove_pq_and_omega2.py)) |
| **Thm 3** | **Conjugate-Triple Obstruction**: No 3 complete square pairs can satisfy $(\zeta\eta, \zeta\bar{\eta}, \zeta)$ with $\eta \in S^1(\mathbb{Q})$ ($\tan(\alpha/2) \in \mathbb{Q}$, $1+\tan^2(\beta/2) = \square$). **Corollaries**: (a) NO 9-sq (or 3-pair 8-sq) with $e = p^a q$ ($\forall a \ge 1$); (b) NO `8SQ_MISSING_CENTER` with $E = p^a q$ or $E = p^a q^2$ ($\forall a \ge 1$); (c) for $e = p^a q^b$, forces $1 \le c < a, 1 \le d < b$ ($a,b \ge 2$). | Exhaustive 16-relation classification + exact 2-isogeny descent & Lutz-Nagell on 4 rank-0 elliptic curves $E_0, E_1, E_2, E_A$ ([verify_conjugate_triple_theorem.py](file:///home/krisrh/nt036_research/proofs/verify_conjugate_triple_theorem.py)) |
| **Thm 4 (Strong)** | **Multiplicative-Quadruple Obstruction**: No 9-sq or `8SQ_MISSING_CENTER` solution (ANY center $E$, square or non-square!) can satisfy $z_1^{\pm 1} z_2^{\pm 1} z_3^{\pm 1} z_4^{\pm 1} \in \mathbb{Q}^\times \cup i\mathbb{Q}^\times$. **Corollaries**: (a) kills all-4-primitive orbit (Orbit 10) of $e = pqr$; (b) kills **ALL square-free $\omega(E) = 3$ ($E = pqr$)** for `8SQ_MISSING_CENTER`! | Exhaustive 48-system determinant elimination (24 $\to E_1$, 24 $\to E_{pqr}$) + exact 2-descent & Lutz-Nagell on rank-0 curves $E_1: y^2=x^3-3x^2+x$ and $E_{pqr}: y^2=x^3-6x^2+25x$ ([verify_strong_theorem4.py](file:///home/krisrh/nt036_research/proofs/verify_strong_theorem4.py)) |
| **Thm 5** | **Multiplicative-Triple Obstruction**: No 3 complete square pairs (square center $E = e^2$) can satisfy $z_3 = z_1 z_2$. **Corollary**: kills Orbits 1, 2, 8 of square-free $e = pqr$ (reducing all 715 quadruples to just 6 surviving $B_3$-orbits). | Exhaustive 16-relation classification + exact 2-descent & Lutz-Nagell on rank-0 curves $E_{\text{add},1}: y^2=x(x+1)(x+9)$ and $E_{\text{add},2}: y^2=x(x+1)(x-3)$ ([verify_multiplicative_triple_theorem.py](file:///home/krisrh/nt036_research/proofs/verify_multiplicative_triple_theorem.py)) |
| **Thm 6** | $e = p^2 q^2$ (9-sq, all primes $p, q$) | Exact resultant elimination over $\mathbb{Z}[u,v]$, 96 systems, 0 curves, 0 rational hits ([prove_p2q2_exact.py](file:///home/krisrh/nt036_research/proofs/prove_p2q2_exact.py)) |
| **Thm 7** | $e = p^3 q^2$ (9-sq, all primes $p, q$) | Exact resultant elimination over $\mathbb{Z}[u,v]$, 192 systems, 0 curves, 0 rational hits ([prove_p3q2_exact.py](file:///home/krisrh/nt036_research/proofs/prove_p3q2_exact.py)) |
| **Thm 8** | $e = p^4 q^2$ (9-sq, all primes $p, q$) | Exact resultant elimination over $\mathbb{Z}[u,v]$, 288 systems, 0 curves, 0 rational hits ([prove_pa_q2_parallel.py](file:///home/krisrh/nt036_research/proofs/prove_pa_q2_parallel.py)) |
| **Thm 9** | $e = p^3 q^3$ (9-sq, all primes $p, q$) | Exact resultant elimination over $\mathbb{Z}[u,v]$, 288 systems, 0 curves, 0 rational hits ([prove_pa_q2_parallel.py](file:///home/krisrh/nt036_research/proofs/prove_pa_q2_parallel.py)) |
| **Thm 11** | $e = p^5 q^2$ (9-sq, all primes $p, q$) | Exact resultant elimination over $\mathbb{Z}[u,v]$, 384 systems, 0 curves, 0 rational hits ([prove_p5q2_exact.py](file:///home/krisrh/nt036_research/proofs/prove_p5q2_exact.py)) |
| **Thm 12** | **Rank-1 Subgroup Triples**: All 52 primitive triples $(k_1 A, k_2 A, k_3 A)$ with $1 \le k_1 < k_2 < k_3 \le 8$ (both square & non-square centers!) | Exhaustive 832-system exact $\mathbb{Z}[u]$ factorization, 0 non-degenerate rational hits ([prove_rank1_triples.py](file:///home/krisrh/nt036_research/proofs/prove_rank1_triples.py)) |
| **Thm 13** | $e = p^4 q^3$ (9-sq, all primes $p, q$) | Exact resultant elimination over $\mathbb{Z}[u,v]$, 12 blocks / 576 systems, `zero_res=0, hits=0` ([prove_p4q3_exact.py](file:///home/krisrh/nt036_research/proofs/prove_p4q3_exact.py)) |
| **Thm 14** | **Explicit Mod-56 Positive-Density Obstruction for $e = p q r$**: 18.75% (3/16) of all prime triples $(p, q, r)$ (exactly two NQR mod 7 and incongruent mod 8) impossible for 9-sq | Additive parity homomorphisms in $\mathbb{Z}[i]/(8)$ and $S^1(\mathbb{F}_7) \cong \mathbb{Z}/8\mathbb{Z}$ + exhaustive check over all 76 surviving quadruples & 64 types ([verify_theorem14_pqr_density.py](file:///home/krisrh/nt036_research/proofs/verify_theorem14_pqr_density.py)) |
| **Thm 15** | **Universal Zero-Density Theorem for ALL 3-Pair Magic Squares**: Natural density **0** (100% impossible!) for every fixed base $m \cdot p^a$, every fixed prime-exponent signature $(a_1, \dots, a_r)$, AND every bounded $\omega(e) \le K$ (unbounded exponents!) across 9-sq, all 3 8-sq orbits, `7.I`, `7.II`, `7.VII`, `7.VIII`. **Quantitative exact-rational certificate for $e = pqr$**: primes $\ell \in \{7,\dots,43\}$ alone bound surviving density $\le 489098090857 / 165628828366848000000 \approx 2.953 \times 10^{-9}$ ($> 99.99999970\%$ eliminated!). | Ring homomorphism $\mathbb{Z}[i] \to \mathbb{F}_\ell$ ($\ell \equiv 1 \pmod 4$) + disjoint monomial supports + Schwartz–Zippel + Chebotarev equidistribution in ray class field $K_{(\ell)} / \mathbb{Q}(i)$ + Landau induction ([verify_theorem15_zero_density.py](file:///home/krisrh/nt036_research/proofs/verify_theorem15_zero_density.py)) |
| **Thm 16** | **Universal Zero-Density Theorem for ALL 12 Orbits of $\ge 7$-Square Magic Squares** (including Bremner's `7.IV`, `7.III`, `7.V`, `7.VI`, and Christian Boyer's Enigma #1!): Natural density **0** across every fixed base $m \cdot p^a$ and every bounded $\omega(e) \le K$ (unbounded exponents!). | 5-line UFD reciprocal proof ($P(T) + T^{4k_2} P(T^{-1}) = 2 T^{2k_2}$) that every 2-pair extra outer entry is non-square in $\overline{\mathbb{F}}_\ell(z)$ ($\ell \ge 5$) + Lang–Weil + CRT + Chebotarev ([verify_theorem16_7sq_zero_density.py](file:///home/krisrh/nt036_research/proofs/verify_theorem16_7sq_zero_density.py)) |
| **Thm 17** | **Elementary Infinite-Exponent Obstructions on $\omega(e) = 2$ (95.00% = 19/20 of ALL $(a, b) \in \mathbb{Z}_{\ge 1}^2$!)**: Positive-density prime-pair obstructions for all $(a, b)$ up to $\infty$ via 9 small primes ($\{7,17,31\}$ 2-adic = 3/4; $\{11,13,37\}$ 3-adic = 4/9; $\{19,41,61\}$ 5-adic = 16/25). For all odd $(a, b)$, mod 56 alone blocks 12.5% of prime pairs! | Pure cyclic quotient homomorphisms $S^1(\mathbb{F}_\ell)/H \cong \mathbb{Z}/m_\ell\mathbb{Z}$ with allowed `#nonzeros` $= \{0, 3\}$ ([verify_theorem17_omega2_infinite_exp.py](file:///home/krisrh/nt036_research/proofs/verify_theorem17_omega2_infinite_exp.py), [verify_theorem17_95pct.py](file:///home/krisrh/nt036_research/proofs/verify_theorem17_95pct.py)) |

**Summary for $\omega(e) \le 2$ (NT-036)**: Every exponent pair $(a, b)$ with $\min(a,b) \le 1$ OR $a + b \le 7$ ($p^a, p^a q, p^2 q^2, p^3 q^2, p^4 q^2, p^3 q^3, p^5 q^2, p^4 q^3$) is **100% proven impossible for all primes $p, q$ up to $\infty$**, **95% of ALL $(a, b) \in \mathbb{Z}_{\ge 1}^2$** carry elementary infinite-exponent obstructions (Theorem 17), AND natural density **100%** of all centers with bounded $\omega(e) \le K$ (for ANY $K \ge 1$, unbounded exponents!) are impossible for ALL $\ge 7$-square magic squares (Theorems 15–16)!

---

## 3. Certified Computational Bounds (All Engines Verified & Memory-Safe, $< 300$ MiB RAM)

| Target Class | Certified Range | Centers / Pairs Tested | Hits Found | Engine & Runtime |
|---|---|---|---|---|
| **ALL 3-pair square-center (9-sq, sq-center 8-sq, `7.I`, `7.II`)** | **$e \le 10^9$ ($E \le 10^{18}$)** | 17,484,755 centers / 5.144B pairs | **0** | `nt036_3pair_seg` (482.8 s, $< 15$ MiB) |
| **ALL 6 square-center 7-sq orbits (`7.I`–`7.VI`)** (Boyer Enigma #1) | $e \le 10^7$ ($E \le 10^{14}$) | 482,002 centers / 27.8M pairs | **1 (unique: Bremner $e=425$)** | `nt036_engine_v2 7sq` (36.2 s) |
| **$\omega(e) \le 2$ (9-sq, sq-center 8-sq, `7.I`, `7.II`)** | **$e \le 10^{18}$ ($E \le 10^{36}$)** | 37,327,731 centers / 3.694B pairs | **0** | `nt036_engine_v2 omega2` (215.3 s + 55.8 s sieve) |
| **Non-square center `8SQ_MISSING_CENTER`** | **$E \le 10^{12}$ (ONE TRILLION)** | 5.295B visited / 1.800M passed QR | **0** | `nt036_8sq_center 8sq` (695.3 s, $< 50$ MiB) |
| **Non-square center 7-sq (`7.VII` + `7.VIII`)** | $E \le 10^{10}$ | 180.7M visited / 9.66M passed QR | **0** | `nt036_8sq_center 7sq` (37.5 s) |
| **Pell $\mathbb{Z}[\sqrt{2}]$ `7.IV` / 8-sq / 9-sq (small edge $h$)** | **$h \le 10^6, k \le 12$ ($e \le 10^{18}$)** | 76,608 $h$ / 1.460B Pell pairs | **1 (unique: Bremner $h=527$)** | `nt036_pell_7iv` (122.2 s) |
| **Pell $\mathbb{Z}[\sqrt{2}]$ `7.III` / 8-sq / 9-sq (zero-sqrt)** | **$h \le 3 \times 10^6, k \le 14$ ($e \le 10^{18}$)** | 221,421 $h$ / 3.458B pairs | **0** | `nt036_pell_7iii` (89.6 s) |
| **2D Rational $(t, s)$-space `7.IV` (Bremner)** | **$M = 500$ ($e \sim 2.5 \times 10^{11}, E \sim 6 \times 10^{22}$)** | 7.456B pairs (8-prime filter) | **1 (unique: Bremner)** | `nt036_ts_7iv_fast` (246.0 s) |
| **2D Rational $(t, s)$-space `7.V` + `7.VI`** | **$M = 350$ ($e \sim 10^{11}$)** | 4.960B pairs (2.48B each) | **0** | `nt036_ts_7v_7vi` (167.4 s) |

---

## 4. Next High-Leverage Priorities

1. **Theory — Push $\omega(e) = 2$ & $\omega(e) = 3$**:
   - Prove $e = p^5 q^2$ (Theorem 11) and investigate $e = p^4 q^3$; search for a uniform modular/valuation obstruction for general $e = p^a q^b$.
   - Analyze the 6 remaining $B_3$-orbits of square-free $e = p q r$ (Orbits 3, 4, 5, 6, 7, 9), especially the factorized curves in Orbit 7 (`u*v^2 - u - 2*v` and `(4,2)` curves).
   - Check whether **Bremner's `7.IV` elliptic/Pell structure** or a **rational-curve parametrization of `7.III`/`7.V`/`7.VI`** yields either a brand-new 7-square / 8-square magic square OR a new obstruction!
2. **Computation — Push Certified Records (RAM $< 250$ MiB)**:
   - Complete `omega2` to $e \le 10^{17}$ ($E \le 10^{34}$) and `Pell 7.IV` to $h \le 10^6, k \le 12$.
   - Build a segmented `3pair` engine to push ALL square-center 8-square & 9-square bounds to $e \le 10^9$ ($E \le 10^{18}$) in $< 100$ MiB RAM!
   - Push `8SQ_MISSING_CENTER` to $E \le 2 \times 10^{11}$ (or $5 \times 10^{11}$) using our 5,300× Pseudo-Square QR filter!
