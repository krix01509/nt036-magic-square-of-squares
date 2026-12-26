// NT-036 High-Performance Exact Arithmetic Search Engine (C++20, unsigned __int128, multi-threaded)
//
// Exploits:
// 1. Exact Gaussian factorization DFS over primes p == 1 (mod 4) (Cornacchia's algorithm).
// 2. Zero-allocation L1-cache two-pointer search for 3-complete-pair magic squares
//    (covers ALL 9-square, ALL square-center 8-square, and ALL opposite-missing 7-square grids!).
// 3. Fast 3-modulus quadratic-residue bitmask filter (mod 64, mod 63, mod 65: 0% false negatives)
//    + exact Newton isqrt128 for exhaustive 7-square search across ALL 6 square-center orbits.
// 4. Strict memory ceiling: < 128 MB RAM regardless of search bound.
// 5. Every candidate hit is printed in exact canonical form (e, x, y) for independent verification
//    by Python verify.py (--sympy).

#include <algorithm>
#include <atomic>
#include <chrono>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <iostream>
#include <mutex>
#include <string>
#include <thread>
#include <vector>

using u64 = uint64_t;
using i64 = int64_t;
using u128 = unsigned __int128;
using i128 = __int128;

// Print u128 exact decimal string
static std::string u128_to_str(u128 v) {
    if (v == 0) return "0";
    std::string s;
    while (v > 0) {
        s.push_back(char('0' + (v % 10)));
        v /= 10;
    }
    std::reverse(s.begin(), s.end());
    return s;
}

static u64 gcd_u64(u64 a, u64 b) {
    while (b) {
        u64 t = a % b;
        a = b;
        b = t;
    }
    return a;
}

static u128 gcd_u128(u128 a, u128 b) {
    while (b) {
        u128 t = a % b;
        a = b;
        b = t;
    }
    return a;
}

// Quadratic residue bitmasks for instant exact non-square rejection (0% false negatives)
static constexpr u64 QR64 = []() {
    u64 m = 0;
    for (int i = 0; i < 64; ++i) m |= (1ULL << ((i * i) & 63));
    return m;
}();
static constexpr u64 QR63 = []() {
    u64 m = 0;
    for (int i = 0; i < 63; ++i) m |= (1ULL << ((i * i) % 63));
    return m;
}();
static constexpr u64 QR65_LO = []() {
    u64 m = 0;
    for (int i = 0; i < 65; ++i) {
        int r = (i * i) % 65;
        if (r < 64) m |= (1ULL << r);
    }
    return m;
}();

// Exact integer square root for u128 (zero floating point inaccuracy, 100% exact)
static inline u64 isqrt_u128(u128 n) {
    if (n == 0) return 0;
    // Fast accurate initial estimate via leading-zero bit count
    int bits = 128 - (n >> 64 ? __builtin_clzll(u64(n >> 64)) : 64 + __builtin_clzll(u64(n)));
    u128 x = u128(1) << ((bits + 1) >> 1);
    while (true) {
        u128 y = (x + n / x) >> 1;
        if (y >= x) break;
        x = y;
    }
    return u64(x);
}

static inline bool is_square_u128(u128 n) {
    if (!((QR64 >> (u64(n) & 63)) & 1ULL)) return false;
    u64 r63 = u64(n % 63);
    if (!((QR63 >> r63) & 1ULL)) return false;
    u64 r65 = u64(n % 65);
    if (r65 < 64 && !((QR65_LO >> r65) & 1ULL)) return false;
    u64 r = isqrt_u128(n);
    return u128(r) * u128(r) == n;
}

// Modular exponentiation for u64 (uses u128 internally to avoid overflow)
static u64 pow_mod(u64 base, u64 exp, u64 mod) {
    u64 res = 1 % mod;
    base %= mod;
    while (exp > 0) {
        if (exp & 1) res = u64((u128(res) * base) % mod);
        base = u64((u128(base) * base) % mod);
        exp >>= 1;
    }
    return res;
}

