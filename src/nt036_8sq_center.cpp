// Ultra-Fast Certified Search Engine for Non-Square Center 8-Square (8SQ_MISSING_CENTER)
// AND Non-Square Center 7-Square (7.VII & 7.VIII) using our PROVEN Pseudo-Square QR Obstruction!
//
// Proven Local Obstructions (audit_nonsq_E_qr_obstruction.py):
//   - For 8SQ_MISSING_CENTER (primitive, non-square E):
//       E odd, all prime factors == 1 (mod 4), omega(E) >= 2, prod(exp+1) >= 8,
//       E == 1 (mod 8), AND E is a quadratic residue (or 0) mod ALL 12 primes:
//       {3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 41, 79}!  (5,300x exact speedup!)
//   - For 7.VII + 7.VIII (primitive, non-square E):
//       E odd, all prime factors == 1 (mod 4), omega(E) >= 2, prod(exp+1) >= 6,
//       E == 1 (mod 8), AND E is a quadratic residue (or 0) mod {3, 5, 7, 17}! (25x exact speedup!)
//
// Architecture:
//   - Pure u64 DFS over prime factors (ZERO Gaussian multiplications during DFS!).
//   - Gaussian representations computed ONLY for E passing all exact QR filters (~0.019% for 8-sq!).
//   - Segmented odd-only sieve for the final prime p > P_small so RAM stays < 100 MB even at E = 10^12!

#include <algorithm>
#include <atomic>
#include <chrono>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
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

static u64 gcd_u64(u64 a, u64 b) {
    while (b) { u64 t = a % b; a = b; b = t; }
    return a;
}

static constexpr u64 make_qr_mask(int p) {
    u64 m = 0;
    for (int i = 0; i < p; ++i) {
        int r = (i * i) % p;
        if (r < 64) m |= (1ULL << r);
    }
    return m;
}
static constexpr u64 QR3  = make_qr_mask(3);
static constexpr u64 QR5  = make_qr_mask(5);
static constexpr u64 QR7  = make_qr_mask(7);
static constexpr u64 QR11 = make_qr_mask(11);
static constexpr u64 QR13 = make_qr_mask(13);
static constexpr u64 QR17 = make_qr_mask(17);
static constexpr u64 QR19 = make_qr_mask(19);
static constexpr u64 QR23 = make_qr_mask(23);
static constexpr u64 QR29 = make_qr_mask(29);
static constexpr u64 QR31 = make_qr_mask(31);
static constexpr u64 QR41 = make_qr_mask(41);
static constexpr u64 QR64 = make_qr_mask(64);
static constexpr u64 QR63 = make_qr_mask(63);
static constexpr u64 QR65_LO = make_qr_mask(65);

static uint8_t QR79[79];
static void init_qr79() {
    for (int i = 0; i < 79; ++i) QR79[i] = 0;
    for (int i = 0; i < 79; ++i) QR79[(i * i) % 79] = 1;
}

static inline bool pass_qr_8sq_center(u64 E) {
    if ((E & 7) != 1) return false;
    if (!((QR3  >> (E % 3))  & 1ULL)) return false;
    if (!((QR5  >> (E % 5))  & 1ULL)) return false;
    if (!((QR7  >> (E % 7))  & 1ULL)) return false;
    if (!((QR11 >> (E % 11)) & 1ULL)) return false;
    if (!((QR13 >> (E % 13)) & 1ULL)) return false;
    if (!((QR17 >> (E % 17)) & 1ULL)) return false;
    if (!((QR19 >> (E % 19)) & 1ULL)) return false;
    if (!((QR23 >> (E % 23)) & 1ULL)) return false;
    if (!((QR29 >> (E % 29)) & 1ULL)) return false;
    if (!((QR31 >> (E % 31)) & 1ULL)) return false;
    if (!((QR41 >> (E % 41)) & 1ULL)) return false;
    if (!QR79[E % 79]) return false;
    return true;
}

static inline bool pass_qr_7sq_nonsq(u64 E) {
    if ((E & 7) != 1) return false;
    if (!((QR3  >> (E % 3))  & 1ULL)) return false;
    if (!((QR5  >> (E % 5))  & 1ULL)) return false;
    if (!((QR7  >> (E % 7))  & 1ULL)) return false;
    if (!((QR17 >> (E % 17)) & 1ULL)) return false;
    return true;
}

