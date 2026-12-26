// Rational (t, s)-Space High-Altitude Hunter for 7.IV (Boyer's Enigma #1), 8-Square & 9-Square!
//
// Parameterizes ALL rational 7.IV magic squares via TWO rational numbers t = p1/q1, s = p2/q2:
//   e/h = (p1^2 + q1^2) / |q1^2 + 2*p1*q1 - p1^2|  = e1 / h1   (reduced by gcd)
//   a/h = (p2^2 + q2^2) / |q2^2 + 2*p2*q2 - p2^2|  = a2 / h2   (reduced by gcd)
// Notice: b/h = |q1^2 - 2*p1*q1 - p1^2| / h1  and  f/h = |q2^2 - 2*p2*q2 - p2^2| / h2
// AUTOMATICALLY satisfy b^2 + h^2 = 2*e^2 and f^2 + h^2 = 2*a^2!
//
// Remaining TWO square conditions:
//   N1 = e1^2 * h2^2 + h1^2 * (h2^2 - a2^2) = square   (gives c^2)
//   N2 = e1^2 * h2^2 - h1^2 * (h2^2 - a2^2) = square   (gives g^2)
//
// Bremner's 1999 square (e=425, h=527) sits at TINY (t, s) = (3/4, 7/18) -> (e1/h1 = 25/31, a2/h2 = 373/527)!
// Sweeping |p|, q <= 300 tests ~1.5 billion (t, s) pairs and reaches centers e ~ 10^10 (E = e^2 ~ 10^20)!
// Uses __int128 (zero overflow for e1, h1 <= 2e5 => N1, N2 < 10^22 << 3.4e38!) and < 32 MB RAM!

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
    while (v > 0) { s.push_back(char('0' + (v % 10))); v /= 10; }
    std::reverse(s.begin(), s.end());
    return s;
}

static u64 gcd_u64(u64 a, u64 b) {
    while (b) { u64 t = a % b; a = b; b = t; }
    return a;
}

static u128 gcd_u128(u128 a, u128 b) {
    while (b) { u128 t = a % b; a = b; b = t; }
    return a;
}

static constexpr u64 QR64 = []() {
    u64 m = 0; for (int i = 0; i < 64; ++i) m |= (1ULL << ((i * i) & 63)); return m;
}();
static constexpr u64 QR63 = []() {
    u64 m = 0; for (int i = 0; i < 63; ++i) m |= (1ULL << ((i * i) % 63)); return m;
}();
static constexpr u64 QR65_LO = []() {
    u64 m = 0; for (int i = 0; i < 65; ++i) { int r = (i * i) % 65; if (r < 64) m |= (1ULL << r); } return m;
}();

static inline u64 isqrt_u128(u128 n) {
    if (n == 0) return 0;
    int bits = 128 - (n >> 64 ? __builtin_clzll(u64(n >> 64)) : 64 + __builtin_clzll(u64(n)));
    u128 x = u128(1) << ((bits + 1) >> 1);
    while (true) { u128 y = (x + n / x) >> 1; if (y >= x) break; x = y; }
    return u64(x);
}

static inline bool is_square_u128(u128 n) {
    if (!((QR64 >> (u64(n) & 63)) & 1ULL)) return false;
    if (!((QR63 >> u64(n % 63)) & 1ULL)) return false;
    u64 r65 = u64(n % 65);
    if (r65 < 64 && !((QR65_LO >> r65) & 1ULL)) return false;
    u64 r = isqrt_u128(n);
    return u128(r) * u128(r) == n;
}

struct Ratio {
    u64 num;  // e1 or a2 (numerator > 0)
    u64 den;  // h1 or h2 (denominator > 0)
    u64 sq_n; // num^2
    u64 sq_d; // den^2
    i64 w;    // den^2 - num^2 (signed!)
    bool operator<(const Ratio& o) const { return (num != o.num) ? (num < o.num) : (den < o.den); }
    bool operator==(const Ratio& o) const { return num == o.num && den == o.den; }
};

