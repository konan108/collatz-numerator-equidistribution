/*
 * nullmodel.c -- Experiment 21: block-randomised null models of T_q (see NULLMODEL_PLAN_2026-10-08.md, change 1).
 *
 * Even y -> y/2 in all models.  Odd y:  s = q (congruence kept, models A, C) or s = q+1 / q+2, whichever is not
 * divisible by 3 (congruence broken, models B, D).  With m = 2J+1:
 *     a = y mod 2s,  n = floor(y / 2s),  b = floor(n / m),  i = n mod m,
 *     u_t = a + 2s(bm + t)  (t = 0..m-1),   z_t = T_q(u_t) = (3 u_t + q) / 2.
 *   A, D (independent):  image z_t with t = H(y) mod m            (fixed hash of y and the seed)
 *   C, B (permutation):  image z_{pi(i)}, pi a fixed uniform permutation of the block (Fisher-Yates, seeded by u_0)
 * Every source has the same marginal image distribution (uniform on z_0..z_{m-1}) in both selection rules.
 * J = 0 gives T_q.  Model 'T' is T_q itself.
 *
 * Exact unsigned 128-bit arithmetic.  Per run the program counts separately: overflow (value > 2^120),
 * undecided (MAXSTEPS map applications in one orbit, Brent and mu pass together) and congruence violations
 * (A, C: 2F(y) != 3y mod q).  Every input and output value of the map is checked: a value >= 2^120 is overflow.
 * Start values: odd y < q, 3 does not divide y; about NSTARTS of them (target number; the selection by the same hash
 * as c/orbits.c keeps each start with probability NSTARTS/total), depending on q only, so all models use identical
 * starts.  Random choices are pseudorandom (64-bit hashes, modulo reduction): an approximation of the ideal model.
 * Output per q:  q n mean_mu mean_lam mean_rho overflow undecided violations nselected starthash
 * (n = starts with a decided orbit; nselected = n + overflow + undecided; starthash = sum of mix(y, 0x5EED) mod 2^64)
 *
 * Usage:  nullmodel MODEL J SEED NSTARTS q1 q2 ...     MODEL in T, A, B, C, D
 *         nullmodel test                               self-test (exit code 0 = all checks passed)
 * Compile: gcc -O2 -o c/nullmodel c/nullmodel.c      (needs unsigned __int128; not MSVC)
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
typedef unsigned __int128 u128;
static const u128 LIMIT = ((u128)1) << 120;
#ifndef MAXSTEPS
#define MAXSTEPS 100000000ULL
#endif
#define MAXM 33

static uint64_t mix(uint64_t y, uint64_t seed) {
    uint64_t z = y + seed * 0x9E3779B97F4A7C15ULL;
    z ^= z >> 30; z *= 0xBF58476D1CE4E5B9ULL; z ^= z >> 27; z *= 0x94D049BB133111EBULL; return z ^ (z >> 31);
}
static uint64_t mix128(u128 y, uint64_t seed) {
    return mix((uint64_t)y ^ mix((uint64_t)(y >> 64) + 0x5851F42D4C957F2DULL, seed), seed);
}

/* ---- map state ---- */
static char model; static int J, m; static uint64_t seed, q, s;
static int kept, perm;               /* kept: s = q; perm: permutation selection */
static int overflow, violation;
static uint64_t steps;