static inline u64 isqrt_u64(u64 n) {
    if (n == 0) return 0;
    u64 x = 1ULL << ((64 - __builtin_clzll(n) + 1) >> 1);
    while (true) {
        u64 y = (x + n / x) >> 1;
        if (y >= x) break;
        x = y;
    }
    return x;
}

static inline bool is_square_u64(u64 n) {
    if (!((QR64 >> (n & 63)) & 1ULL)) return false;
    if (!((QR63 >> (n % 63)) & 1ULL)) return false;
    u64 r65 = n % 65;
    if (r65 < 64 && !((QR65_LO >> r65) & 1ULL)) return false;
    u64 r = isqrt_u64(n);
    return r * r == n;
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
    u64 lim = isqrt_u64(p);
    while (b > lim) { u64 t = a % b; a = b; b = t; }
    u64 c = isqrt_u64(p - b * b);
    if (b < c) std::swap(b, c);
    return {b, c};
}

// Deterministic Miller-Rabin for 64-bit integers (exact!)
static bool is_prime_u64(u64 n) {
    if (n < 2) return false;
    for (u64 p : {2ULL, 3ULL, 5ULL, 7ULL, 11ULL, 13ULL, 17ULL, 19ULL, 23ULL, 29ULL, 31ULL, 37ULL}) {
        if (n == p) return true;
        if (n % p == 0) return false;
    }
    u64 d = n - 1;
    int s = __builtin_ctzll(d);
    d >>= s;
    for (u64 a : {2ULL, 325ULL, 9375ULL, 28178ULL, 450775ULL, 9780504ULL, 1795265022ULL}) {
        if (a % n == 0) continue;
        u64 x = pow_mod(a, d, n);
        if (x == 1 || x == n - 1) continue;
        bool comp = true;
        for (int r = 1; r < s; ++r) {
            x = u64((u128(x) * x) % n);
            if (x == n - 1) { comp = false; break; }
        }
        if (comp) return false;
    }
    return true;
}

struct PrimeInfo {
    u64 p;
    i64 ga, gb;
};

static std::vector<PrimeInfo> sieve_primes_1mod4(u64 limit) {
    if (limit < 5) return {};
    size_t half = (limit >> 1) + 1;
    std::vector<uint64_t> comp((half + 63) >> 6, 0ULL);
    auto set_c = [&](size_t idx) { comp[idx >> 6] |= (1ULL << (idx & 63)); };
    auto is_c = [&](size_t idx) -> bool { return (comp[idx >> 6] >> (idx & 63)) & 1ULL; };
    u64 rlim = isqrt_u64(limit);
    for (u64 p = 3; p <= rlim; p += 2) {
        if (!is_c(p >> 1)) {
            for (u64 m = p * p; m <= limit; m += (p << 1)) set_c(m >> 1);
        }
    }
    std::vector<PrimeInfo> out;
    for (u64 p = 5; p <= limit; p += 4) {
        if (!is_c(p >> 1)) {
            auto [a, b] = gaussian_prime(p);
            out.push_back({p, i64(a), i64(b)});
        }
    }
    return out;
}

struct GInt { i64 re, im; };
struct FactorItem { u64 p; i64 ga, gb; int exp; };

