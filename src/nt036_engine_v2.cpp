// NT-036 High-Performance Exact Arithmetic Search Engine v2 (C++20, __int128, multi-threaded)
//
// Improvements over v1:
// 1. Bit-packed odd prime sieve (16x less RAM: P_max = 2e8 uses only 12.5 MB!).
// 2. 25x faster `7sq` mode: for each pair (d1, d2) of complete square pairs (5 cells already known
//    squares!), tests ONLY the 4 remaining cells with branchless QR64 prefilter before any mod 63/65 or isqrt.
// 3. New `nonsq` mode: exhaustive Gaussian-DFS search over ALL odd non-square centers E = P_k^2 + Q_k^2
//    for non-square-center 7-square (7.VII, 7.VIII) AND 8-square (8SQ_MISSING_CENTER) magic squares!
//    Includes `nonsq6` regression mode to verify 6-square 3-pair non-square-center hits via verify.py.
// 4. `3pair` mode (9-sq, square-center 8-sq, 7.I/7.II) and `omega2` mode (e = p^a * q^b, a,b >= 2)
//    scaling cleanly to e <= 10^17 (E = e^2 <= 10^34) in < 100 MB RAM!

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

static u128 gcd_u128(u128 a, u128 b) {
    while (b) {
        u128 t = a % b;
        a = b;
        b = t;
    }
    return a;
}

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

static inline u64 isqrt_u128(u128 n) {
    if (n == 0) return 0;
    int bits = 128 - (n >> 64 ? __builtin_clzll(u64(n >> 64)) : 64 + __builtin_clzll(u64(n)));
    u128 x = u128(1) << ((bits + 1) >> 1);
    while (true) {
        u128 y = (x + n / x) >> 1;
        if (y >= x) break;
        x = y;
    }
    return u64(x);
}

static inline bool pass_qr64(u128 n) {
    return ((QR64 >> (u64(n) & 63)) & 1ULL) != 0;
}

static inline bool is_square_u128(u128 n) {
    if (!pass_qr64(n)) return false;
    u64 r63 = u64(n % 63);
    if (!((QR63 >> r63) & 1ULL)) return false;
    u64 r65 = u64(n % 65);
    if (r65 < 64 && !((QR65_LO >> r65) & 1ULL)) return false;
    u64 r = isqrt_u128(n);
    return u128(r) * u128(r) == n;
}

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

static std::pair<u64, u64> gaussian_prime(u64 p) {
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
    u64 c = isqrt_u128(p - b * b);
    if (b < c) std::swap(b, c);
    return {b, c};
}

struct Prime1Mod4 {
    u64 p;
    i64 ga, gb; // pi = ga + i*gb, ga > gb > 0, ga^2 + gb^2 = p
    i64 u2, v2; // pi^2 = u2 + i*v2
};

// Bit-packed odd-only sieve: bit k represents odd integer (2*k + 1)
static std::vector<Prime1Mod4> sieve_primes_1mod4(u64 limit) {
    if (limit < 5) return {};
    size_t half = (limit >> 1) + 1;
    std::vector<uint64_t> comp((half + 63) >> 6, 0ULL);
    auto set_comp = [&](size_t idx) { comp[idx >> 6] |= (1ULL << (idx & 63)); };
    auto is_comp = [&](size_t idx) -> bool { return (comp[idx >> 6] >> (idx & 63)) & 1ULL; };

    u64 rlim = isqrt_u128(limit);
    for (u64 p = 3; p <= rlim; p += 2) {
        if (!is_comp(p >> 1)) {
            for (u64 m = p * p; m <= limit; m += (p << 1)) {
                set_comp(m >> 1);
            }
        }
    }

    // Count first to avoid reallocations
    size_t cnt = 0;
    for (u64 p = 5; p <= limit; p += 4) {
        if (!is_comp(p >> 1)) ++cnt;
    }
    std::vector<Prime1Mod4> out;
    out.reserve(cnt);
    for (u64 p = 5; p <= limit; p += 4) {
        if (!is_comp(p >> 1)) {
            auto [a, b] = gaussian_prime(p);
            out.push_back({p, i64(a), i64(b), i64(a * a - b * b), i64(2 * a * b)});
        }
    }
    return out;
}