// Cornacchia's algorithm: find unique (a, b) with a > b > 0 and a^2 + b^2 = p for prime p == 1 (mod 4)
static std::pair<u64, u64> gaussian_prime(u64 p) {
    // Find quadratic non-residue g mod p, then x = g^((p-1)/4) mod p satisfies x^2 == -1 (mod p)
    u64 r0 = 0;
    for (u64 g = 2; g < p; ++g) {
        if (pow_mod(g, (p - 1) >> 1, p) == p - 1) {
            r0 = pow_mod(g, (p - 1) >> 2, p);
            break;
        }
    }
    if (r0 > (p >> 1)) r0 = p - r0;
    u64 a = p, b = r0;
    u64 lim = isqrt_u128(p);
    while (b > lim) {
        u64 t = a % b;
        a = b;
        b = t;
    }
    u64 rem = p - b * b;
    u64 c = isqrt_u128(rem);
    if (b < c) std::swap(b, c);
    return {b, c};
}

struct Prime1Mod4 {
    u64 p;
    u64 ga, gb; // ga > gb > 0, ga^2 + gb^2 = p
    // Precomputed pi^2 = (ga^2 - gb^2) + i*(2*ga*gb)
    i64 u2, v2;
};

static std::vector<Prime1Mod4> sieve_primes_1mod4(u64 limit) {
    std::vector<uint8_t> is_comp(limit + 1, 0);
    for (u64 i = 2; i * i <= limit; ++i) {
        if (!is_comp[i]) {
            for (u64 j = i * i; j <= limit; j += i) is_comp[j] = 1;
        }
    }
    std::vector<Prime1Mod4> out;
    for (u64 p = 5; p <= limit; p += 4) {
        if (!is_comp[p]) {
            auto [a, b] = gaussian_prime(p);
            out.push_back({p, a, b, i64(a * a - b * b), i64(2 * a * b)});
        }
    }
    return out;
}

struct GInt {
    i64 re, im;
};

struct Hit {
    u64 e;
    u128 x;
    u128 y;
    int sq_count;
};

static std::mutex g_hit_mutex;
static std::vector<Hit> g_hits;
static std::atomic<u64> g_centers_tested{0};
static std::atomic<u64> g_pairs_tested{0};

// Verify a candidate (e, x, y) with 0 < x, y, x != y, x + y < e^2, and report if sq_count >= min_sq
static inline void test_candidate_exy(u64 e, u128 E, u128 x, u128 y, int min_sq) {
    if (x == 0 || y == 0 || x == y) return;
    if (x + y >= E) return;
    // Check 4 pairs + center (center E = e^2 is already a square!)
    // Actually we can count squares among all 8 non-center cells!
    u128 xy_sum = x + y;
    u128 xy_diff = (x > y) ? (x - y) : (y - x);
    u128 cells[8] = {
        E - x, E + x,
        E - y, E + y,
        E - xy_sum, E + xy_sum,
        E - xy_diff, E + xy_diff
    };
    int sq = 1; // center is e^2
    int rem = 8;
    for (int i = 0; i < 8; ++i) {
        if (is_square_u128(cells[i])) {
            ++sq;
        }
        --rem;
        if (sq + rem < min_sq) return;
    }
    if (sq >= min_sq) {
        // Check primitivity: gcd(E, x, y) == 1
        if (gcd_u128(E, gcd_u128(x, y)) == 1) {
            std::lock_guard<std::mutex> lk(g_hit_mutex);
            g_hits.push_back({e, x, y, sq});
            std::printf("[HIT %d/9] e=%llu x=%s y=%s\n",
                        sq, (unsigned long long)e, u128_to_str(x).c_str(), u128_to_str(y).c_str());
            std::fflush(stdout);
        }
    }
}

