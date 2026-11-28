/*
 * orbits.c -- tail (mu), cycle (lam) and rho = mu + lam for orbits of T_q and of randomised maps.
 * Used by scripts/exp19_orbits.py (Experiments 16/18 extended).  Exact integer arithmetic (unsigned 128 bit);
 * an orbit that exceeds 2^120 is reported as overflow and counted, never silently dropped.
 *
 * Maps on odd y (even y -> y/2 in all modes):
 *   mode 0  real:       (3y+q)/2
 *   mode 1  surrogate:  (3y+q_y)/2, q_y = q + 6 r_y, r_y = mix(y,seed) mod (2R+1) - R, R = floor(W q / 6)
 *   mode 2..5 factorial families of Exp 18: pairs {a, a+2s}, images u=(3a+q)/2, u+3s;
 *            2: congruence kept, injective   3: kept, merged   4: broken, injective   5: broken, merged
 * Hash identical to the Python scripts (splitmix64), so results agree exactly with Exp 16/18 for equal inputs.
 * Start values: odd y < q, 3 does not divide y; all of them (nstarts = 0) or nstarts chosen by a hash of (q, i).
 * Brent's algorithm gives lam; mu by a second pass.  Output per q:  q n mean_mu mean_lam mean_rho overflow
 * Usage: ./orbits MODE W SEED NSTARTS q1 q2 ...
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
typedef unsigned __int128 u128;
static const u128 LIMIT = ((u128)1) << 120;
static uint64_t mix(uint64_t y, uint64_t seed) {
    uint64_t z = y + seed * 0x9E3779B97F4A7C15ULL;
    z ^= z >> 30; z *= 0xBF58476D1CE4E5B9ULL; z ^= z >> 27; z *= 0x94D049BB133111EBULL; return z ^ (z >> 31);
}
static int mode; static double W; static uint64_t seed, q, R, s;
static int overflow;
static u128 step(u128 y) {
    if (!(y & 1)) return y >> 1;
    if (y >= LIMIT) { overflow = 1; return 1; }
    if (mode == 0) return (3 * y + q) >> 1;
    if (mode == 1) {
        if (y >> 64) { overflow = 1; return 1; }         /* hash defined on 64-bit values only */
        int64_t r = (int64_t)(mix((uint64_t)y, seed) % (2 * R + 1)) - (int64_t)R;
        u128 qy = (u128)((int64_t)q + 6 * r);
        return (3 * y + qy) >> 1;
    }
    /* factorial families */
    if (y >> 64) { overflow = 1; return 1; }
    uint64_t yy = (uint64_t)y; int A = (mode == 2 || mode == 3), I = (mode == 2 || mode == 4);
    uint64_t ss = A ? q : (((q + 1) % 3) ? q + 1 : q + 2);
    int first = ((yy / (2 * ss)) % 2) == 0;
    uint64_t lo = first ? yy : yy - 2 * ss;
    if ((lo + 2 * ss) % 3 == 0 || lo % 3 == 0) return (3 * y + q) >> 1;
    u128 u = (3 * (u128)lo + q) >> 1; int c = mix(lo, seed) & 1;
    if (I) return (c ^ (first ? 0 : 1)) ? u + 3 * (u128)ss : u;
    return c ? u + 3 * (u128)ss : u;
}
static void orbit(u128 y0, uint64_t *mu, uint64_t *lam) {
    /* Brent */
    uint64_t power = 1, l = 1; u128 tort = y0, hare = step(y0);
    while (tort != hare && !overflow) {
        if (power == l) { tort = hare; power <<= 1; l = 0; }
        hare = step(hare); l++;
    }
    if (overflow) return;
    u128 a = y0, b = y0; for (uint64_t i = 0; i < l; i++) b = step(b);
    uint64_t m = 0; while (a != b) { a = step(a); b = step(b); m++; }
    *mu = m; *lam = l;
}
int main(int argc, char **argv) {
    if (argc < 6) { fprintf(stderr, "usage: orbits MODE W SEED NSTARTS q...\n"); return 1; }
    mode = atoi(argv[1]); W = atof(argv[2]); seed = strtoull(argv[3], 0, 10); uint64_t ns = strtoull(argv[4], 0, 10);
    for (int ai = 5; ai < argc; ai++) {
        q = strtoull(argv[ai], 0, 10); R = (uint64_t)(W * (double)q / 6.0);
        double smu = 0, slam = 0; uint64_t n = 0, nover = 0;
        uint64_t total = 0; for (uint64_t y = 1; y < q; y += 2) if (y % 3) total++;
        uint64_t i = 0;
        for (uint64_t y = 1; y < q; y += 2) {
            if (y % 3 == 0) continue;
            if (ns && ns < total) {   /* keep start with probability ns/total, decided by a hash */
                if ((mix(y, 0xC0FFEEULL + q) % total) >= ns) continue;
            }
            uint64_t mu = 0, lam = 0; overflow = 0;
            orbit(y, &mu, &lam);
            if (overflow) { nover++; continue; }
            smu += mu; slam += lam; n++; i++;
        }
        printf("%llu %llu %.6f %.6f %.6f %llu\n", (unsigned long long)q, (unsigned long long)n,
               smu / n, slam / n, (smu + slam) / n, (unsigned long long)nover);
        fflush(stdout);
    }
    return 0;
}