static void make_perm(u128 u0, uint8_t *p) {
    /* Fisher-Yates; each draw uses 32 random bits (multiply-shift, bias < 33/2^32) */
    uint64_t st = mix128(u0, seed), bits = st; int have = 2;
    for (int t = 0; t < m; t++) p[t] = (uint8_t)t;
    for (int t = m - 1; t > 0; t--) {
        if (!have) { st = mix(st, seed ^ 0xA0761D6478BD642FULL); bits = st; have = 2; }
        int r = (int)(((bits & 0xFFFFFFFFULL) * (uint64_t)(t + 1)) >> 32); bits >>= 32; have--;
        uint8_t x = p[t]; p[t] = p[r]; p[r] = x;
    }
}
static int perm_at(u128 u0, int i) { uint8_t p[MAXM]; make_perm(u0, p); return p[i]; }
static void setup(char mod, int JJ, uint64_t sd, uint64_t qq) {
    model = mod; J = JJ; m = 2 * J + 1; seed = sd; q = qq;
    kept = (model == 'A' || model == 'C');
    perm = (model == 'B' || model == 'C');
    s = kept ? q : (((q + 1) % 3) ? q + 1 : q + 2);
}
static u128 image_odd(u128 y) {                  /* image of odd y; y < LIMIT checked by caller */
    if (model == 'T' || J == 0) return (3 * y + q) >> 1;
    u128 S2 = 2 * (u128)s, a, base; int i;
    if (!(y >> 64)) {                            /* 64-bit fast path, same values */
        uint64_t y6 = (uint64_t)y, s2 = 2 * s, n6 = y6 / s2;
        a = y6 % s2; i = (int)(n6 % (uint64_t)m); base = (u128)(n6 - (uint64_t)i);
    } else {
        u128 n = y / S2; a = y % S2; i = (int)(n % (u128)m); base = n - (u128)i;
    }
    int t;
    if (perm) t = perm_at(a + S2 * base, i);
    else t = (int)(mix128(y, seed) % (uint64_t)m);
    u128 u = a + S2 * (base + (u128)t);
    if (u >= LIMIT) { overflow = 1; return 1; }
    return (3 * u + q) >> 1;
}
static u128 step(u128 y) {
    /* one application of the map; every input and every output must be < LIMIT (a value >= 2^120 is overflow) */
    steps++;
    if (y >= LIMIT) { overflow = 1; return 1; }
    if (!(y & 1)) return y >> 1;
    u128 z = image_odd(y);
    if (overflow) return 1;
    if (z >= LIMIT) { overflow = 1; return 1; }
    if (kept && ((2 * z) % q) != ((3 * y) % q)) violation = 1;
    return z;
}
static int orbit(u128 y0, uint64_t *mu, uint64_t *lam) {
    /* 0 ok, 1 overflow, 2 undecided.  MAXSTEPS bounds ALL map applications of one orbit (Brent and the mu pass). */
    steps = 0;
    if (y0 >= LIMIT) { overflow = 1; return 1; }
    uint64_t power = 1, l = 1; u128 tort = y0, hare = step(y0);
    while (tort != hare) {
        if (overflow) return 1;
        if (steps >= MAXSTEPS) return 2;
        if (power == l) { tort = hare; power <<= 1; l = 0; }
        hare = step(hare); l++;
    }
    if (overflow) return 1;
    u128 a = y0, b = y0;
    for (uint64_t k = 0; k < l; k++) { b = step(b); if (overflow) return 1; if (steps >= MAXSTEPS) return 2; }
    uint64_t mm = 0;
    while (a != b) {
        a = step(a); b = step(b); mm++;
        if (overflow) return 1;
        if (steps >= MAXSTEPS) return 2;
    }
    *mu = mm; *lam = l; return 0;
}
static uint64_t run(char mod, int JJ, uint64_t sd, uint64_t ns, uint64_t qq) {
    setup(mod, JJ, sd, qq);
    double smu = 0, slam = 0; uint64_t n = 0, nover = 0, nund = 0, nviol = 0, nsel = 0, shash = 0;
    uint64_t total = 0; for (uint64_t y = 1; y < q; y += 2) if (y % 3) total++;
    for (uint64_t y = 1; y < q; y += 2) {
        if (y % 3 == 0) continue;
        if (ns && ns < total && (mix(y, 0xC0FFEEULL + q) % total) >= ns) continue;   /* same rule as orbits.c */
        nsel++; shash += mix(y, 0x5EEDULL);      /* identifies the set of start values */
        uint64_t mu = 0, lam = 0; overflow = 0; violation = 0;
        int r = orbit(y, &mu, &lam);
        if (violation) nviol++;
        if (r == 1) { nover++; continue; }
        if (r == 2) { nund++; continue; }
        smu += mu; slam += lam; n++;
    }
    printf("%llu %llu %.6f %.6f %.6f %llu %llu %llu %llu %016llx\n", (unsigned long long)q, (unsigned long long)n,
           n ? smu / n : 0, n ? slam / n : 0, n ? (smu + slam) / n : 0,
           (unsigned long long)nover, (unsigned long long)nund, (unsigned long long)nviol,
           (unsigned long long)nsel, (unsigned long long)shash);
    fflush(stdout);
    return nover + nund + nviol;
}

/* ---------------- self-test ---------------- */
static int fails = 0;
#define CHECK(c, ...) do { if (!(c)) { fails++; if (fails < 20) { printf("FAIL: "); printf(__VA_ARGS__); printf("\n"); } } } while (0)
static u128 Tq(u128 y) { return (y & 1) ? (3 * y + q) >> 1 : y >> 1; }
static int cmp128(const void *x, const void *y) { u128 a = *(const u128 *)x, b = *(const u128 *)y; return a < b ? -1 : a > b; }