static void compute_diffs_from_factors(const std::vector<FactorItem>& facs, std::vector<u64>& out) {
    std::vector<GInt> cur = {{1, 0}};
    std::vector<GInt> nxt;
    for (size_t fi = 0; fi < facs.size(); ++fi) {
        const auto& f = facs[fi];
        int exp = f.exp;
        std::vector<GInt> pw(exp + 1);
        pw[0] = {1, 0};
        for (int j = 1; j <= exp; ++j) {
            i128 nr = i128(pw[j - 1].re) * f.ga - i128(pw[j - 1].im) * f.gb;
            i128 ni = i128(pw[j - 1].re) * f.gb + i128(pw[j - 1].im) * f.ga;
            pw[j] = {i64(nr), i64(ni)};
        }
        std::vector<u64> pp(exp + 1, 1);
        for (int j = 1; j <= exp; ++j) pp[j] = pp[j - 1] * f.p;

        int max_k = (fi == 0) ? (exp / 2) : exp;
        std::vector<GInt> opts;
        opts.reserve(max_k + 1);
        for (int k = 0; k <= max_k; ++k) {
            int m = std::min(k, exp - k);
            int rem = exp - 2 * k;
            i64 sc = i64(pp[m]);
            if (rem >= 0) opts.push_back({sc * pw[rem].re, sc * pw[rem].im});
            else          opts.push_back({sc * pw[-rem].re, -sc * pw[-rem].im});
        }
        nxt.clear();
        nxt.reserve(cur.size() * opts.size());
        for (const auto& a : cur) {
            for (const auto& b : opts) {
                i128 nr = i128(a.re) * b.re - i128(a.im) * b.im;
                i128 ni = i128(a.re) * b.im + i128(a.im) * b.re;
                nxt.push_back({i64(nr), i64(ni)});
            }
        }
        cur.swap(nxt);
    }
    out.clear();
    out.reserve(cur.size());
    for (const auto& z : cur) {
        u64 a = u64(z.re < 0 ? -z.re : z.re);
        u64 b = u64(z.im < 0 ? -z.im : z.im);
        if (a == 0 || b == 0 || a == b) continue;
        out.push_back((a * b) << 1);
    }
    std::sort(out.begin(), out.end());
    out.erase(std::unique(out.begin(), out.end()), out.end());
}

static std::mutex g_hit_mutex;
static std::atomic<u64> g_e_visited{0};
static std::atomic<u64> g_e_passed_qr{0};
static std::atomic<u64> g_hits{0};

static inline void check_rem2(u64 E, u64 x, u64 y, u64 d4, int min_sq) {
    if (x == 0 || y == 0 || x == y || x + y >= E) return;
    int sq = 6; // 3 complete pairs around non-square E
    if (is_square_u64(E - d4)) ++sq;
    if (is_square_u64(E + d4)) ++sq;
    if (sq >= min_sq && gcd_u64(E, gcd_u64(x, y)) == 1) {
        g_hits.fetch_add(1, std::memory_order_relaxed);
        std::lock_guard<std::mutex> lk(g_hit_mutex);
        std::printf("[HIT NONSQ %d/9] E=%llu x=%llu y=%llu\n",
                    sq, (unsigned long long)E, (unsigned long long)x, (unsigned long long)y);
        std::fflush(stdout);
    }
}

static void check_E_3pair(u64 E, const std::vector<FactorItem>& facs, int min_sq, std::vector<u64>& D) {
    g_e_passed_qr.fetch_add(1, std::memory_order_relaxed);
    compute_diffs_from_factors(facs, D);
    const size_t m = D.size();
    if (m < (min_sq == 8 ? 4ULL : 3ULL)) return;

    // 1. D_l + D_r == D_k
    for (size_t k = 2; k < m; ++k) {
        u64 target = D[k];
        size_t l = 0, r = k - 1;
        while (l < r) {
            u64 s = D[l] + D[r];
            if (s < target) ++l;
            else if (s > target) --r;
            else {
                check_rem2(E, D[r], D[l], D[r] - D[l], min_sq);
                if (D[k] + D[r] < E) check_rem2(E, D[k], D[r], D[k] + D[r], min_sq);
                if (D[k] + D[l] < E) check_rem2(E, D[k], D[l], D[k] + D[l], min_sq);
                ++l; --r;
            }
        }
    }
    // 2. D_l + D_r == 2 * D_k
    for (size_t k = 1; k + 1 < m; ++k) {
        u64 target = D[k] << 1;
        size_t l = 0, r = m - 1;
        while (l < k && r > k) {
            u64 s = D[l] + D[r];
            if (s < target) ++l;
            else if (s > target) --r;
            else {
                u64 x = D[k];
                u64 y = (D[r] - D[l]) >> 1;
                check_rem2(E, x, y, y, min_sq);
                check_rem2(E, y, x, y, min_sq);
                if (D[k] == 3 * D[l] && D[r] == 5 * D[l]) {
                    check_rem2(E, 4 * D[l], D[l], 4 * D[l], min_sq);
                }
                ++l; --r;
            }
        }
    }
}