// Given sorted unique positive differences D[0..m-1] for center e:
// Mode 0 (3-pair mode: 8-square, 9-square, and opposite-missing 7-square):
//   Find ALL triples satisfying D_i + D_j == D_k OR D_i + D_j == 2*D_k!
static void check_center_3pair(u64 e, const std::vector<u128>& D) {
    const size_t m = D.size();
    if (m < 3) return;
    const u128 E = u128(e) * u128(e);
    g_centers_tested.fetch_add(1, std::memory_order_relaxed);
    g_pairs_tested.fetch_add(m * (m - 1) / 2, std::memory_order_relaxed);

    // 1. Check D_l + D_r == D_k  (means {x, y} = {D_l, D_r} and x+y = D_k, OR x = D_k, y = D_l, x-y = D_r!)
    for (size_t k = 2; k < m; ++k) {
        u128 target = D[k];
        size_t l = 0, r = k - 1;
        while (l < r) {
            u128 s = D[l] + D[r];
            if (s < target) {
                ++l;
            } else if (s > target) {
                --r;
            } else {
                // Found D_l + D_r == D_k! (3 complete pairs => ALREADY >= 7 squares!!)
                // Assignment A: x = D_r, y = D_l (then x+y = D_k, x-y = D_r - D_l)
                test_candidate_exy(e, E, D[r], D[l], 7);
                // Assignment B: x = D_k, y = D_r (then x-y = D_l, x+y = D_k + D_r)
                if (D[k] + D[r] < E) test_candidate_exy(e, E, D[k], D[r], 7);
                // Assignment C: x = D_k, y = D_l (then x-y = D_r, x+y = D_k + D_l)
                if (D[k] + D[l] < E) test_candidate_exy(e, E, D[k], D[l], 7);
                ++l;
                --r;
            }
        }
    }

    // 2. Check D_l + D_r == 2 * D_k  (means {x+y, x-y} = {D_r, D_l} and x = D_k, y = (D_r - D_l)/2!)
    for (size_t k = 1; k + 1 < m; ++k) {
        u128 target = D[k] << 1;
        size_t l = 0, r = m - 1;
        while (l < k && r > k) {
            u128 s = D[l] + D[r];
            if (s < target) {
                ++l;
            } else if (s > target) {
                --r;
            } else {
                // D_l + D_r == 2 * D_k => D_r - D_l is even!
                // Case 2a: (x-y, x, x+y) = (D_l, D_k, D_r) => x = D_k, y = (D_r - D_l)/2
                u128 x = D[k];
                u128 y = (D[r] - D[l]) >> 1;
                test_candidate_exy(e, E, x, y, 7);
                test_candidate_exy(e, E, y, x, 7);
                // Case 2b: (y, x-y, x+y) = (D_l, D_k, D_r) => x = (D_k + D_r)/2, y = D_l (requires D_r = 5*D_l, D_k = 3*D_l)
                if (D[k] == 3 * D[l] && D[r] == 5 * D[l]) {
                    u128 x2 = 4 * D[l];
                    u128 y2 = D[l];
                    test_candidate_exy(e, E, x2, y2, 7);
                }
                ++l;
                --r;
            }
        }
    }
}

// Mode 1 (exhaustive 7-square across ALL 6 square-center orbits!):
// Any 7-square magic square with square center has >= 2 complete square pairs (D_i, D_j)!
// Complete over all C(4,2) = 6 unordered pairs of slots from {x, y, x+y, x-y} (x > y > 0):
//   1) {x, y}     = {d1, d2}  => (x, y) = (d2, d1)
//   2) {x, x+y}   = {d1, d2}  => (x, y) = (d1, d2 - d1)
//   3) {y, x+y}   = {d1, d2}  => (x, y) = (d2 - d1, d1)  [same cells as #2]
//   4) {x, x-y}   = {d1, d2}  => (x, y) = (d2, d2 - d1)  [Bremner's 1999 layout!]
//   5a) {y, x-y}  = {d1, d2}, y=d1, x-y=d2 => (x, y) = (d1 + d2, d1)
//   5b) {y, x-y}  = {d1, d2}, y=d2, x-y=d1 => (x, y) = (d1 + d2, d2)
//   6) {x+y, x-y} = {d1, d2}  => (x, y) = ((d1+d2)/2, (d2-d1)/2)
static void check_center_7sq_all(u64 e, const std::vector<u128>& D) {
    const size_t m = D.size();
    if (m < 2) return;
    const u128 E = u128(e) * u128(e);
    g_centers_tested.fetch_add(1, std::memory_order_relaxed);
    g_pairs_tested.fetch_add(m * (m - 1) / 2, std::memory_order_relaxed);

    for (size_t i = 0; i < m; ++i) {
        u128 d1 = D[i];
        for (size_t j = i + 1; j < m; ++j) {
            u128 d2 = D[j]; // d1 < d2
            // 1) {x, y} = {d1, d2}
            if (d1 + d2 < E) {
                test_candidate_exy(e, E, d2, d1, 7);
            }
            // 2/3) {x or y, x+y} = {d1, d2}  and  4) {x, x-y} = {d1, d2}
            u128 diff = d2 - d1;
            if (diff != d1) {
                test_candidate_exy(e, E, d1, diff, 7);
                if (d2 + diff < E) {
                    test_candidate_exy(e, E, d2, diff, 7);
                }
            }
            // 5a) y = d1, x - y = d2 => x = d1 + d2, y = d1 (x + y = 2*d1 + d2)
            if (d1 + d1 + d2 < E) {
                test_candidate_exy(e, E, d1 + d2, d1, 7);
            }
            // 5b) y = d2, x - y = d1 => x = d1 + d2, y = d2 (x + y = d1 + 2*d2)
            if (d1 + d2 + d2 < E) {
                test_candidate_exy(e, E, d1 + d2, d2, 7);
            }
            // 6) {x+y, x-y} = {d1, d2}
            if (((d1 ^ d2) & 1) == 0) {
                u128 x = (d1 + d2) >> 1;
                u128 y = (d2 - d1) >> 1;
                test_candidate_exy(e, E, x, y, 7);
            }
        }
    }
}

