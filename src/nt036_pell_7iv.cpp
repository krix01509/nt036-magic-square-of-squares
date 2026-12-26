// High-Performance Z[sqrt(2)] Pell Hunter for 7.IV (Bremner's 7-square family, Boyer's Enigma #1)
// AND hidden 8-square / 9-square magic squares with small edge entry h <= H_max and HUGE center e!
//
// Exact algebraic reduction of 7.IV (verified symbolically & against Bremner 1999):
//   2*e^2 - b^2 = h^2   (Pell norm equation in Z[sqrt(2)], fundamental unit 3 + 2*sqrt(2))
//   2*a^2 - f^2 = h^2
//   c^2 = e^2 - a^2 + h^2
//   g^2 = e^2 + a^2 - h^2
//
// Every primitive 7.IV (and every primitive 9-square / 8-square with 7.IV subpattern)
// has h odd with all prime factors p == +-1 (mod 8).
// Uses unsigned __int128 (zero overflow for e <= 10^18, E = e^2 <= 10^36!) and < 64 MB RAM!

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

static inline bool is_square_u128(u128 n) {
    if (!((QR64 >> (u64(n) & 63)) & 1ULL)) return false;
    u64 r63 = u64(n % 63);
    if (!((QR63 >> r63) & 1ULL)) return false;
    u64 r65 = u64(n % 65);
    if (r65 < 64 && !((QR65_LO >> r65) & 1ULL)) return false;
    u64 r = isqrt_u128(n);
    return u128(r) * u128(r) == n;
}

// Find (u, v) with u^2 - 2*v^2 = +p for prime p == +-1 (mod 8)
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
    i64 u, v; // u^2 - 2*v^2 = +p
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
    i128 y, x; // represents y + x*sqrt(2), norm y^2 - 2*x^2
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
    // pi = u + v*sqrt(2), N(pi) = +p; compute pi^j for j = 0..2*exp
    int E2 = 2 * exp;
    std::vector<Z2> pw(E2 + 1);
    pw[0] = {1, 0};
    Z2 pi = {pr.u, pr.v};
    for (int j = 1; j <= E2; ++j) pw[j] = z2_mul(pw[j - 1], pi);

    std::vector<i128> pp(exp + 1, 1);
    for (int j = 1; j <= exp; ++j) pp[j] = pp[j - 1] * pr.p;

    // k = 0..2*exp: pi^(2*exp-k) * pibar^k = p^min(k, 2*exp-k) * (pi or pibar)^|2*exp - 2*k|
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

struct SolPair {
    u64 x, y; // 2*x^2 - y^2 = h^2
    bool operator<(const SolPair& o) const { return (x != o.x) ? (x < o.x) : (y < o.y); }
    bool operator==(const SolPair& o) const { return x == o.x && y == o.y; }
};