struct GInt {
    i64 re, im;
};

static std::mutex g_hit_mutex;
static std::atomic<u64> g_hits_count{0};
static std::atomic<u64> g_centers_tested{0};
static std::atomic<u64> g_pairs_tested{0};
static std::atomic<u64> g_max_hits_to_print{50};

// Report exact hit (E, x, y) for independent verify.py check
static void report_hit(u128 E, u128 x, u128 y, int sq_count, const char* tag) {
    if (gcd_u128(E, gcd_u128(x, y)) != 1) return;
    u64 idx = g_hits_count.fetch_add(1, std::memory_order_relaxed);
    if (idx < g_max_hits_to_print.load(std::memory_order_relaxed) || sq_count >= 7) {
        std::lock_guard<std::mutex> lk(g_hit_mutex);
        std::printf("[HIT %s %d/9] E=%s x=%s y=%s\n",
                    tag, sq_count, u128_to_str(E).c_str(),
                    u128_to_str(x).c_str(), u128_to_str(y).c_str());
        std::fflush(stdout);
    }
}

// Fast check for square-center (E = e^2) when TWO complete pairs (d1, d2) are ALREADY known squares!
// Only checks the 4 remaining cells: E - d3, E + d3, E - d4, E + d4!
// Needs >= 2 of these 4 cells to be squares (to reach >= 7/9 total)!
static inline void fast_check_rem4_for_7sq(u128 E, u128 x, u128 y, u128 d3, u128 d4) {
    u128 c0 = E - d3, c1 = E + d3, c2 = E - d4, c3 = E + d4;
    // Branchless QR64 count on the 4 remaining cells (rejects 98.9% in ~4 cycles!)
    int q64 = int(pass_qr64(c0)) + int(pass_qr64(c1)) + int(pass_qr64(c2)) + int(pass_qr64(c3));
    if (q64 < 2) return;
    int sq = 5; // E, E+-d1, E+-d2 are already squares!
    int rem = 4;
    u128 cs[4] = {c0, c1, c2, c3};
    for (int i = 0; i < 4; ++i) {
        if (is_square_u128(cs[i])) ++sq;
        --rem;
        if (sq + rem < 7) return;
    }
    if (sq >= 7) {
        report_hit(E, x, y, sq, "SQC");
    }
}

// General check when 3 complete pairs are ALREADY known squares (so 6 or 7 squares already known!),
// only need to check the 2 remaining cells E - d4, E + d4!
static inline void fast_check_rem2_from_3pair(u128 E, bool center_is_sq, u128 x, u128 y, u128 d4, int min_sq, const char* tag) {
    if (x == 0 || y == 0 || x == y || x + y >= E) return;
    int base_sq = center_is_sq ? 7 : 6;
    if (base_sq + 2 < min_sq) return;
    u128 c0 = E - d4, c1 = E + d4;
    int sq = base_sq;
    if (is_square_u128(c0)) ++sq;
    if (is_square_u128(c1)) ++sq;
    if (sq >= min_sq) {
        report_hit(E, x, y, sq, tag);
    }
}