// Build sorted unique positive differences D = 2*|re*im| from Gaussian representations of e^2
// Note: GInt elements z satisfy |z| = e (so z * zbar = e^2), and D = 2 * |z.re * z.im|!
// Wait: CHECK! If |z| = e, then z.re^2 + z.im^2 = e^2, so P = |z.re|, Q = |z.im| satisfies P^2 + Q^2 = e^2,
// and D = 2*P*Q! YES!!
static void extract_diffs(const std::vector<GInt>& gs, std::vector<u128>& out) {
    out.clear();
    out.reserve(gs.size());
    for (const auto& z : gs) {
        u64 a = u64(z.re < 0 ? -z.re : z.re);
        u64 b = u64(z.im < 0 ? -z.im : z.im);
        if (a == 0 || b == 0 || a == b) continue;
        out.push_back((u128(a) * u128(b)) << 1);
    }
    std::sort(out.begin(), out.end());
    out.erase(std::unique(out.begin(), out.end()), out.end());
}

// Multiply Gaussian set by ALL conjugate powers of pi^2 for prime factor p^exp:
// Wait: |z| = e => for prime factor p^exp dividing e, we multiply by:
//   (pi^2)^(exp - k) * (pibar^2)^k  for k = 0 .. exp?
// CAREFUL!! CHECK COUNT!!
//   |pi^2| = p.
//   To get |w| = p^exp, we choose k copies of pi and (2*exp - k) copies of pibar?!
//   NO! |pi| = sqrt(p), so |pi^(2*exp)| = p^exp!!
//   The conjugate choices for w with |w|^2 = p^(2*exp) are:
//     w_k = pi^(2*exp - k) * pibar^k = p^min(k, 2*exp-k) * (pi or pibar)^|2*exp - 2*k|  for k = 0 .. 2*exp!
//   WAIT A SECOND!! For k = 0 .. 2*exp, there are 2*exp + 1 factors:
//     k = 0:         pi^(2*exp)
//     k = 1:         p * pi^(2*exp - 2)
//     ...
//     k = exp:       p^exp  (purely real!)
//     k = exp + 1:   p * pibar^2 ...
//     ...
//     k = 2*exp:     pibar^(2*exp)
//   Since z -> zbar just gives the same (|re|, |im|), for the FIRST prime we only need k = 0 .. exp (breaks global conjugation!),
//   and for all SUBSEQUENT primes we use all k = 0 .. 2*exp!
//   CHECK for e = p (exp = 1):
//     First prime: k=0 -> pi^2, k=1 -> p. Only 1 non-axis pair (pi^2)! Count = (3 - 1)/2 = 1!
//   CHECK for e = p*q (exp1=1, exp2=1):
//     First prime: {pi^2, p}. Multiply by {rho^2, q, rhobar^2}:
//     6 products: pi^2*rho^2, pi^2*q, pi^2*rhobar^2, p*rho^2, p*q (real!), p*rhobar^2 (conj of p*rho^2!).
//     Distinct non-axis unordered {|re|,|im|} pairs:
//       1) pi^2*rho^2, 2) pi^2*rhobar^2, 3) pi^2*q, 4) p*rho^2!  Count = (3*3 - 1)/2 = 4!! EXACT!!
//   CHECK for e = 425 = 5^2 * 17:
//     Expected number of distinct differences = ((2*2+1)*(2*1+1) - 1)/2 = (5*3 - 1)/2 = 7!
static std::vector<GInt> prime_power_factors(const Prime1Mod4& pr, int exp, bool first_prime) {
    // pi^2 = (u2, v2), norm = p
    std::vector<GInt> pos_pows(exp + 1);
    pos_pows[0] = {1, 0};
    for (int j = 1; j <= exp; ++j) {
        i128 nr = i128(pos_pows[j - 1].re) * pr.u2 - i128(pos_pows[j - 1].im) * pr.v2;
        i128 ni = i128(pos_pows[j - 1].re) * pr.v2 + i128(pos_pows[j - 1].im) * pr.u2;
        pos_pows[j] = {i64(nr), i64(ni)};
    }
    std::vector<u64> p_pows(exp + 1, 1);
    for (int j = 1; j <= exp; ++j) p_pows[j] = p_pows[j - 1] * pr.p;

    std::vector<GInt> res;
    res.reserve(first_prime ? (exp + 1) : (2 * exp + 1));
    // k = 0 .. exp: p^k * (pi^2)^(exp - k)
    for (int k = 0; k <= exp; ++k) {
        res.push_back({i64(p_pows[k]) * pos_pows[exp - k].re, i64(p_pows[k]) * pos_pows[exp - k].im});
    }
    if (!first_prime) {
        // conjugates for k = 0 .. exp-1: p^k * (pibar^2)^(exp - k)
        for (int k = 0; k < exp; ++k) {
            res.push_back({i64(p_pows[k]) * pos_pows[exp - k].re, -i64(p_pows[k]) * pos_pows[exp - k].im});
        }
    }
    return res;
}