static void test_h(u64 h, const std::vector<Z2>& fund, int max_pell_k, u64 max_e_cap) {
    g_h_tested.fetch_add(1, std::memory_order_relaxed);
    std::vector<SolPair> sols;
    sols.reserve(fund.size() * 2 * (max_pell_k + 1));

    for (const auto& f : fund) {
        for (int sgn : {1, -1}) {
            i128 x = f.x;
            i128 y = sgn * f.y;
            for (int k = 0; k <= max_pell_k; ++k) {
                if (x > 0 && x <= i128(max_e_cap) && y != 0) {
                    u64 ay = u64(y < 0 ? -y : y);
                    sols.push_back({u64(x), ay});
                }
                i128 ny = 3 * y + 4 * x;
                i128 nx = 3 * x + 2 * y;
                y = ny;
                x = nx;
                if (x > i128(max_e_cap)) break;
            }
        }
    }
    std::sort(sols.begin(), sols.end());
    sols.erase(std::unique(sols.begin(), sols.end()), sols.end());

    const size_t n = sols.size();
    if (n < 2) return;
    const u128 h2 = u128(h) * u128(h);
    g_pairs_tested.fetch_add(n * (n - 1), std::memory_order_relaxed);

    // Precompute x^2 for each solution
    std::vector<u128> x2(n);
    for (size_t i = 0; i < n; ++i) x2[i] = u128(sols[i].x) * u128(sols[i].x);

    for (size_t i = 0; i < n; ++i) {
        u128 a2 = x2[i];
        // c^2 = e^2 - a^2 + h^2, g^2 = e^2 + a^2 - h^2
        // Need c^2 > 0 (e^2 + h^2 > a^2) and g^2 > 0 (e^2 + a^2 > h^2)
        // Notice: sols is sorted by x, so for j >= i we ALWAYS have e^2 >= a^2 => c^2 >= h^2 > 0!
        // For j < i, we need e^2 + h^2 > a^2!
        for (size_t j = 0; j < n; ++j) {
            if (i == j) continue;
            u128 e2 = x2[j];
            if (e2 + h2 <= a2) continue;
            if (e2 + a2 <= h2) continue;
            u128 c2 = e2 + h2 - a2;
            u128 g2 = e2 + a2 - h2;
            if (!((QR64 >> (u64(c2) & 63)) & 1ULL)) continue;
            if (!((QR64 >> (u64(g2) & 63)) & 1ULL)) continue;
            if (!is_square_u128(c2)) continue;
            if (!is_square_u128(g2)) continue;

            // Found 7.IV+ candidate! Check positivity, distinctness, primitivity, and exact square count!
            i128 x_val = i128(e2) - i128(a2);
            i128 y_val = i128(c2) - i128(e2);
            u128 ax = u128(x_val < 0 ? -x_val : x_val);
            u128 ay = u128(y_val < 0 ? -y_val : y_val);
            if (ax == 0 || ay == 0 || ax == ay || ax + ay >= e2) continue;
            if (gcd_u128(e2, gcd_u128(ax, ay)) != 1) continue;

            // Count all squares among the 9 cells!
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
                std::printf("[HIT 7IV %d/9] h=%llu e=%llu E=%s x=%s y=%s\n",
                            sq, (unsigned long long)h, (unsigned long long)sols[j].x,
                            u128_to_str(e2).c_str(), u128_to_str(ax).c_str(), u128_to_str(ay).c_str());
                std::fflush(stdout);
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

int main(int argc, char** argv) {
    if (argc < 3) {
        std::fprintf(stderr, "Usage: %s <h_max> <max_pell_k> [threads=8] [max_e_cap=1000000000000000000]\n", argv[0]);
        return 1;
    }
    u64 h_max = std::strtoull(argv[1], nullptr, 10);
    int max_pell_k = std::atoi(argv[2]);
    int threads = (argc >= 4) ? std::atoi(argv[3]) : 8;
    u64 max_e_cap = (argc >= 5) ? std::strtoull(argv[4], nullptr, 10) : 1000000000000000000ULL; // 10^18

    auto t0 = std::chrono::steady_clock::now();
    auto primes = sieve_primes_pm1_mod8(h_max);
    auto t1 = std::chrono::steady_clock::now();
    std::printf("[INIT] Pell 7.IV Hunter h_max=%llu max_pell_k=%d max_e_cap=%llu primes_pm1_mod8=%zu threads=%d (sieve %.1f ms)\n",
                (unsigned long long)h_max, max_pell_k, (unsigned long long)max_e_cap,
                primes.size(), threads, std::chrono::duration<double, std::milli>(t1 - t0).count());
    std::fflush(stdout);

    // Parallelize across top-level prime index!
    std::atomic<size_t> next_idx{0};
    auto worker = [&]() {
        std::vector<Z2> init_fund = {{1, 1}}; // 1 + sqrt(2), norm -1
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
    std::printf("[DONE] Pell 7.IV Hunter h_max=%llu k<=%d | h_tested=%llu | pairs=%llu | hits=%llu | time=%.3f s\n",
                (unsigned long long)h_max, max_pell_k,
                (unsigned long long)g_h_tested.load(),
                (unsigned long long)g_pairs_tested.load(),
                (unsigned long long)g_hits.load(),
                std::chrono::duration<double>(t2 - t1).count());
    return 0;
}