static int selftest(void) {
    const char models[] = "ABCD"; const int Js[] = {1, 4, 16};
    const uint64_t qs[] = {11351, 11353, 180001, 2893019, 11571541};   /* test values only, need not be prime */
    for (int qi = 0; qi < 5; qi++) for (int mi = 0; mi < 4; mi++) {
        uint64_t qq = qs[qi]; if (qq % 2 == 0 || qq % 3 == 0) continue;
        /* 1. J = 0 equals T_q, image by image */
        setup(models[mi], 0, 12345, qq);
        for (uint64_t y = 1; y < 200000; y += 2) { overflow = 0; CHECK(image_odd(y) == Tq(y), "J=0 %c q=%llu y=%llu", models[mi], (unsigned long long)qq, (unsigned long long)y); }
        for (int ji = 0; ji < 3; ji++) {
            int JJ = Js[ji]; char md = models[mi];
            setup(md, JJ, 999 + JJ, qq);
            u128 S2 = 2 * (u128)s;
            /* 2-4. pointwise congruence, mod 3, positivity on a sample of odd y, small and large */
            for (int k = 0; k < 20000; k++) {
                u128 y = (k < 10000) ? (u128)(2 * k + 1) : ((((u128)mix(k, qq)) << 20) | 1);
                overflow = 0; u128 z = image_odd(y), t0 = Tq(y);
                CHECK(z > 0, "positive");
                CHECK(z % 3 == t0 % 3, "mod 3 %c", md);
                if (kept) CHECK((2 * z) % q == (3 * y) % q, "congruence kept %c J=%d", md, JJ);
                else if (z != t0) CHECK((2 * z) % q != (3 * y) % q, "congruence broken %c J=%d", md, JJ);
            }
            /* 5-6. full blocks: candidate sets, bijectivity, injectivity */
            for (int blk = 0; blk < 300; blk++) {
                u128 a = (u128)(2 * (mix(blk, 5) % s) + 1); u128 b = (blk < 150) ? (u128)blk : (u128)(mix(blk, 6) % 1000000);
                u128 cand[MAXM], img[MAXM];
                for (int t = 0; t < m; t++) cand[t] = (3 * (a + S2 * (b * m + t)) + q) >> 1;
                for (int t = 0; t < m; t++) { overflow = 0; img[t] = image_odd(a + S2 * (b * m + t)); }
                if (perm) {
                    u128 c1[MAXM], c2[MAXM]; memcpy(c1, cand, sizeof cand); memcpy(c2, img, sizeof img);
                    qsort(c1, m, sizeof(u128), cmp128); qsort(c2, m, sizeof(u128), cmp128);
                    CHECK(memcmp(c1, c2, m * sizeof(u128)) == 0, "perm image set %c J=%d", md, JJ);
                    uint8_t p[MAXM]; make_perm(a + S2 * b * m, p); int seen[MAXM] = {0};
                    for (int t = 0; t < m; t++) seen[p[t]]++;
                    for (int t = 0; t < m; t++) CHECK(seen[t] == 1, "perm bijective");
                } else {
                    for (int t = 0; t < m; t++) { int in = 0; for (int r = 0; r < m; r++) in |= (img[t] == cand[r]); CHECK(in, "indep image in candidates"); }
                }
            }
            /* 6b. injectivity of the odd branch (perm) on all odd y in [1, 2s m R): complete blocks */
            if (perm && qq < 20000) {
                uint64_t cnt = 0; uint64_t lim = (uint64_t)(2 * s * m * 3); u128 *buf = malloc(sizeof(u128) * (lim / 2 + 1));
                for (uint64_t y = 1; y < lim; y += 2) { overflow = 0; buf[cnt++] = image_odd(y); }
                qsort(buf, cnt, sizeof(u128), cmp128); int dup = 0;
                for (uint64_t k = 1; k < cnt; k++) dup |= (buf[k] == buf[k - 1]);
                CHECK(!dup, "injective %c J=%d q=%llu", md, JJ, (unsigned long long)qq); free(buf);
            }
            /* 7. determinism: forward vs backward order, repeated evaluation (no state is kept between calls) */
            {
                enum { NN = 4000 }; static u128 f1[NN]; u128 base = (u128)mix(JJ, qq) << 8;
                for (int k = 0; k < NN; k++) { overflow = 0; f1[k] = image_odd(base + 2 * k + 1); }
                for (int k = NN - 1; k >= 0; k--) { overflow = 0; CHECK(image_odd(base + 2 * k + 1) == f1[k], "order %c", md); }
                for (int k = 0; k < NN; k += 7) { overflow = 0; CHECK(image_odd(base + 2 * k + 1) == f1[k], "repeat %c", md); }
            }
        }
    }
    /* 8. uniformity of the selected index over seeds (plausibility, chi-square) */
    for (int mi = 0; mi < 4; mi++) {
        int cnt[MAXM] = {0}; const int N = 33000; uint64_t qq = 11351;
        for (int k = 0; k < N; k++) {
            setup(models[mi], 16, 1000003 + k, qq);
            u128 y = 2 * (u128)s * 40 + 7;      /* n = 40: block 1, position 7 */
            overflow = 0; u128 z = image_odd(y);
            u128 u = (2 * z - q) / 3; int t = (int)(((u - 7) / (2 * (u128)s)) % 33);
            cnt[t]++;
        }
        double chi = 0, e = N / 33.0; for (int t = 0; t < 33; t++) chi += (cnt[t] - e) * (cnt[t] - e) / e;
        printf("uniformity %c: chi2 = %.1f (32 df; 99.9%% quantile 62.5)\n", models[mi], chi);
        CHECK(chi < 62.5, "uniformity %c", models[mi]);
    }
    /* 1b. J = 0 run means equal T_q run means */
    /* 9. value bound: every input and output >= 2^120 is overflow, independent of parity; values below pass */
    {
        const char all[] = "TABCD";
        for (int mi = 0; mi < 5; mi++) {
            setup(all[mi], all[mi] == 'T' ? 0 : 16, 4242, 11351);
            u128 cases[6] = { LIMIT - 1, LIMIT, LIMIT + 1, LIMIT - 2, (LIMIT / 3) * 2 + 1, (u128)12345 };
            int want[6] = { 1, 1, 1, 0, 1, 0 };   /* LIMIT-1 odd: image > LIMIT; LIMIT-2 even: half is fine; 2/3 LIMIT odd: image >= LIMIT */
            for (int c = 0; c < 6; c++) {
                overflow = 0; steps = 0; u128 z = step(cases[c]);
                CHECK(overflow == want[c], "bound %c case %d", all[mi], c);
                if (!overflow) CHECK(z < LIMIT, "bound output %c case %d", all[mi], c);
            }
            uint64_t mu, lam; overflow = 0;
            CHECK(orbit(LIMIT - 1, &mu, &lam) == 1, "orbit overflow %c", all[mi]);
        }
    }
    printf("J=0 vs T_q means (must be identical):\n");
    CHECK(run('T', 0, 1, 2000, 11351) == 0, "errors in T run"); CHECK(run('A', 0, 1, 2000, 11351) == 0, "errors in A run");
    CHECK(run('B', 0, 1, 2000, 11351) == 0, "errors in B run");
    printf(fails ? "SELF-TEST FAILED (%d failures)\n" : "SELF-TEST PASSED\n", fails);
    return fails ? 1 : 0;
}