int main(int argc, char** argv) {
    if (argc < 2) {
        std::fprintf(stderr, "Usage: %s <max_pq> [threads=2]\n", argv[0]);
        return 1;
    }
    int M = std::atoi(argv[1]);
    int threads = (argc >= 3) ? std::atoi(argv[2]) : 2;

    auto t0 = std::chrono::steady_clock::now();
    std::vector<Ratio> ratios;
    ratios.reserve(size_t(M) * M);
    for (int q = 1; q <= M; ++q) {
        for (int p = -M; p <= M; ++p) {
            if (p == 0 || p == q || p == -q) continue;
            if (gcd_u64(u64(p < 0 ? -p : p), u64(q)) != 1) continue;
            i64 num = i64(p) * p + i64(q) * q;
            i64 den = i64(q) * q + 2 * i64(p) * q - i64(p) * p;
            if (den < 0) den = -den;
            if (den == 0 || num == den) continue;
            // Check b = |q^2 - 2pq - p^2| != 0
            i64 b = i64(q) * q - 2 * i64(p) * q - i64(p) * p;
            if (b == 0) continue;
            u64 g = gcd_u64(u64(num), u64(den));
            u64 rn = u64(num) / g;
            u64 rd = u64(den) / g;
            // For our u64 sq_n/sq_d: max rn <= 2*M^2 <= 2e6 => sq_n <= 4e12 fits in u64!
            ratios.push_back({rn, rd, rn * rn, rd * rd, i64(rd * rd) - i64(rn * rn)});
        }
    }
    std::sort(ratios.begin(), ratios.end());
    ratios.erase(std::unique(ratios.begin(), ratios.end()), ratios.end());
    const size_t N = ratios.size();
    auto t1 = std::chrono::steady_clock::now();
    std::printf("[INIT] (t,s)-space 7.IV Hunter M=%d | unique ratios N=%zu | total pairs=%llu | threads=%d (gen %.1f ms)\n",
                M, N, (unsigned long long)(u64(N) * u64(N - 1)), threads,
                std::chrono::duration<double, std::milli>(t1 - t0).count());
    std::fflush(stdout);

    std::atomic<size_t> next_i{0};
    std::atomic<u64> hits{0};
    std::mutex hit_mtx;

    auto worker = [&]() {
        while (true) {
            size_t i = next_i.fetch_add(1, std::memory_order_relaxed);
            if (i >= N) break;
            const Ratio& r1 = ratios[i]; // plays role of (e1, h1)
            const u128 U1 = r1.sq_n;
            const u128 V1 = r1.sq_d;

            for (size_t j = 0; j < N; ++j) {
                if (i == j) continue;
                const Ratio& r2 = ratios[j]; // plays role of (a2, h2)
                const u128 base = U1 * u128(r2.sq_d); // e1^2 * h2^2
                const i128 delta = i128(V1) * i128(r2.w); // h1^2 * (h2^2 - a2^2)
                i128 n1s = i128(base) + delta;
                i128 n2s = i128(base) - delta;
                if (n1s <= 0 || n2s <= 0) continue;
                u128 n1 = u128(n1s);
                u128 n2 = u128(n2s);
                if (!((QR64 >> (u64(n1) & 63)) & 1ULL)) continue;
                if (!((QR64 >> (u64(n2) & 63)) & 1ULL)) continue;
                if (!is_square_u128(n1)) continue;
                if (!is_square_u128(n2)) continue;

                // Reconstruct exact primitive integer grid (e, x, y)!
                // h = lcm(h1, h2) = h1 * (h2 / gcd(h1, h2))
                u64 g_h = gcd_u64(r1.den, r2.den);
                u128 e_int = u128(r1.num) * (r2.den / g_h);
                u128 a_int = u128(r2.num) * (r1.den / g_h);
                u128 h_int = u128(r1.den) * (r2.den / g_h);
                u128 E = e_int * e_int;
                u128 A2 = a_int * a_int;
                u128 H2 = h_int * h_int;
                i128 xv = i128(E) - i128(A2);
                i128 yv = i128(H2) - i128(A2);
                u128 ax = u128(xv < 0 ? -xv : xv);
                u128 ay = u128(yv < 0 ? -yv : yv);
                if (ax == 0 || ay == 0 || ax == ay || ax + ay >= E) continue;
                u128 gg = gcd_u128(E, gcd_u128(ax, ay));
                E /= gg; ax /= gg; ay /= gg;

                // Count exact squares among all 9 cells!
                u128 cells[9] = {
                    E - ax, E + ax, E - ay, E + ay,
                    E - (ax + ay), E + (ax + ay),
                    E - (ax > ay ? ax - ay : ay - ax), E + (ax > ay ? ax - ay : ay - ax),
                    E
                };
                int sq = 0;
                for (int c = 0; c < 9; ++c) {
                    if (is_square_u128(cells[c])) ++sq;
                }
                if (sq >= 7) {
                    hits.fetch_add(1, std::memory_order_relaxed);
                    std::lock_guard<std::mutex> lk(hit_mtx);
                    std::printf("[HIT TS-7IV %d/9] r1=%llu/%llu r2=%llu/%llu | E=%s x=%s y=%s\n",
                                sq, (unsigned long long)r1.num, (unsigned long long)r1.den,
                                (unsigned long long)r2.num, (unsigned long long)r2.den,
                                u128_to_str(E).c_str(), u128_to_str(ax).c_str(), u128_to_str(ay).c_str());
                    std::fflush(stdout);
                }
            }
        }
    };

    std::vector<std::thread> pool;
    for (int t = 0; t < threads; ++t) pool.emplace_back(worker);
    for (auto& th : pool) th.join();

    auto t2 = std::chrono::steady_clock::now();
    std::printf("[DONE] (t,s)-space 7.IV Hunter M=%d | pairs=%llu | hits=%llu | time=%.2f s\n",
                M, (unsigned long long)(u64(N) * u64(N - 1)),
                (unsigned long long)hits.load(), std::chrono::duration<double>(t2 - t1).count());
    return 0;
}
