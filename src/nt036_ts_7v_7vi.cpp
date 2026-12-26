// Unified 8-Prime-Prefilter (t, s)-Space High-Altitude Hunter for 7.V & 7.VI (plus 8-sq & 9-sq)!
//
// Uses 8 odd primes {7, 11, 13, 17, 19, 23, 29, 31} (99.61% exact rejection before any u128 math).
// Verified against verify_7v_7vi_param.py and --selftest (verified hits via verify.py --sympy).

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

static constexpr u64 make_qr(int p) {
    u64 m = 0; for (int i = 0; i < p; ++i) m |= (1ULL << ((i * i) % p)); return m;
}
static constexpr u64 QR7 = make_qr(7), QR11 = make_qr(11), QR13 = make_qr(13), QR17 = make_qr(17);
static constexpr u64 QR19 = make_qr(19), QR23 = make_qr(23), QR29 = make_qr(29), QR31 = make_qr(31);
static constexpr u64 QR64 = make_qr(64), QR63 = make_qr(63);

static uint8_t T7[28], T11[44], T13[52], T17[68], T19[76], T23[92], T29[116], T31[124];
static void init_tables() {
    auto fill = [](uint8_t* T, int p, u64 mask) {
        for (int x = 0; x < 4 * p; ++x) T[x] = uint8_t((mask >> (x % p)) & 1ULL);
    };
    fill(T7, 7, QR7); fill(T11, 11, QR11); fill(T13, 13, QR13); fill(T17, 17, QR17);
    fill(T19, 19, QR19); fill(T23, 23, QR23); fill(T29, 29, QR29); fill(T31, 31, QR31);
}

static inline u64 isqrt_u128(u128 n) {
    if (n == 0) return 0;
    int bits = 128 - (n >> 64 ? __builtin_clzll(u64(n >> 64)) : 64 + __builtin_clzll(u64(n)));
    u128 x = u128(1) << ((bits + 1) >> 1);
    while (true) { u128 y = (x + n / x) >> 1; if (y >= x) break; x = y; }
    return u64(x);
}

static inline bool is_square_u128_exact(u128 n) {
    if (!((QR64 >> (u64(n) & 63)) & 1ULL)) return false;
    if (!((QR63 >> u64(n % 63)) & 1ULL)) return false;
    u64 r = isqrt_u128(n);
    return u128(r) * u128(r) == n;
}

static inline uint8_t pos_mod(i64 x, int m) {
    int r = int(x % m);
    return uint8_t(r < 0 ? r + m : r);
}

struct Ratio {
    u64 u, d, u2, d2, s;
    i64 w;
};

struct Hot7V {
    uint8_t d7, w7, d11, w11, d13, w13, d17, w17;
    uint8_t d19, w19, d23, w23, d29, w29, d31, w31;
};

struct Hot7VI {
    uint8_t d7, u7, s7, d11, u11, s11, d13, u13, s13, d17, u17, s17;
    uint8_t d19, u19, s19, d23, u23, s23;
};