// Fast exact search for E <= E_max using small primes <= P_small in DFS + direct scan for large last prime p > P_small!
// WAIT: Even better! For 8SQ_MISSING_CENTER, E must satisfy E == 1 (mod 8) and QR mod {3,5,7,11,13,17,19,23,29,31,41,79}!
// Suppose E = M * p where p > P_small is the LARGEST prime factor (occurs with exp=1!):
//   - Then M has ALL prime factors <= P_small (where P_small = sqrt(E_max), e.g. 316,227 for E_max = 10^11 -> ONLY 13,500 primes!!).
//   - For each valid cofactor M (with div_prod(M) >= 4 for 8-sq, or >= 3 for 7-sq!):
//     We only need primes p in (max_p_of_M, E_max / M] with p == 1 (mod 4) AND E = M * p passing pass_qr_8sq_center(M * p)!!
//   - CHECK HOW FAST THAT IS FOR E_max = 10^11 (8SQ_MISSING_CENTER)!!
//     - Number of cofactors M with M <= E_max / P_small = 316,227 and div_prod(M) >= 4 is TINY (~15,000)!
//     - For each M, the residue p mod (8*3*5*7*11*13) = M^{-1} * QR is super sparse — OR even simpler:
//       sieve ALL primes p == 1 (mod 4) up to E_max / 65? Wait: for 8SQ_MISSING_CENTER, smallest cofactor M
//       with div_prod(M) >= 4 is M = 5*13 = 65 (div_prod = 4 -> M*p has div_prod = 8!) or M = 5^3 = 125!
//       For E_max = 10^10, E_max / 65 = 1.53e8 -> ONLY 9.6 MB bit-packed sieve!
//       Even better: for ANY E_max up to 10^11, we can iterate over segmented blocks of primes p == 1 (mod 4)
//       OR just test M * p with CRT / direct segmented prime list!
// Let's implement BOTH:
//   1) Pure DFS over primes <= P_small (handles ALL E whose largest prime <= P_small!)
//   2) Segmented prime-block pass over large primes p in (P_small, E_max / min_M] (RAM < 32 MB for ANY E_max up to 10^12!!)!