int main(int argc, char **argv) {
    if (argc == 2 && !strcmp(argv[1], "test")) return selftest();
    if (argc == 7 && !strcmp(argv[1], "probe")) {      /* probe MODEL J SEED q y : one step, for error tests */
        setup(argv[2][0], atoi(argv[3]), strtoull(argv[4], 0, 10), strtoull(argv[5], 0, 10));
        u128 y = 0; for (const char *c = argv[6]; *c; c++) y = 10 * y + (u128)(*c - '0');
        overflow = 0; violation = 0; u128 z = step(y);
        printf("overflow %d violation %d image_low64 %llu\n", overflow, violation, (unsigned long long)z); return 0;
    }
    if (argc < 6) { fprintf(stderr, "usage: nullmodel MODEL J SEED NSTARTS q...  |  nullmodel test\n"); return 1; }
    char mod = argv[1][0]; int JJ = atoi(argv[2]); uint64_t sd = strtoull(argv[3], 0, 10), ns = strtoull(argv[4], 0, 10);
    if (!strchr("TABCD", mod) || JJ < 0 || 2 * JJ + 1 > MAXM) { fprintf(stderr, "bad MODEL or J\n"); return 1; }
    for (int ai = 5; ai < argc; ai++) run(mod, JJ, sd, ns, strtoull(argv[ai], 0, 10));
    return 0;
}
