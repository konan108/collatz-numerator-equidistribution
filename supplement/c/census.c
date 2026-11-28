/*
 * census.c -- independent census of the cycles of T_q(y) = y/2 (y even), (3y+q)/2 (y odd), q prime to 6.
 * Written independently of scripts/exp8_3xq_complete.py and exp12_targeted_window.py (October 2026).
 *
 * For each q in [QLO, QHI] with q = WID (mod NW):
 *  1. Window.  W(q) = max over all pairs (L,k), 1 <= k < L <= LMAX, 2^L > 3^k, 2^L = 3^k (mod q), of
 *     1/(2^(L/k) - 3)   (Belaga 2003: a cycle of length L with k odd elements has minimum <= q/(2^(L/k)-3)),
 *     at least 1.  Every cycle of T_q of length <= LMAX consisting of integers prime to q therefore has its minimum
 *     in [1, W(q) q].  (Long double, with a safety factor 1.001 and +1.)
 *  2. Search.  For every odd y <= W(q) q with 3 not dividing y and gcd(y,q) = 1, follow the orbit with Brent's
 *     cycle detection.  Stop as soon as a value < y appears (its cycle is found from a smaller start).  If a cycle
 *     is detected, walk once around it, take its minimum m, length L and number k of odd elements, and record it if
 *     m is new.  Every cycle with minimum m <= W(q) q is found at the latest from the start y = m.
 *  3. Safety.  Arithmetic is unsigned 128 bit; a value above 2^120 counts as OVERFLOW, more than MAXSTEPS steps from
 *     one start counts as UNDECIDED.  Both are reported per q and must be 0 for the census of that q to be complete.
 * Output lines:   C q m L k            one per cycle (gcd(m,q) = 1 by construction)
 *                 Q q W starts overflow undecided ncycles seconds
 * Usage: ./census QLO QHI LMAX NW WID
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <math.h>
#include <time.h>
typedef unsigned __int128 u128;
static const u128 LIM = ((u128)1) << 120;
static const uint64_t MAXSTEPS = 100000000ULL;
static uint64_t gcd64(uint64_t a, uint64_t b) { while (b) { uint64_t t = a % b; a = b; b = t; } return a; }
static uint64_t powmod(uint64_t b, uint64_t e, uint64_t m) {
    u128 r = 1 % m, x = b % m;
    while (e) { if (e & 1) r = r * x % m; x = x * x % m; e >>= 1; }
    return (uint64_t)r;
}
static long double window(uint64_t q, int lmax) {
    long double best = 1.0L;
    for (int L = 2; L <= lmax; L++) {
        uint64_t a = powmod(2, L, q);
        for (int k = 1; k < L; k++) {
            /* 2^L > 3^k  <=>  L > k log2 3 */
            if ((long double)L <= (long double)k * 1.5849625007211561814537389439478165L) break;
            if (a != powmod(3, k, q)) continue;
            long double den = expl(((long double)L / k) * 0.6931471805599453094172321214581766L) - 3.0L;
            long double w = 1.0L / den;
            if (w > best) best = w;
        }
    }
    return best * 1.001L + 1.0L;
}
typedef struct { uint64_t m; int L, k; } cyc;
int main(int argc, char **argv) {
    if (argc < 6) { fprintf(stderr, "usage: census QLO QHI LMAX NW WID\n"); return 1; }
    uint64_t qlo = strtoull(argv[1], 0, 10), qhi = strtoull(argv[2], 0, 10);
    int lmax = atoi(argv[3]); uint64_t nw = strtoull(argv[4], 0, 10), wid = strtoull(argv[5], 0, 10);
    cyc *cs = malloc(sizeof(cyc) * 100000);
    for (uint64_t q = qlo; q <= qhi; q++) {
        if (q % 2 == 0 || q % 3 == 0 || q % nw != wid) continue;
        clock_t t0 = clock();
        long double W = window(q, lmax);
        uint64_t ymax = (uint64_t)(W * (long double)q);
        uint64_t starts = 0, over = 0, undec = 0; int nc = 0;
        for (uint64_t y = 1; y <= ymax; y += 2) {
            if (y % 3 == 0 || gcd64(y, q) != 1) continue;
            starts++;
            u128 Y = y, tort = Y, hare;
            hare = (Y & 1) ? (3 * Y + q) >> 1 : Y >> 1;
            uint64_t power = 1, lam = 1, steps = 1; int pruned = 0, bad = 0;
            while (hare != tort) {
                if (hare < Y) { pruned = 1; break; }
                if (hare > LIM) { bad = 1; over++; break; }
                if (steps > MAXSTEPS) { bad = 1; undec++; break; }
                if (power == lam) { tort = hare; power <<= 1; lam = 0; }
                hare = (hare & 1) ? (3 * hare + q) >> 1 : hare >> 1;
                lam++; steps++;
            }
            if (pruned || bad) continue;
            /* walk around the cycle containing hare */
            u128 v = hare, mn = hare; int L = 0, k = 0;
            do { if (v & 1) { k++; v = (3 * v + q) >> 1; } else v >>= 1; L++; if (v < mn) mn = v; } while (v != hare);
            uint64_t m = (uint64_t)mn; int seen = 0;
            for (int i = 0; i < nc; i++) if (cs[i].m == m) { seen = 1; break; }
            if (!seen) { cs[nc].m = m; cs[nc].L = L; cs[nc].k = k; nc++; }
        }
        for (int i = 0; i < nc; i++) printf("C %llu %llu %d %d\n", (unsigned long long)q, (unsigned long long)cs[i].m, cs[i].L, cs[i].k);
        printf("Q %llu %.3Lf %llu %llu %llu %d %.2f\n", (unsigned long long)q, W, (unsigned long long)starts,
               (unsigned long long)over, (unsigned long long)undec, nc, (double)(clock() - t0) / CLOCKS_PER_SEC);
        fflush(stdout);
    }
    return 0;
}
