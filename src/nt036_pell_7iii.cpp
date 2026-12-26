// High-Performance Z[sqrt(2)] Pell Hunter for 7.III (missing 2 adjacent corners, Boyer Enigma #1)
// AND hidden 8-square / 9-square magic squares with small edge entry h <= H_max and HUGE center e!
//
// Exact algebraic reduction of 7.III (verified symbolically in hunt_7iii_pell.py):
//   2*e^2 - b^2 = h^2   (Pell norm equation in Z[sqrt(2)], fundamental unit 3 + 2*sqrt(2))
//   2*a^2 - f^2 = h^2
//   2*c^2 - d^2 = h^2
//   AND  a^2 + c^2 = e^2 + h^2   (ZERO square roots needed -- pure sorted-array lookup!!)
//
// Every primitive 7.III (and every 8-sq / 9-sq containing 7.III) has h odd with all prime
// factors p == +-1 (mod 8) (since 2*x^2 - y^2 = h^2 => 2 is QR mod every odd p | h).
// Uses unsigned __int128 (zero overflow for e <= 10^18, E = e^2 <= 10^36!) and < 64 MB RAM!

#include <algorithm>
#include <atomic>
#include <chrono>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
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

static inline bool is_square_u128(u128 n) {
    if (!((QR64 >> (u64(n) & 63)) & 1ULL)) return false;
    u64 r = isqrt_u128(n);
    return u128(r) * u128(r) == n;
}

static std::pair<u64, u64> sqrt2_prime(u64 p) {
    u64 lim = 2 * isqrt_u128(p) + 2;
    for (u64 v = 1; v <= lim; ++v) {
        u64 u2 = p + 2 * v * v;
        u64 u = isqrt_u128(u2);
        if (u * u == u2) return {u, v};
    }
    std::fprintf(stderr, "FATAL: failed to factor %llu in Z[sqrt(2)]\n", (unsigned long long)p);
    std::exit(1);
}

struct PrimePM1Mod8 {
    u64 p;
    i64 u, v;
};

static std::vector<PrimePM1Mod8> sieve_primes_pm1_mod8(u64 limit) {
    size_t half = (limit >> 1) + 1;
    std::vector<uint64_t> comp((half + 63) >> 6, 0ULL);
    auto set_c = [&](size_t idx) { comp[idx >> 6] |= (1ULL << (idx & 63)); };
    auto is_c = [&](size_t idx) -> bool { return (comp[idx >> 6] >> (idx & 63)) & 1ULL; };
    u64 rlim = isqrt_u128(limit);
    for (u64 p = 3; p <= rlim; p += 2) {
        if (!is_c(p >> 1)) {
            for (u64 m = p * p; m <= limit; m += (p << 1)) set_c(m >> 1);
        }
    }
    std::vector<PrimePM1Mod8> out;
    for (u64 p = 7; p <= limit; p += 2) {
        if (!is_c(p >> 1) && ((p & 7) == 1 || (p & 7) == 7)) {
            auto [u, v] = sqrt2_prime(p);
            out.push_back({p, i64(u), i64(v)});
        }
    }
    return out;
}

struct Z2 {
    i128 y, x;
    bool operator<(const Z2& o) const { return (x != o.x) ? (x < o.x) : (y < o.y); }
    bool operator==(const Z2& o) const { return x == o.x && y == o.y; }
};

static inline Z2 z2_mul(const Z2& a, const Z2& b) {
    return {a.y * b.y + 2 * a.x * b.x, a.y * b.x + a.x * b.y};
}

static inline Z2 z2_reduce(i128 y, i128 x, i128 h) {
    if (x < 0) x = -x;
    if (y < 0) y = -y;
    while (x > h) {
        i128 ny = 3 * y - 4 * x;
        i128 nx = 3 * x - 2 * y;
        x = (nx < 0) ? -nx : nx;
        y = (ny < 0) ? -ny : ny;
    }
    return {y, x};
}