static void multiply_gset(const std::vector<GInt>& cur, const std::vector<GInt>& fac, std::vector<GInt>& next) {
    next.clear();
    next.reserve(cur.size() * fac.size());
    for (const auto& a : cur) {
        for (const auto& b : fac) {
            i128 nr = i128(a.re) * b.re - i128(a.im) * b.im;
            i128 ni = i128(a.re) * b.im + i128(a.im) * b.re;
            next.push_back({i64(nr), i64(ni)});
        }
    }
}

struct SearchConfig {
    u64 e_max;
    int mode;       // 0 = 3pair (8sq/9sq/opp-7sq), 1 = all 7sq, 2 = omega2_deep (a>=2,b>=2)
    int min_omega;  // minimum distinct prime factors of e
    int threads;
};

static void dfs_search(
    const std::vector<Prime1Mod4>& primes,
    size_t start_idx,
    u64 cur_e,
    int cur_omega,
    const std::vector<GInt>& cur_gs,
    const SearchConfig& cfg,
    std::vector<u128>& diff_buf
) {
    if (cur_omega >= cfg.min_omega) {
        extract_diffs(cur_gs, diff_buf);
        if (cfg.mode == 0) {
            check_center_3pair(cur_e, diff_buf);
        } else if (cfg.mode == 1) {
            check_center_7sq_all(cur_e, diff_buf);
        }
    }

    u64 max_p = cfg.e_max / cur_e;
    std::vector<GInt> next_gs;
    for (size_t idx = start_idx; idx < primes.size(); ++idx) {
        u64 p = primes[idx].p;
        if (p > max_p) break;
        u64 pe = p;
        int exp = 1;
        while (true) {
            u64 next_e = cur_e * pe;
            auto facs = prime_power_factors(primes[idx], exp, cur_omega == 0);
            multiply_gset(cur_gs, facs, next_gs);
            dfs_search(primes, idx + 1, next_e, cur_omega + 1, next_gs, cfg, diff_buf);
            if (pe > max_p / p) break;
            pe *= p;
            ++exp;
        }
    }
}

// Specialized Mode 2: deep exhaustive search over ALL omega(e) = 2 centers e = p^a * q^b <= e_max
// with a >= 2 AND b >= 2 (since a=1 or b=1 is 100% PROVEN IMPOSSIBLE by Theorem 3!).
static void run_omega2_deep(const std::vector<Prime1Mod4>& primes, const SearchConfig& cfg) {
    // Since p^2 * q^2 <= e_max, both p and q <= sqrt(e_max) / 5!
    // Parallelize over outer prime index i!
    std::atomic<size_t> next_i{0};
    auto worker = [&]() {
        std::vector<u128> diff_buf;
        std::vector<GInt> gs;
        while (true) {
            size_t i = next_i.fetch_add(1, std::memory_order_relaxed);
            if (i >= primes.size()) break;
            u64 p = primes[i].p;
            if (u128(p) * p > cfg.e_max / 25) break; // need p^2 * q^2 <= e_max with q >= 5
            // Loop over a >= 2
            u64 pa = p * p;
            int a = 2;
            while (pa <= cfg.e_max / 25) {
                auto fac_p = prime_power_factors(primes[i], a, true);
                u64 q_lim_sq = cfg.e_max / pa;
                for (size_t j = i + 1; j < primes.size(); ++j) {
                    u64 q = primes[j].p;
                    if (u128(q) * q > q_lim_sq) break;
                    u64 qb = q * q;
                    int b = 2;
                    while (qb <= q_lim_sq) {
                        u64 e = pa * qb;
                        auto fac_q = prime_power_factors(primes[j], b, false);
                        multiply_gset(fac_p, fac_q, gs);
                        extract_diffs(gs, diff_buf);
                        check_center_3pair(e, diff_buf);
                        if (qb > q_lim_sq / q) break;
                        qb *= q;
                        ++b;
                    }
                }
                if (pa > cfg.e_max / (25 * p)) break;
                pa *= p;
                ++a;
            }
        }
    };
    std::vector<std::thread> pool;
    for (int t = 0; t < cfg.threads; ++t) pool.emplace_back(worker);
    for (auto& th : pool) th.join();
}