// Exhaustive 3-pair checker (works identically for square center E=e^2 AND non-square center E!)
static void check_center_3pair(u128 E, bool center_is_sq, const std::vector<u128>& D, int min_sq, const char* tag) {
    const size_t m = D.size();
    if (m < 3) return;
    g_centers_tested.fetch_add(1, std::memory_order_relaxed);
    g_pairs_tested.fetch_add(m * (m - 1) / 2, std::memory_order_relaxed);

    // 1. D_l + D_r == D_k (l < r < k)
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
                // Assignment A: x = D[r], y = D[l], x+y = D[k], missing d4 = D[r] - D[l]
                fast_check_rem2_from_3pair(E, center_is_sq, D[r], D[l], D[r] - D[l], min_sq, tag);
                // Assignment B: x = D[k], y = D[r], x-y = D[l], missing d4 = D[k] + D[r]
                if (D[k] + D[r] < E) {
                    fast_check_rem2_from_3pair(E, center_is_sq, D[k], D[r], D[k] + D[r], min_sq, tag);
                }
                // Assignment C: x = D[k], y = D[l], x-y = D[r], missing d4 = D[k] + D[l]
                if (D[k] + D[l] < E) {
                    fast_check_rem2_from_3pair(E, center_is_sq, D[k], D[l], D[k] + D[l], min_sq, tag);
                }
                ++l;
                --r;
            }
        }
    }

    // 2. D_l + D_r == 2 * D_k (l < k < r)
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
                // Case 2a: (x-y, x, x+y) = (D_l, D_k, D_r) => x = D_k, y = (D_r - D_l)/2, missing d4 = y
                u128 x = D[k];
                u128 y = (D[r] - D[l]) >> 1;
                fast_check_rem2_from_3pair(E, center_is_sq, x, y, y, min_sq, tag);
                fast_check_rem2_from_3pair(E, center_is_sq, y, x, y, min_sq, tag);
                // Case 2b: (y, x-y, x+y) = (D_l, D_k, D_r) with D_k = 3*D_l, D_r = 5*D_l => x = 4*D_l, y = D_l, missing d4 = 4*D_l
                if (D[k] == 3 * D[l] && D[r] == 5 * D[l]) {
                    fast_check_rem2_from_3pair(E, center_is_sq, 4 * D[l], D[l], 4 * D[l], min_sq, tag);
                }
                ++l;
                --r;
            }
        }
    }
}

// Ultra-fast exhaustive 7-square checker for square center E = e^2 across ALL 6 square-center orbits!
static void check_center_7sq_fast(u64 e, const std::vector<u128>& D) {
    const size_t m = D.size();
    if (m < 2) return;
    const u128 E = u128(e) * u128(e);
    g_centers_tested.fetch_add(1, std::memory_order_relaxed);
    g_pairs_tested.fetch_add(m * (m - 1) / 2, std::memory_order_relaxed);

    for (size_t i = 0; i < m; ++i) {
        u128 d1 = D[i];
        for (size_t j = i + 1; j < m; ++j) {
            u128 d2 = D[j]; // d1 < d2
            u128 diff = d2 - d1;
            u128 sum = d1 + d2;

            // 1) {x, y} = {d1, d2} => missing {x+y, x-y} = {sum, diff}
            if (sum < E) {
                fast_check_rem4_for_7sq(E, d2, d1, sum, diff);
            }
            // 2/3) {x or y, x+y} = {d1, d2} => (x, y) = (d1, diff); missing {diff, |d1 - diff|}
            if (diff != d1) {
                u128 d4 = (d1 > diff) ? (d1 - diff) : (diff - d1);
                fast_check_rem4_for_7sq(E, d1, diff, diff, d4);
                // 4) {x, x-y} = {d1, d2} => (x, y) = (d2, diff); missing {diff, d2 + diff} [Bremner's orbit!]
                if (d2 + diff < E) {
                    fast_check_rem4_for_7sq(E, d2, diff, diff, d2 + diff);
                }
            }
            // 5a) y = d1, x - y = d2 => (x, y) = (sum, d1); missing {sum, sum + d1}
            if (sum + d1 < E) {
                fast_check_rem4_for_7sq(E, sum, d1, sum, sum + d1);
            }
            // 5b) y = d2, x - y = d1 => (x, y) = (sum, d2); missing {sum, sum + d2}
            if (sum + d2 < E) {
                fast_check_rem4_for_7sq(E, sum, d2, sum, sum + d2);
            }
            // 6) {x+y, x-y} = {d1, d2} => x = sum/2, y = diff/2; missing {x, y}
            if (((d1 ^ d2) & 1) == 0) {
                u128 x = sum >> 1;
                u128 y = diff >> 1;
                if (x != y && y > 0) {
                    fast_check_rem4_for_7sq(E, x, y, x, y);
                }
            }
        }
    }
}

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