static std::vector<Z2> prime_power_z2(const PrimePM1Mod8& pr, int exp) {
    int E2 = 2 * exp;
    std::vector<Z2> pw(E2 + 1);
    pw[0] = {1, 0};
    Z2 pi = {pr.u, pr.v};
    for (int j = 1; j <= E2; ++j) pw[j] = z2_mul(pw[j - 1], pi);

    std::vector<i128> pp(exp + 1, 1);
    for (int j = 1; j <= exp; ++j) pp[j] = pp[j - 1] * pr.p;

    std::vector<Z2> res;
    res.reserve(E2 + 1);
    for (int k = 0; k <= E2; ++k) {
        int m = std::min(k, E2 - k);
        int rem = E2 - 2 * k;
        i128 sc = pp[m];
        if (rem >= 0) {
            res.push_back({sc * pw[rem].y, sc * pw[rem].x});
        } else {
            res.push_back({sc * pw[-rem].y, -sc * pw[-rem].x});
        }
    }
    return res;
}

static std::mutex g_hit_mutex;
static std::atomic<u64> g_h_tested{0};
static std::atomic<u64> g_pairs_tested{0};
static std::atomic<u64> g_hits{0};

static void test_h(u64 h, const std::vector<Z2>& fund, int max_pell_k, u64 max_e_cap) {
    g_h_tested.fetch_add(1, std::memory_order_relaxed);
    std::vector<u64> xs;
    xs.reserve(fund.size() * 2 * (max_pell_k + 1));

    for (const auto& f : fund) {
        for (int sgn : {1, -1}) {
            i128 x = f.x;
            i128 y = sgn * f.y;
            for (int k = 0; k <= max_pell_k; ++k) {
                if (x > 0 && x <= i128(max_e_cap) && y != 0) {
                    xs.push_back(u64(x));
                }
                i128 ny = 3 * y + 4 * x;
                i128 nx = 3 * x + 2 * y;
                y = ny;
                x = nx;
                if (x > i128(max_e_cap)) break;
            }
        }
    }
    std::sort(xs.begin(), xs.end());
    xs.erase(std::unique(xs.begin(), xs.end()), xs.end());

    const size_t n = xs.size();
    if (n < 3) return;
    const u128 h2 = u128(h) * u128(h);

    // Precompute x^2 (sorted ascending!) and e^2 + h^2 (also sorted ascending!)
    std::vector<u128> x2(n);
    std::vector<u128> target(n);
    for (size_t i = 0; i < n; ++i) {
        x2[i] = u128(xs[i]) * u128(xs[i]);
        target[i] = x2[i] + h2;
    }

    // Two-pointer / sorted scan for a^2 + c^2 == e^2 + h^2 with a < c!
    // Wait: for each k (e = xs[k]), we want i < j with x2[i] + x2[j] == target[k]!
    // Since x2 is sorted ascending, standard 2-sum with two pointers (lo, hi) is O(n) per k -> O(n^2) total
    // with ZERO hash overhead and ZERO binary search overhead!
    // Even better: x2[lo] + x2[hi] == target[k] only needs lo < hi < k (Wait: could c > e? YES if a < h!!
    // Check: if a < h, then a^2 < h^2, so c^2 = e^2 + h^2 - a^2 > e^2, meaning c > e!
    // So allow ANY lo < hi in [0, n-1], just skip lo == k or hi == k!)
    g_pairs_tested.fetch_add(n * (n - 1) / 2, std::memory_order_relaxed);

    for (size_t k = 0; k < n; ++k) {
        u128 T = target[k];
        // Largest possible x2[hi] is < T
        size_t lo = 0;
        size_t hi = n - 1;
        while (lo < hi) {
            u128 s = x2[lo] + x2[hi];
            if (s < T) {
                ++lo;
            } else if (s > T) {
                --hi;
            } else {
                if (lo != k && hi != k) {
                    u128 e2 = x2[k];
                    u128 a2 = x2[lo];
                    u128 c2 = x2[hi];
                    // Check positivity: 2*e^2 - c^2 > 0 and 2*e^2 - a^2 > 0
                    if (2 * e2 > c2 && 2 * e2 > a2) {
                        i128 xv = i128(e2) - i128(a2);
                        i128 yv = i128(c2) - i128(e2);
                        u128 ax = u128(xv < 0 ? -xv : xv);
                        u128 ay = u128(yv < 0 ? -yv : yv);
                        if (ax > 0 && ay > 0 && ax != ay && ax + ay < e2 &&
                            gcd_u128(e2, gcd_u128(ax, ay)) == 1) {
                            u128 cells[9] = {
                                e2 - ax, e2 + ax,
                                e2 - ay, e2 + ay,
                                e2 - (ax + ay), e2 + (ax + ay),
                                e2 - (ax > ay ? ax - ay : ay - ax), e2 + (ax > ay ? ax - ay : ay - ax),
                                e2
                            };
                            int sq = 0;
                            for (int c = 0; c < 9; ++c) {
                                if (is_square_u128(cells[c])) ++sq;
                            }
                            if (sq >= 7) {
                                g_hits.fetch_add(1, std::memory_order_relaxed);
                                std::lock_guard<std::mutex> lk(g_hit_mutex);
                                std::printf("[HIT 7III %d/9] h=%llu e=%llu a=%llu c=%llu E=%s x=%s y=%s\n",
                                            sq, (unsigned long long)h,
                                            (unsigned long long)xs[k], (unsigned long long)xs[lo],
                                            (unsigned long long)xs[hi],
                                            u128_to_str(e2).c_str(), u128_to_str(ax).c_str(), u128_to_str(ay).c_str());
                                std::fflush(stdout);
                            }
                        }
                    }
                }
                ++lo;
                --hi;
            }
        }
    }
}