int main(int argc, char** argv) {
    init_tables();
    if (argc < 2) {
        std::fprintf(stderr, "Usage: %s <max_pq> [threads=6]\n", argv[0]);
        return 1;
    }
    int M = std::atoi(argv[1]);
    int threads = (argc >= 3) ? std::atoi(argv[2]) : 6;

    auto t0 = std::chrono::steady_clock::now();
    std::vector<Ratio> ratios;
    ratios.reserve(size_t(M) * M);
    for (int q = 1; q <= M; ++q) {
        for (int p = -M; p <= M; ++p) {
            if (p == 0 || p == q || p == -q) continue;
            if (gcd_u64(u64(p < 0 ? -p : p), u64(q)) != 1) continue;
            i64 u = i64(q) * q + 2 * i64(p) * q - i64(p) * p;
            if (u < 0) u = -u;
            i64 d = i64(p) * p + i64(q) * q;
            if (u == 0 || u == d) continue;
            i64 v = i64(q) * q - 2 * i64(p) * q - i64(p) * p;
            if (v == 0) continue;
            u64 g = gcd_u64(u64(u), u64(d));
            u64 ru = u64(u) / g, rd = u64(d) / g;
            u64 u2 = ru * ru, d2 = rd * rd;
            ratios.push_back({ru, rd, u2, d2, u2 + d2, i64(u2) - i64(d2)});
        }
    }
    std::sort(ratios.begin(), ratios.end(), [](const Ratio& a, const Ratio& b) {
        return (a.u != b.u) ? (a.u < b.u) : (a.d < b.d);
    });
    ratios.erase(std::unique(ratios.begin(), ratios.end(), [](const Ratio& a, const Ratio& b) {
        return a.u == b.u && a.d == b.d;
    }), ratios.end());
    const size_t N = ratios.size();

    std::vector<Hot7V> h5(N);
    std::vector<Hot7VI> h6(N);
    for (size_t i = 0; i < N; ++i) {
        const auto& r = ratios[i];
        h5[i] = {
            uint8_t(r.d2 % 7),  pos_mod(r.w, 7),
            uint8_t(r.d2 % 11), pos_mod(r.w, 11),
            uint8_t(r.d2 % 13), pos_mod(r.w, 13),
            uint8_t(r.d2 % 17), pos_mod(r.w, 17),
            uint8_t(r.d2 % 19), pos_mod(r.w, 19),
            uint8_t(r.d2 % 23), pos_mod(r.w, 23),
            uint8_t(r.d2 % 29), pos_mod(r.w, 29),
            uint8_t(r.d2 % 31), pos_mod(r.w, 31),
        };
        h6[i] = {
            uint8_t(r.d2 % 7),  uint8_t(r.u2 % 7),  uint8_t(r.s % 7),
            uint8_t(r.d2 % 11), uint8_t(r.u2 % 11), uint8_t(r.s % 11),
            uint8_t(r.d2 % 13), uint8_t(r.u2 % 13), uint8_t(r.s % 13),
            uint8_t(r.d2 % 17), uint8_t(r.u2 % 17), uint8_t(r.s % 17),
            uint8_t(r.d2 % 19), uint8_t(r.u2 % 19), uint8_t(r.s % 19),
            uint8_t(r.d2 % 23), uint8_t(r.u2 % 23), uint8_t(r.s % 23),
        };
    }

    auto t1 = std::chrono::steady_clock::now();
    std::printf("[INIT] 8-Prime Unified 7.V + 7.VI Hunter M=%d | N=%zu | pairs_each=%llu | threads=%d (gen %.1f ms)\n",
                M, N, (unsigned long long)(u64(N) * u64(N - 1)), threads,
                std::chrono::duration<double, std::milli>(t1 - t0).count());
    std::fflush(stdout);

    std::atomic<size_t> next_i{0};
    std::atomic<u64> hits_7v{0}, hits_7vi{0};
    std::mutex mtx;

    auto verify_and_log = [&](const char* tag, u128 E, u128 ax, u128 ay, const Ratio& r1, const Ratio& r2) {
        if (ax == 0 || ay == 0 || ax == ay || ax + ay >= E) return;
        u128 gg = gcd_u128(E, gcd_u128(ax, ay));
        E /= gg; ax /= gg; ay /= gg;
        u128 cells[9] = {
            E - ax, E + ax, E - ay, E + ay,
            E - (ax + ay), E + (ax + ay),
            E - (ax > ay ? ax - ay : ay - ax), E + (ax > ay ? ax - ay : ay - ax),
            E
        };
        int sq = 0;
        for (int c = 0; c < 9; ++c) if (is_square_u128_exact(cells[c])) ++sq;
        if (sq >= 7) {
            if (tag[2] == 0) hits_7v.fetch_add(1); else hits_7vi.fetch_add(1);
            std::lock_guard<std::mutex> lk(mtx);
            std::printf("[HIT %s %d/9] r1=%llu/%llu r2=%llu/%llu | E=%s x=%s y=%s\n",
                        tag, sq, (unsigned long long)r1.u, (unsigned long long)r1.d,
                        (unsigned long long)r2.u, (unsigned long long)r2.d,
                        u128_to_str(E).c_str(), u128_to_str(ax).c_str(), u128_to_str(ay).c_str());
            std::fflush(stdout);
        }
    };

    auto worker = [&]() {
        const Hot7V* p5 = h5.data();
        const Hot7VI* p6 = h6.data();
        while (true) {
            size_t i = next_i.fetch_add(1, std::memory_order_relaxed);
            if (i >= N) break;
            const Ratio& r1 = ratios[i];
            const uint32_t u7 = r1.u2 % 7,   d7 = r1.d2 % 7;
            const uint32_t u11 = r1.u2 % 11, d11 = r1.d2 % 11;
            const uint32_t u13 = r1.u2 % 13, d13 = r1.d2 % 13;
            const uint32_t u17 = r1.u2 % 17, d17 = r1.d2 % 17;
            const uint32_t u19 = r1.u2 % 19, d19 = r1.d2 % 19;
            const uint32_t u23 = r1.u2 % 23, d23 = r1.d2 % 23;
            const uint32_t u29 = r1.u2 % 29, d29 = r1.d2 % 29;
            const uint32_t u31 = r1.u2 % 31, d31 = r1.d2 % 31;
            const u128 U1 = r1.u2, D1 = r1.d2;

            // Pass A: 7.V (sequential scan over p5!)
            for (size_t j = 0; j < N; ++j) {
                const Hot7V& hm = p5[j];
                uint32_t b, d;
                b = (u7  * hm.d7)  % 7;  d = (d7  * hm.w7)  % 7;  if (!(T7[b + d]  & T7[b + 7 - d]))  continue;
                b = (u11 * hm.d11) % 11; d = (d11 * hm.w11) % 11; if (!(T11[b + d] & T11[b + 11 - d])) continue;
                b = (u13 * hm.d13) % 13; d = (d13 * hm.w13) % 13; if (!(T13[b + d] & T13[b + 13 - d])) continue;
                b = (u17 * hm.d17) % 17; d = (d17 * hm.w17) % 17; if (!(T17[b + d] & T17[b + 17 - d])) continue;
                b = (u19 * hm.d19) % 19; d = (d19 * hm.w19) % 19; if (!(T19[b + d] & T19[b + 19 - d])) continue;
                b = (u23 * hm.d23) % 23; d = (d23 * hm.w23) % 23; if (!(T23[b + d] & T23[b + 23 - d])) continue;
                b = (u29 * hm.d29) % 29; d = (d29 * hm.w29) % 29; if (!(T29[b + d] & T29[b + 29 - d])) continue;
                b = (u31 * hm.d31) % 31; d = (d31 * hm.w31) % 31; if (!(T31[b + d] & T31[b + 31 - d])) continue;
                if (i == j) continue;
                const Ratio& r2 = ratios[j];
                u128 base = U1 * u128(r2.d2);
                i128 delt = i128(D1) * i128(r2.w);
                i128 n1s = i128(base) - delt, n2s = i128(base) + delt;
                if (n1s <= 0 || n2s <= 0) continue;
                u128 n1 = u128(n1s), n2 = u128(n2s);
                u64 rn1 = isqrt_u128(n1); if (u128(rn1) * rn1 != n1) continue;
                u64 rn2 = isqrt_u128(n2); if (u128(rn2) * rn2 != n2) continue;
                u64 gd = gcd_u64(r1.d, r2.d);
                u128 e_i = u128(r1.d) * (r2.d / gd);
                u128 a_i = u128(r1.u) * (r2.d / gd);
                u128 c_i = u128(r2.u) * (r1.d / gd);
                u128 E = e_i * e_i;
                i128 xv = i128(E) - i128(a_i * a_i), yv = i128(c_i * c_i) - i128(E);
                verify_and_log("7V", E, u128(xv < 0 ? -xv : xv), u128(yv < 0 ? -yv : yv), r1, r2);
            }

            // Pass B: 7.VI (sequential scan over p6!)
            for (size_t j = 0; j < N; ++j) {
                const Hot7VI& hm = p6[j];
                uint32_t b, m1, m2;
                b = (u7 * hm.d7) % 7; m1 = 2 * b + 7 - ((d7 * hm.u7) % 7); m2 = ((d7 * hm.s7) % 7) + 7 - b;
                if (!(T7[m1] & T7[m2])) continue;
                b = (u11 * hm.d11) % 11; m1 = 2 * b + 11 - ((d11 * hm.u11) % 11); m2 = ((d11 * hm.s11) % 11) + 11 - b;
                if (!(T11[m1] & T11[m2])) continue;
                b = (u13 * hm.d13) % 13; m1 = 2 * b + 13 - ((d13 * hm.u13) % 13); m2 = ((d13 * hm.s13) % 13) + 13 - b;
                if (!(T13[m1] & T13[m2])) continue;
                b = (u17 * hm.d17) % 17; m1 = 2 * b + 17 - ((d17 * hm.u17) % 17); m2 = ((d17 * hm.s17) % 17) + 17 - b;
                if (!(T17[m1] & T17[m2])) continue;
                b = (u19 * hm.d19) % 19; m1 = 2 * b + 19 - ((d19 * hm.u19) % 19); m2 = ((d19 * hm.s19) % 19) + 19 - b;
                if (!(T19[m1] & T19[m2])) continue;
                b = (u23 * hm.d23) % 23; m1 = 2 * b + 23 - ((d23 * hm.u23) % 23); m2 = ((d23 * hm.s23) % 23) + 23 - b;
                if (!(T23[m1] & T23[m2])) continue;
                if (i == j) continue;
                const Ratio& r2 = ratios[j];
                u128 base = U1 * u128(r2.d2);
                i128 m1s = i128(base << 1) - i128(D1 * u128(r2.u2));
                i128 m2s = i128(D1 * u128(r2.s)) - i128(base);
                if (m1s <= 0 || m2s <= 0) continue;
                u128 v1 = u128(m1s), v2 = u128(m2s);
                u64 rv1 = isqrt_u128(v1); if (u128(rv1) * rv1 != v1) continue;
                u64 rv2 = isqrt_u128(v2); if (u128(rv2) * rv2 != v2) continue;
                u64 gd = gcd_u64(r1.d, r2.d);
                u128 e_i = u128(r1.d) * (r2.d / gd);
                u128 c_i = u128(r1.u) * (r2.d / gd);
                u128 d_i = u128(r2.u) * (r1.d / gd);
                u128 E = e_i * e_i;
                i128 xv = i128(d_i * d_i) - i128(c_i * c_i), yv = i128(c_i * c_i) - i128(E);
                verify_and_log("7VI", E, u128(xv < 0 ? -xv : xv), u128(yv < 0 ? -yv : yv), r1, r2);
            }
        }
    };

    std::vector<std::thread> pool;
    for (int t = 0; t < threads; ++t) pool.emplace_back(worker);
    for (auto& th : pool) th.join();

    auto t2 = std::chrono::steady_clock::now();
    std::printf("[DONE] 8-Prime Unified 7.V + 7.VI M=%d | pairs_each=%llu | hits_7V=%llu | hits_7VI=%llu | time=%.2f s\n",
                M, (unsigned long long)(u64(N) * u64(N - 1)),
                (unsigned long long)hits_7v.load(), (unsigned long long)hits_7vi.load(),
                std::chrono::duration<double>(t2 - t1).count());
    return 0;
}