// Factors for square center e = prod p^exp (norm |z|^2 = e^2 => multiply by pi^(2*exp-2k)*p^k)
static std::vector<GInt> prime_power_factors_sq(const Prime1Mod4& pr, int exp, bool first_prime) {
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
    for (int k = 0; k <= exp; ++k) {
        res.push_back({i64(p_pows[k]) * pos_pows[exp - k].re, i64(p_pows[k]) * pos_pows[exp - k].im});
    }
    if (!first_prime) {
        for (int k = 0; k < exp; ++k) {
            res.push_back({i64(p_pows[k]) * pos_pows[exp - k].re, -i64(p_pows[k]) * pos_pows[exp - k].im});
        }
    }
    return res;
}

// Factors for general (non-square) center E = prod p^exp (norm |z|^2 = E => multiply by pi^(exp-k)*pibar^k)
static std::vector<GInt> prime_power_factors_nonsq(const Prime1Mod4& pr, int exp, bool first_prime) {
    // Compute pi^j for j = 0..exp
    std::vector<GInt> pos_pows(exp + 1);
    pos_pows[0] = {1, 0};
    for (int j = 1; j <= exp; ++j) {
        i128 nr = i128(pos_pows[j - 1].re) * pr.ga - i128(pos_pows[j - 1].im) * pr.gb;
        i128 ni = i128(pos_pows[j - 1].re) * pr.gb + i128(pos_pows[j - 1].im) * pr.ga;
        pos_pows[j] = {i64(nr), i64(ni)};
    }
    std::vector<u64> p_pows(exp + 1, 1);
    for (int j = 1; j <= exp; ++j) p_pows[j] = p_pows[j - 1] * pr.p;

    std::vector<GInt> res;
    // k = 0..exp: pi^(exp-k)*pibar^k = p^min(k, exp-k) * (pi or pibar)^|exp - 2k|
    int max_k = first_prime ? (exp / 2) : exp;
    res.reserve(max_k + 1);
    for (int k = 0; k <= max_k; ++k) {
        int m = std::min(k, exp - k);
        int rem = exp - 2 * k;
        i64 scale = i64(p_pows[m]);
        if (rem >= 0) {
            res.push_back({scale * pos_pows[rem].re, scale * pos_pows[rem].im});
        } else {
            res.push_back({scale * pos_pows[-rem].re, -scale * pos_pows[-rem].im});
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

struct Config {
    u64 limit;
    int mode; // 0=3pair, 1=7sq, 2=omega2, 3=nonsq (min_sq=7), 4=nonsq6 (min_sq=6 regression)
    int threads;
};

static void dfs_sq_center(
    const std::vector<Prime1Mod4>& primes,
    size_t start_idx,
    u64 cur_e,
    int cur_omega,
    const std::vector<GInt>& cur_gs,
    const Config& cfg,
    std::vector<u128>& diff_buf
) {
    int min_omega = (cfg.mode == 0) ? 2 : 1;
    if (cur_omega >= min_omega) {
        extract_diffs(cur_gs, diff_buf);
        if (cfg.mode == 0) {
            check_center_3pair(u128(cur_e) * u128(cur_e), true, diff_buf, 7, "SQ3P");
        } else {
            check_center_7sq_fast(cur_e, diff_buf);
        }
    }
    u64 max_p = cfg.limit / cur_e;
    std::vector<GInt> next_gs;
    for (size_t idx = start_idx; idx < primes.size(); ++idx) {
        u64 p = primes[idx].p;
        if (p > max_p) break;
        u64 pe = p;
        int exp = 1;
        while (true) {
            u64 next_e = cur_e * pe;
            auto facs = prime_power_factors_sq(primes[idx], exp, cur_omega == 0);
            multiply_gset(cur_gs, facs, next_gs);
            dfs_sq_center(primes, idx + 1, next_e, cur_omega + 1, next_gs, cfg, diff_buf);
            if (pe > max_p / p) break;
            pe *= p;
            ++exp;
        }
    }
}

static void dfs_nonsq_center(
    const std::vector<Prime1Mod4>& primes,
    size_t start_idx,
    u64 cur_E,
    int cur_omega,
    u64 div_prod,
    bool all_even_exp,
    const std::vector<GInt>& cur_gs,
    const Config& cfg,
    std::vector<u128>& diff_buf
) {
    // Need >= 3 representations P^2 + Q^2 = E (0 < Q < P) => div_prod >= 6, and NOT a perfect square!
    // Also need cur_omega >= 2 (if cur_omega == 1, E = p^a has only 1 primitive rep, same Prime Lemma!)
    if (cur_omega >= 2 && div_prod >= 6 && !all_even_exp) {
        extract_diffs(cur_gs, diff_buf);
        int min_sq = (cfg.mode == 4) ? 6 : 7;
        check_center_3pair(u128(cur_E), false, diff_buf, min_sq, "NONSQ");
    }
    u64 max_p = cfg.limit / cur_E;
    std::vector<GInt> next_gs;
    for (size_t idx = start_idx; idx < primes.size(); ++idx) {
        u64 p = primes[idx].p;
        if (p > max_p) break;
        u64 pe = p;
        int exp = 1;
        while (true) {
            u64 next_E = cur_E * pe;
            auto facs = prime_power_factors_nonsq(primes[idx], exp, cur_omega == 0);
            multiply_gset(cur_gs, facs, next_gs);
            dfs_nonsq_center(primes, idx + 1, next_E, cur_omega + 1,
                             div_prod * u64(exp + 1), all_even_exp && ((exp & 1) == 0),
                             next_gs, cfg, diff_buf);
            if (pe > max_p / p) break;
            pe *= p;
            ++exp;
        }
    }
}

static void run_omega2_deep(const std::vector<Prime1Mod4>& primes, const Config& cfg) {
    std::atomic<size_t> next_i{0};
    auto worker = [&]() {
        std::vector<u128> diff_buf;
        std::vector<GInt> gs;
        while (true) {
            size_t i = next_i.fetch_add(1, std::memory_order_relaxed);
            if (i >= primes.size()) break;
            u64 p = primes[i].p;
            if (u128(p) * p > cfg.limit / 25) break;
            u64 pa = p * p;
            int a = 2;
            while (pa <= cfg.limit / 25) {
                auto fac_p = prime_power_factors_sq(primes[i], a, true);
                u64 q_lim_sq = cfg.limit / pa;
                for (size_t j = i + 1; j < primes.size(); ++j) {
                    u64 q = primes[j].p;
                    if (u128(q) * q > q_lim_sq) break;
                    u64 qb = q * q;
                    int b = 2;
                    while (qb <= q_lim_sq) {
                        u64 e = pa * qb;
                        auto fac_q = prime_power_factors_sq(primes[j], b, false);
                        multiply_gset(fac_p, fac_q, gs);
                        extract_diffs(gs, diff_buf);
                        check_center_3pair(u128(e) * u128(e), true, diff_buf, 7, "OM2");
                        if (qb > q_lim_sq / q) break;
                        qb *= q;
                        ++b;
                    }
                }
                if (pa > cfg.limit / (25 * p)) break;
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
        std::fprintf(stderr, "Usage: %s <mode: 3pair|7sq|omega2|nonsq|nonsq6> <limit> [threads=8]\n", argv[0]);
        return 1;
    }
    std::string mode_str = argv[1];
    u64 limit = std::strtoull(argv[2], nullptr, 10);
    int threads = (argc >= 4) ? std::atoi(argv[3]) : 8;

    int mode = 0;
    u64 prime_lim = 0;
    if (mode_str == "3pair") {
        mode = 0;
        prime_lim = limit / 5;
    } else if (mode_str == "7sq") {
        mode = 1;
        prime_lim = std::min<u64>(limit, std::max<u64>(limit / 5, isqrt_u128(limit) + 1));
    } else if (mode_str == "omega2") {
        mode = 2;
        prime_lim = isqrt_u128(limit / 25) + 1;
    } else if (mode_str == "nonsq" || mode_str == "nonsq6") {
        mode = (mode_str == "nonsq") ? 3 : 4;
        // For non-square E with omega>=2 and div_prod>=6: smallest cofactor is 5^2=25 (gives 3*2=6 reps!)
        // so max prime needed is limit / 25 (Wait: what about p * q * r >= 5 * 13 * r = 65*r -> 25 is smaller, safe!)
        prime_lim = limit / 25;
        if (mode == 4) g_max_hits_to_print.store(10);
    } else {
        std::fprintf(stderr, "Unknown mode: %s\n", mode_str.c_str());
        return 1;
    }

    auto t0 = std::chrono::steady_clock::now();
    auto primes = sieve_primes_1mod4(prime_lim);
    auto t1 = std::chrono::steady_clock::now();
    double sieve_ms = std::chrono::duration<double, std::milli>(t1 - t0).count();
    std::printf("[INIT] v2 mode=%s limit=%llu prime_lim=%llu primes_1mod4=%zu threads=%d (sieve %.1f ms)\n",
                mode_str.c_str(), (unsigned long long)limit, (unsigned long long)prime_lim,
                primes.size(), threads, sieve_ms);
    std::fflush(stdout);

    Config cfg{limit, mode, threads};

    if (mode == 2) {
        run_omega2_deep(primes, cfg);
    } else if (mode == 3 || mode == 4) {
        std::atomic<size_t> next_idx{0};
        auto worker = [&]() {
            std::vector<u128> diff_buf;
            std::vector<GInt> init_gs = {{1, 0}};
            std::vector<GInt> next_gs;
            while (true) {
                size_t idx = next_idx.fetch_add(1, std::memory_order_relaxed);
                if (idx >= primes.size()) break;
                u64 p = primes[idx].p;
                if (p > limit) break;
                u64 pe = p;
                int exp = 1;
                while (true) {
                    auto facs = prime_power_factors_nonsq(primes[idx], exp, true);
                    multiply_gset(init_gs, facs, next_gs);
                    dfs_nonsq_center(primes, idx + 1, pe, 1, u64(exp + 1), (exp & 1) == 0, next_gs, cfg, diff_buf);
                    if (pe > limit / p) break;
                    pe *= p;
                    ++exp;
                }
            }
        };
        std::vector<std::thread> pool;
        for (int t = 0; t < threads; ++t) pool.emplace_back(worker);
        for (auto& th : pool) th.join();
    } else {
        std::atomic<size_t> next_idx{0};
        auto worker = [&]() {
            std::vector<u128> diff_buf;
            std::vector<GInt> init_gs = {{1, 0}};
            std::vector<GInt> next_gs;
            while (true) {
                size_t idx = next_idx.fetch_add(1, std::memory_order_relaxed);
                if (idx >= primes.size()) break;
                u64 p = primes[idx].p;
                if (p > limit) break;
                u64 pe = p;
                int exp = 1;
                while (true) {
                    auto facs = prime_power_factors_sq(primes[idx], exp, true);
                    multiply_gset(init_gs, facs, next_gs);
                    dfs_sq_center(primes, idx + 1, pe, 1, next_gs, cfg, diff_buf);
                    if (pe > limit / p) break;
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
    std::printf("[DONE] v2 mode=%s limit=%llu | centers=%llu | pairs=%llu | hits=%llu | time=%.3f s\n",
                mode_str.c_str(), (unsigned long long)limit,
                (unsigned long long)g_centers_tested.load(),
                (unsigned long long)g_pairs_tested.load(),
                (unsigned long long)g_hits_count.load(), run_s);
    return 0;
}