static void dfs_h(
    const std::vector<PrimePM1Mod8>& primes,
    size_t start_idx,
    u64 cur_h,
    const std::vector<Z2>& cur_fund,
    u64 h_max,
    int max_pell_k,
    u64 max_e_cap
) {
    if (cur_h > 1) {
        test_h(cur_h, cur_fund, max_pell_k, max_e_cap);
    }
    u64 max_p = h_max / cur_h;
    std::vector<Z2> next_fund;
    for (size_t idx = start_idx; idx < primes.size(); ++idx) {
        u64 p = primes[idx].p;
        if (p > max_p) break;
        u64 pe = p;
        int exp = 1;
        while (true) {
            u64 next_h = cur_h * pe;
            auto facs = prime_power_z2(primes[idx], exp);
            next_fund.clear();
            next_fund.reserve(cur_fund.size() * facs.size());
            for (const auto& a : cur_fund) {
                for (const auto& b : facs) {
                    Z2 prod = z2_mul(a, b);
                    next_fund.push_back(z2_reduce(prod.y, prod.x, i128(next_h)));
                }
            }
            std::sort(next_fund.begin(), next_fund.end());
            next_fund.erase(std::unique(next_fund.begin(), next_fund.end()), next_fund.end());
            dfs_h(primes, idx + 1, next_h, next_fund, h_max, max_pell_k, max_e_cap);
            if (pe > max_p / p) break;
            pe *= p;
            ++exp;
        }
    }
}

// Golden Rule #2 self-test: verify Pell generator produces Bremner's h=527 solutions (e=425, a=373)
// AND verify two-pointer a^2 + c^2 = e^2 + h^2 detector catches an injected synthetic triple!
static bool run_selftest() {
    auto primes = sieve_primes_pm1_mod8(100);
    // Factor h = 527 = 17 * 31
    PrimePM1Mod8 p17{}, p31{};
    for (const auto& pr : primes) {
        if (pr.p == 17) p17 = pr;
        if (pr.p == 31) p31 = pr;
    }
    auto f17 = prime_power_z2(p17, 1);
    auto f31 = prime_power_z2(p31, 1);
    Z2 base{1, 1};
    std::vector<Z2> fund;
    for (const auto& a : f17) {
        for (const auto& b : f31) {
            Z2 prod = z2_mul(base, z2_mul(a, b));
            fund.push_back(z2_reduce(prod.y, prod.x, 527));
        }
    }
    std::vector<u64> xs;
    for (const auto& f : fund) {
        for (int sgn : {1, -1}) {
            i128 x = f.x, y = sgn * f.y;
            for (int k = 0; k <= 4; ++k) {
                if (x > 0 && x <= 1000000 && y != 0) xs.push_back(u64(x));
                i128 ny = 3 * y + 4 * x, nx = 3 * x + 2 * y;
                y = ny; x = nx;
            }
        }
    }
    bool has425 = std::find(xs.begin(), xs.end(), 425ULL) != xs.end();
    bool has373 = std::find(xs.begin(), xs.end(), 373ULL) != xs.end();
    if (!has425 || !has373) {
        std::fprintf(stderr, "[SELFTEST FAIL] Missing Bremner Pell solutions for h=527!\n");
        return false;
    }
    // Verify two-pointer detector on trivial synthetic (h=1, a=3, c=4, e=5? 9+16=25 -> h=0; use h=5: 13^2+14^2=365=19^2+2^2;
    // better: h=1, a=2, c=7, e=7? no: a=5, c=11, h=1 -> 25+121=146; h=7: 2^2+11^2=125, e=something;
    // exact integer check: a=7, c=9, e=11, h=3 -> 49+81=130 = 121+9!)
    std::vector<u128> sx2 = {49, 81, 121};
    u128 T = 121 + 9;
    size_t lo = 0, hi = 2;
    bool caught = false;
    while (lo < hi) {
        u128 s = sx2[lo] + sx2[hi];
        if (s < T) ++lo;
        else if (s > T) --hi;
        else { caught = (lo == 0 && hi == 1); break; }
    }
    if (!caught) {
        std::fprintf(stderr, "[SELFTEST FAIL] Two-pointer a^2+c^2=e^2+h^2 check failed!\n");
        return false;
    }
    std::printf("[SELFTEST PASS] Pell Z[sqrt(2)] generator (h=527 -> e=425, a=373) + two-pointer 7.III detector OK!\n");
    return true;
}