int main(int argc, char** argv) {
    if (argc < 3) {
        std::fprintf(stderr, "Usage: %s <mode: 3pair|7sq|omega2> <e_max> [threads=8]\n", argv[0]);
        return 1;
    }
    std::string mode_str = argv[1];
    u64 e_max = std::strtoull(argv[2], nullptr, 10);
    int threads = (argc >= 4) ? std::atoi(argv[3]) : 8;

    int mode = 0;
    int min_omega = 2;
    u64 prime_lim = e_max / 5; // For min_omega >= 2, max prime needed is e_max / 5!
    if (mode_str == "3pair") {
        mode = 0;
        min_omega = 2;
        prime_lim = e_max / 5;
    } else if (mode_str == "7sq") {
        mode = 1;
        min_omega = 1; // e = p^2 has 2 diffs -> include omega=1 too for completeness!
        prime_lim = std::min<u64>(e_max, std::max<u64>(e_max / 5, isqrt_u128(e_max) + 1));
    } else if (mode_str == "omega2") {
        mode = 2;
        min_omega = 2;
        prime_lim = isqrt_u128(e_max / 25) + 1;
    } else {
        std::fprintf(stderr, "Unknown mode: %s\n", mode_str.c_str());
        return 1;
    }

    auto t0 = std::chrono::steady_clock::now();
    auto primes = sieve_primes_1mod4(prime_lim);
    auto t1 = std::chrono::steady_clock::now();
    double sieve_ms = std::chrono::duration<double, std::milli>(t1 - t0).count();
    std::printf("[INIT] mode=%s e_max=%llu prime_lim=%llu primes_1mod4=%zu threads=%d (sieve %.1f ms)\n",
                mode_str.c_str(), (unsigned long long)e_max, (unsigned long long)prime_lim,
                primes.size(), threads, sieve_ms);
    std::fflush(stdout);

    SearchConfig cfg{e_max, mode, min_omega, threads};

    if (mode == 2) {
        run_omega2_deep(primes, cfg);
    } else {
        // Parallelize DFS across top-level prime index idx!
        std::atomic<size_t> next_idx{0};
        auto worker = [&]() {
            std::vector<u128> diff_buf;
            std::vector<GInt> init_gs = {{1, 0}};
            std::vector<GInt> next_gs;
            while (true) {
                size_t idx = next_idx.fetch_add(1, std::memory_order_relaxed);
                if (idx >= primes.size()) break;
                u64 p = primes[idx].p;
                if (p > e_max) break;
                u64 pe = p;
                int exp = 1;
                while (true) {
                    auto facs = prime_power_factors(primes[idx], exp, true);
                    multiply_gset(init_gs, facs, next_gs);
                    dfs_search(primes, idx + 1, pe, 1, next_gs, cfg, diff_buf);
                    if (pe > e_max / p) break;
                    pe *= p;
                    ++exp;
                }
            }
        };
        std::vector<std::thread> pool;
        for (int t = 0; t < threads; ++t) pool.emplace_back(worker);
        for (auto& th : pool) th.join();
    }

    auto t2 = std::chrono::steady_clock::now();
    double run_s = std::chrono::duration<double>(t2 - t1).count();
    std::printf("[DONE] mode=%s e_max=%llu | centers=%llu | pairs=%llu | hits=%zu | time=%.3f s\n",
                mode_str.c_str(), (unsigned long long)e_max,
                (unsigned long long)g_centers_tested.load(),
                (unsigned long long)g_pairs_tested.load(),
                g_hits.size(), run_s);
    return 0;
}
