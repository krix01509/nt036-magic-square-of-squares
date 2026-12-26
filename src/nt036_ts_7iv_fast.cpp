// Ultra-Fast 6-Prime-Prefilter (mod 7, 11, 13, 17, 19, 23) (t, s)-Space 7.IV Hunter!
//
// Mathematical insight: since e1, h1, a2, h2 are odd and 3 !| e1,a2, N1 and N2 are AUTOMATICALLY
// == 1 (mod 8) (so mod 64 rejects 0%!) and mostly == 1 (mod 3).
// Filtering by 6 independent odd primes {7, 11, 13, 17, 19, 23} rejects ~99.97% of all pairs
// in tiny 8-bit/16-bit arithmetic BEFORE a single 128-bit multiplication or isqrt!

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

static constexpr u64 make_qr(int p) {
    u64 m = 0; for (int i = 0; i < p; ++i) m |= (1ULL << ((i * i) % p)); return m;
}
static constexpr u64 QR7  = make_qr(7);
static constexpr u64 QR11 = make_qr(11);
static constexpr u64 QR13 = make_qr(13);
static constexpr u64 QR17 = make_qr(17);
static constexpr u64 QR19 = make_qr(19);
static constexpr u64 QR23 = make_qr(23);
static constexpr u64 QR29 = make_qr(29);
static constexpr u64 QR31 = make_qr(31);
static constexpr u64 QR64 = make_qr(64);
static constexpr u64 QR63 = make_qr(63);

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
    u64 num, den, sq_n, sq_d;
    i64 w;
    double abs_w_over_d2;
};

// 16-byte hot struct: residues mod {7, 11, 13, 17, 19, 23, 29, 31} packed!
struct HotMod {
    uint8_t sd7, w7, sd11, w11, sd13, w13, sd17, w17;
    uint8_t sd19, w19, sd23, w23, sd29, w29, sd31, w31;
};