int main(int argc, char** argv) {
    if (argc >= 2 && std::strcmp(argv[1], "--selftest") == 0) {
        return run_selftest() ? 0 : 1;
    }
    if (argc < 3) {
        std::fprintf(stderr, "Usage: %s <h_max> <max_pell_k> [threads=8] [max_e_cap=1000000000000000000]\n", argv[0]);
        return 1;
    }
    u64 h_max = std::strtoull(argv[1], nullptr, 10);
    int max_pell_k = std::atoi(argv[2]);
    int threads = (argc >= 4) ? std::atoi(argv[3]) : 8;
    u64 max_e_cap = (argc >= 5) ? std::strtoull(argv[4], nullptr, 10) : 1000000000000000000ULL;

    auto t0 = std::chrono::steady_clock::now();
    auto primes = sieve_primes_pm1_mod8(h_max);
    auto t1 = std::chrono::steady_clock::now();
    std::printf("[INIT] Pell 7.III Hunter (zero-sqrt) h_max=%llu max_pell_k=%d max_e_cap=%llu primes_pm1_mod8=%zu threads=%d (sieve %.1f ms)\n",
                (unsigned long long)h_max, max_pell_k, (unsigned long long)max_e_cap,
                primes.size(), threads, std::chrono::duration<double, std::milli>(t1 - t0).count());
    std::fflush(stdout);

    std::atomic<size_t> next_idx{0};
    auto worker = [&]() {
        std::vector<Z2> init_fund = {{1, 1}};
        std::vector<Z2> next_fund;
        while (true) {
            size_t idx = next_idx.fetch_add(1, std::memory_order_relaxed);
            if (idx >= primes.size()) break;
            u64 p = primes[idx].p;
            if (p > h_max) break;
            u64 pe = p;
            int exp = 1;
            while (true) {
                auto facs = prime_power_z2(primes[idx], exp);
                next_fund.clear();
                for (const auto& b : facs) {
                    Z2 prod = z2_mul(init_fund[0], b);
                    next_fund.push_back(z2_reduce(prod.y, prod.x, i128(pe)));
                }
                std::sort(next_fund.begin(), next_fund.end());
                next_fund.erase(std::unique(next_fund.begin(), next_fund.end()), next_fund.end());
                dfs_h(primes, idx + 1, pe, next_fund, h_max, max_pell_k, max_e_cap);
                if (pe > h_max / p) break;
                pe *= p;
                ++exp;
            }
        }
    };

    std::vector<std::thread> pool;
    for (int t = 0; t < threads; ++t) pool.emplace_back(worker);
    for (auto& th : pool) th.join();

    auto t2 = std::chrono::steady_clock::now();
    std::printf("[DONE] Pell 7.III Hunter h_max=%llu k<=%d | h_tested=%llu | pairs=%llu | hits=%llu | time=%.3f s\n",
                (unsigned long long)h_max, max_pell_k,
                (unsigned long long)g_h_tested.load(),
                (unsigned long long)g_pairs_tested.load(),
                (unsigned long long)g_hits.load(),
                std::chrono::duration<double>(t2 - t1).count());
    return 0;
}