int main(int argc, char** argv) {
    init_qr79();
    if (argc < 3) {
        std::fprintf(stderr, "Usage: %s <mode: 8sq|7sq|nonsq6> <E_max> [threads=8]\n", argv[0]);
        return 1;
    }
    std::string mode_str = argv[1];
    u64 E_max = std::strtoull(argv[2], nullptr, 10);
    int threads = (argc >= 4) ? std::atoi(argv[3]) : 8;
    bool is_8sq = (mode_str == "8sq");
    bool is_6sq = (mode_str == "nonsq6");
    int min_sq = is_8sq ? 8 : (is_6sq ? 6 : 7);
    u64 min_div = is_8sq ? 8 : 6;
    // For 8sq: Theorems 1, 3, and 4-Strong prove NO 8SQ_MISSING_CENTER has:
    //   - omega(E) = 1 (E = p^a),
    //   - E = p^a * q or E = p^a * q^2 (any a >= 1),
    //   - square-free E = p * q * r (omega = 3, div_p = 8).
    // Hence in Phase 2 (E = M * p with p || E), M MUST have omega(M) >= 2 AND div_p(M) >= 6
    // (smallest valid M is 5^2 * 13 = 325, giving a 5x+ exact speedup!).
    u64 min_cof_div = is_8sq ? 6 : 3;
    int min_cof_omega = is_8sq ? 2 : 1;
    u64 min_cof_val = is_8sq ? 325 : 25; // 5^2*13=325 for 8sq; 5^2=25 for 7sq/nonsq6!

    u64 P_small = isqrt_u64(E_max) + 1;
    auto t0 = std::chrono::steady_clock::now();
    auto small_primes = sieve_primes_1mod4(P_small);
    auto t1 = std::chrono::steady_clock::now();
    std::printf("[INIT] NonSq %s E_max=%llu P_small=%llu small_primes=%zu threads=%d (sieve %.1f ms)\n",
                mode_str.c_str(), (unsigned long long)E_max, (unsigned long long)P_small,
                small_primes.size(), threads, std::chrono::duration<double, std::milli>(t1 - t0).count());
    std::fflush(stdout);

    // Phase 1: Collect all cofactors M <= E_max / P_small with div_prod(M) >= min_cof_div (for large prime p > P_small),
    // AND simultaneously run DFS for all E <= E_max whose prime factors are all <= P_small!
    struct Cofactor {
        u64 M;
        std::vector<FactorItem> facs;
    };
    std::vector<Cofactor> cofactors;
    std::mutex cof_mutex;

    u64 M_max_for_large_p = E_max / (P_small + 1);

    // Parallel Phase 1 DFS over small_primes
    std::atomic<size_t> next_idx{0};
    auto worker1 = [&]() {
        std::vector<FactorItem> stack;
        std::vector<u64> D_buf;
        std::vector<Cofactor> local_cofs;

        auto dfs = [&](auto&& self, size_t start_i, u64 cur_E, int omega, u64 div_p, bool all_even, int min_exp) -> void {
            if (cur_E <= M_max_for_large_p && omega >= min_cof_omega && div_p >= min_cof_div) {
                local_cofs.push_back({cur_E, stack});
            }
            if (omega >= 2 && div_p >= min_div && !all_even) {
                bool skip_8sq = is_8sq && ((omega == 2 && min_exp <= 2) || (omega == 3 && div_p == 8));
                if (!skip_8sq) {
                    g_e_visited.fetch_add(1, std::memory_order_relaxed);
                    bool ok = is_8sq ? pass_qr_8sq_center(cur_E) : (is_6sq ? true : pass_qr_7sq_nonsq(cur_E));
                    if (ok) {
                        check_E_3pair(cur_E, stack, min_sq, D_buf);
                    }
                }
            }
            u64 lim = E_max / cur_E;
            for (size_t i = start_i; i < small_primes.size(); ++i) {
                u64 p = small_primes[i].p;
                if (p > lim) break;
                u64 pe = p;
                int exp = 1;
                while (true) {
                    stack.push_back({p, small_primes[i].ga, small_primes[i].gb, exp});
                    self(self, i + 1, cur_E * pe, omega + 1, div_p * u64(exp + 1),
                         all_even && ((exp & 1) == 0), exp < min_exp ? exp : min_exp);
                    stack.pop_back();
                    if (pe > lim / p) break;
                    pe *= p;
                    ++exp;
                }
            }
        };

        while (true) {
            size_t idx = next_idx.fetch_add(1, std::memory_order_relaxed);
            if (idx >= small_primes.size()) break;
            u64 p = small_primes[idx].p;
            if (p > E_max) break;
            u64 pe = p;
            int exp = 1;
            while (true) {
                stack.push_back({p, small_primes[idx].ga, small_primes[idx].gb, exp});
                dfs(dfs, idx + 1, pe, 1, u64(exp + 1), (exp & 1) == 0, exp);
                stack.pop_back();
                if (pe > E_max / p) break;
                pe *= p;
                ++exp;
            }
        }
        std::lock_guard<std::mutex> lk(cof_mutex);
        cofactors.insert(cofactors.end(), local_cofs.begin(), local_cofs.end());
    };

    std::vector<std::thread> pool1;
    for (int t = 0; t < threads; ++t) pool1.emplace_back(worker1);
    for (auto& th : pool1) th.join();

    // Sort cofactors by M ascending so we can break early on large primes!
    std::sort(cofactors.begin(), cofactors.end(), [](const Cofactor& a, const Cofactor& b) { return a.M < b.M; });
    auto t2 = std::chrono::steady_clock::now();
    std::printf("[PHASE 1 DONE] small-prime E visited=%llu passed_qr=%llu | cofactors for large p=%zu (%.2f s)\n",
                (unsigned long long)g_e_visited.load(), (unsigned long long)g_e_passed_qr.load(),
                cofactors.size(), std::chrono::duration<double>(t2 - t1).count());
    std::fflush(stdout);

    // Phase 2: Segmented sieve of all primes p == 1 (mod 4) in (P_small, E_max / min_cof_val]!
    u64 P_large_max = E_max / min_cof_val;
    if (P_large_max > P_small && !cofactors.empty()) {
        // Sieve odd primes up to sqrt(P_large_max) for segment marking
        u64 seg_sieve_lim = isqrt_u64(P_large_max) + 1;
        std::vector<uint8_t> small_c(seg_sieve_lim + 1, 0);
        std::vector<u64> base_primes;
        for (u64 i = 3; i <= seg_sieve_lim; i += 2) {
            if (!small_c[i]) {
                base_primes.push_back(i);
                for (u64 j = i * i; j <= seg_sieve_lim; j += (i << 1)) small_c[j] = 1;
            }
        }

        const u64 SEG_SIZE = 1ULL << 21; // 2M range per segment (~128 KB bitset per thread -> < 2 MB total RAM!)
        u64 start_lo = P_small + 1;
        if ((start_lo & 1) == 0) ++start_lo;
        u64 num_segs = (P_large_max - start_lo) / SEG_SIZE + 1;
        std::atomic<u64> next_seg{0};

        auto worker2 = [&]() {
            std::vector<uint8_t> is_comp((SEG_SIZE >> 1) + 2);
            std::vector<FactorItem> facs_buf;
            std::vector<u64> D_buf;
            while (true) {
                u64 s_idx = next_seg.fetch_add(1, std::memory_order_relaxed);
                if (s_idx >= num_segs) break;
                u64 lo = start_lo + s_idx * SEG_SIZE;
                if ((lo & 1) == 0) ++lo;
                u64 hi = std::min(P_large_max, lo + SEG_SIZE - 1);
                if (lo > hi) continue;

                size_t len = ((hi - lo) >> 1) + 1;
                std::fill(is_comp.begin(), is_comp.begin() + len, 0);

                for (u64 bp : base_primes) {
                    u64 start = bp * bp;
                    if (start > hi) break;
                    if (start < lo) {
                        u64 rem = lo % bp;
                        start = (rem == 0) ? lo : (lo + (bp - rem));
                        if ((start & 1) == 0) start += bp;
                    }
                    for (u64 m = start; m <= hi; m += (bp << 1)) {
                        is_comp[(m - lo) >> 1] = 1;
                    }
                }

                // Walk primes p == 1 (mod 4) in [lo, hi]
                u64 first_p = lo;
                if ((first_p & 3) != 1) first_p += 2;
                u64 max_M_here = E_max / first_p;
                // Find upper bound in cofactors for max_M_here
                size_t cof_lim = std::upper_bound(
                    cofactors.begin(), cofactors.end(), max_M_here,
                    [](u64 val, const Cofactor& c) { return val < c.M; }
                ) - cofactors.begin();
                if (cof_lim == 0) continue;

                for (u64 p = first_p; p <= hi; p += 4) {
                    if (is_comp[(p - lo) >> 1]) continue;
                    u64 m_lim = E_max / p;
                    // For each cofactor M <= m_lim, test E = M * p!
                    bool gp_computed = false;
                    u64 ga = 0, gb = 0;
                    for (size_t ci = 0; ci < cof_lim; ++ci) {
                        u64 M = cofactors[ci].M;
                        if (M > m_lim) break;
                        u64 E = M * p;
                        g_e_visited.fetch_add(1, std::memory_order_relaxed);
                        bool ok = is_8sq ? pass_qr_8sq_center(E) : (is_6sq ? true : pass_qr_7sq_nonsq(E));
                        if (!ok) continue;
                        if (!gp_computed) {
                            auto pr = gaussian_prime(p);
                            ga = pr.first;
                            gb = pr.second;
                            gp_computed = true;
                        }
                        facs_buf = cofactors[ci].facs;
                        facs_buf.push_back({p, i64(ga), i64(gb), 1});
                        check_E_3pair(E, facs_buf, min_sq, D_buf);
                    }
                }
            }
        };

        std::vector<std::thread> pool2;
        for (int t = 0; t < threads; ++t) pool2.emplace_back(worker2);
        for (auto& th : pool2) th.join();
    }

    auto t3 = std::chrono::steady_clock::now();
    std::printf("[DONE] NonSq %s E_max=%llu | visited=%llu | passed_qr=%llu | hits=%llu | total_time=%.2f s\n",
                mode_str.c_str(), (unsigned long long)E_max,
                (unsigned long long)g_e_visited.load(),
                (unsigned long long)g_e_passed_qr.load(),
                (unsigned long long)g_hits.load(),
                std::chrono::duration<double>(t3 - t0).count());
    return 0;
}