// Fast lookup table qr_pair[p][b][d] = 1 iff BOTH (b+d) mod p and (b-d) mod p are QR mod p!
// Even smaller: flat 1D array is_qr[p][x] for x in 0..2*p!
static uint8_t T7[28], T11[44], T13[52], T17[68], T19[76], T23[92], T29[116], T31[124];
static void init_tables() {
    auto fill = [](uint8_t* T, int p, u64 mask) {
        for (int x = 0; x < 4 * p; ++x) T[x] = uint8_t((mask >> (x % p)) & 1ULL);
    };
    fill(T7, 7, QR7); fill(T11, 11, QR11); fill(T13, 13, QR13); fill(T17, 17, QR17);
    fill(T19, 19, QR19); fill(T23, 23, QR23); fill(T29, 29, QR29); fill(T31, 31, QR31);
}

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
            i64 num = i64(p) * p + i64(q) * q;
            i64 den = i64(q) * q + 2 * i64(p) * q - i64(p) * p;
            if (den < 0) den = -den;
            if (den == 0 || num == den) continue;
            i64 b = i64(q) * q - 2 * i64(p) * q - i64(p) * p;
            if (b == 0) continue;
            u64 g = gcd_u64(u64(num), u64(den));
            u64 rn = u64(num) / g, rd = u64(den) / g;
            u64 sn = rn * rn, sd = rd * rd;
            i64 w = i64(sd) - i64(sn);
            double aw = double(w < 0 ? -w : w) / double(sd);
            ratios.push_back({rn, rd, sn, sd, w, aw});
        }
    }
    std::sort(ratios.begin(), ratios.end(), [](const Ratio& a, const Ratio& b) {
        return (a.num != b.num) ? (a.num < b.num) : (a.den < b.den);
    });
    ratios.erase(std::unique(ratios.begin(), ratios.end(), [](const Ratio& a, const Ratio& b) {
        return a.num == b.num && a.den == b.den;
    }), ratios.end());
    std::sort(ratios.begin(), ratios.end(), [](const Ratio& a, const Ratio& b) {
        return a.abs_w_over_d2 < b.abs_w_over_d2;
    });

    const size_t N = ratios.size();
    std::vector<HotMod> hot(N);
    for (size_t i = 0; i < N; ++i) {
        u64 sd = ratios[i].sq_d;
        i64 w = ratios[i].w;
        hot[i] = {
            uint8_t(sd % 7),  pos_mod(w, 7),
            uint8_t(sd % 11), pos_mod(w, 11),
            uint8_t(sd % 13), pos_mod(w, 13),
            uint8_t(sd % 17), pos_mod(w, 17),
            uint8_t(sd % 19), pos_mod(w, 19),
            uint8_t(sd % 23), pos_mod(w, 23),
            uint8_t(sd % 29), pos_mod(w, 29),
            uint8_t(sd % 31), pos_mod(w, 31),
        };
    }

    auto t1 = std::chrono::steady_clock::now();
    std::printf("[INIT] 8-Prime (t,s)-space 7.IV Hunter M=%d | N=%zu | threads=%d (gen %.1f ms)\n",
                M, N, threads, std::chrono::duration<double, std::milli>(t1 - t0).count());
    std::fflush(stdout);

    std::atomic<size_t> next_i{0};
    std::atomic<u64> valid_pairs{0};
    std::atomic<u64> passed_filter{0};
    std::atomic<u64> hits{0};
    std::mutex hit_mtx;

    auto worker = [&]() {
        const HotMod* hp = hot.data();
        while (true) {
            size_t i = next_i.fetch_add(1, std::memory_order_relaxed);
            if (i >= N) break;
            const Ratio& r1 = ratios[i];
            double thresh = double(r1.sq_n) / double(r1.sq_d) + 1e-12;
            size_t j_lim = std::upper_bound(
                ratios.begin(), ratios.end(), thresh,
                [](double val, const Ratio& r) { return val < r.abs_w_over_d2; }
            ) - ratios.begin();
            valid_pairs.fetch_add(j_lim, std::memory_order_relaxed);

            const uint32_t u7 = r1.sq_n % 7,   v7 = r1.sq_d % 7;
            const uint32_t u11 = r1.sq_n % 11, v11 = r1.sq_d % 11;
            const uint32_t u13 = r1.sq_n % 13, v13 = r1.sq_d % 13;
            const uint32_t u17 = r1.sq_n % 17, v17 = r1.sq_d % 17;
            const uint32_t u19 = r1.sq_n % 19, v19 = r1.sq_d % 19;
            const uint32_t u23 = r1.sq_n % 23, v23 = r1.sq_d % 23;
            const uint32_t u29 = r1.sq_n % 29, v29 = r1.sq_d % 29;
            const uint32_t u31 = r1.sq_n % 31, v31 = r1.sq_d % 31;
            const u128 U1 = r1.sq_n, V1 = r1.sq_d;

            // Precompute 1D lookup tables for this r1? Even faster: just 8-bit mult + mod!
            for (size_t j = 0; j < j_lim; ++j) {
                const HotMod& hm = hp[j];
                uint32_t b, d;
                b = (u7  * hm.sd7)  % 7;  d = (v7  * hm.w7)  % 7;  if (!(T7[b + d]  & T7[b + 7 - d]))  continue;
                b = (u11 * hm.sd11) % 11; d = (v11 * hm.w11) % 11; if (!(T11[b + d] & T11[b + 11 - d])) continue;
                b = (u13 * hm.sd13) % 13; d = (v13 * hm.w13) % 13; if (!(T13[b + d] & T13[b + 13 - d])) continue;
                b = (u17 * hm.sd17) % 17; d = (v17 * hm.w17) % 17; if (!(T17[b + d] & T17[b + 17 - d])) continue;
                b = (u19 * hm.sd19) % 19; d = (v19 * hm.w19) % 19; if (!(T19[b + d] & T19[b + 19 - d])) continue;
                b = (u23 * hm.sd23) % 23; d = (v23 * hm.w23) % 23; if (!(T23[b + d] & T23[b + 23 - d])) continue;
                b = (u29 * hm.sd29) % 29; d = (v29 * hm.w29) % 29; if (!(T29[b + d] & T29[b + 29 - d])) continue;
                b = (u31 * hm.sd31) % 31; d = (v31 * hm.w31) % 31; if (!(T31[b + d] & T31[b + 31 - d])) continue;
                if (i == j) continue;

                passed_filter.fetch_add(1, std::memory_order_relaxed);
                const Ratio& r2 = ratios[j];
                const u128 base = U1 * u128(r2.sq_d);
                const i128 delta = i128(V1) * i128(r2.w);
                i128 n1s = i128(base) + delta;
                i128 n2s = i128(base) - delta;
                if (n1s <= 0 || n2s <= 0) continue;
                u128 n1 = u128(n1s), n2 = u128(n2s);
                u64 rn1 = isqrt_u128(n1);
                if (u128(rn1) * rn1 != n1) continue;
                u64 rn2 = isqrt_u128(n2);
                if (u128(rn2) * rn2 != n2) continue;

                u64 g_h = gcd_u64(r1.den, r2.den);
                u128 e_int = u128(r1.num) * (r2.den / g_h);
                u128 a_int = u128(r2.num) * (r1.den / g_h);
                u128 h_int = u128(r1.den) * (r2.den / g_h);
                u128 E = e_int * e_int, A2 = a_int * a_int, H2 = h_int * h_int;
                i128 xv = i128(E) - i128(A2), yv = i128(H2) - i128(A2);
                u128 ax = u128(xv < 0 ? -xv : xv), ay = u128(yv < 0 ? -yv : yv);
                if (ax == 0 || ay == 0 || ax == ay || ax + ay >= E) continue;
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
    std::printf("[DONE] 8-Prime (t,s)-space 7.IV Hunter M=%d | valid_pairs=%llu | passed_8p=%llu | hits=%llu | time=%.2f s\n",
                M, (unsigned long long)valid_pairs.load(), (unsigned long long)passed_filter.load(),
                (unsigned long long)hits.load(), std::chrono::duration<double>(t2 - t1).count());
    return 0;
}
