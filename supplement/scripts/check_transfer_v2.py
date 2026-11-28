#!/usr/bin/env python3
"""Checks for paper v2 (Corollary 4, Remark on rStation paper 8).

1. Transfer identity: for d | 2^L - 3^k (gcd(d,6)=1, 1 <= k <= L),
   #{compositions a of L into k positive parts : d | C(a)} / C(L-1,k-1)
     = #{words of length L with k ones : d | beta} / C(L,k),
   and the same on primitive compositions / primitive words.
   Also checks C(a) = beta(omega(a)) and the bijection a <-> omega(a).
2. rStation paper 8, Theorem 7: N_5^unres(0; k, k+2) = 0 for odd k >= 3,
   and N_7(0; 2m, 4m-3) = 2*binom(m,3) on the {1,2} valuation alphabet.

Exact integer arithmetic; exit code 0 iff every check passes.
"""
import sys
from itertools import combinations
from math import comb, gcd


def beta(word):
    """beta_omega = sum_i 3^(k-1-i) 2^(sigma_i)."""
    ones = [j for j, b in enumerate(word) if b]
    k = len(ones)
    return sum(3 ** (k - 1 - i) * 2 ** s for i, s in enumerate(ones))


def C(a):
    """Paper 8: C(a) = sum_j 3^(k-1-j) 2^(S_j), S_j = a_0 + ... + a_(j-1)."""
    k, S, tot = len(a), 0, 0
    for j, aj in enumerate(a):
        tot += 3 ** (k - 1 - j) * 2 ** S
        S += aj
    return tot


def omega(a):
    w = []
    for aj in a:
        w += [1] + [0] * (aj - 1)
    return tuple(w)


def compositions(n, k):
    for cuts in combinations(range(1, n), k - 1):
        pts = (0,) + cuts + (n,)
        yield tuple(pts[i + 1] - pts[i] for i in range(k))


def words(L, k):
    for pos in combinations(range(L), k):
        w = [0] * L
        for p in pos:
            w[p] = 1
        yield tuple(w)


def primitive(seq):
    n = len(seq)
    return not any(n % e == 0 and seq == seq[:e] * (n // e) for e in range(1, n))


def main():
    ok = True
    checked = 0
    for L in range(2, 19):
        for k in range(1, L + 1):
            D = 2 ** L - 3 ** k
            divs = [d for d in range(5, 200) if gcd(d, 6) == 1 and D % d == 0]
            if not divs:
                continue
            comps = list(compositions(L, k))
            ws = list(words(L, k))
            assert len(comps) == comb(L - 1, k - 1) and len(ws) == comb(L, k)
            # bijection and numerator identity
            img = {omega(a) for a in comps}
            if img != {w for w in ws if w[0] == 1} or any(C(a) != beta(omega(a)) for a in comps):
                ok = False
                print("bijection/numerator FAIL", L, k)
            for prim in (False, True):
                cs = [a for a in comps if (not prim or primitive(a))]
                wl = [w for w in ws if (not prim or primitive(w))]
                if prim and any(primitive(a) != primitive(omega(a)) for a in comps):
                    ok = False
                    print("primitivity FAIL", L, k)
                for d in divs:
                    nc = sum(1 for a in cs if C(a) % d == 0)
                    nw = sum(1 for w in wl if beta(w) % d == 0)
                    # nc / |cs| == nw / |wl|  <=>  nc * |wl| == nw * |cs|
                    if len(cs) and nc * len(wl) != nw * len(cs):
                        ok = False
                        print("transfer FAIL", L, k, d, prim, nc, len(cs), nw, len(wl))
                    checked += 1
    print(f"transfer identity: {checked} (L,k,d,primitive?) cases checked, {'OK' if ok else 'FAIL'}")

    # Paper 8, mod 5: odd k, S = k+2
    ok5 = True
    for k in range(3, 16, 2):
        S = k + 2
        assert (2 ** S - 3 ** k) % 5 == 0
        n0 = sum(1 for a in compositions(S, k) if C(a) % 5 == 0)
        ok5 &= n0 == 0
    print("paper 8 mod 5 (odd k <= 15, S=k+2): N_5 = 0", "OK" if ok5 else "FAIL")

    # Paper 8, mod 7: {1,2}-alphabet, k=2m, S=4m-3 (three 1s, 2m-3 twos)
    ok7 = True
    for m in range(4, 12):
        k, S = 2 * m, 4 * m - 3
        assert (2 ** S - 3 ** k) % 7 == 0
        n0 = 0
        for ones_pos in combinations(range(k), 3):
            a = tuple(1 if j in ones_pos else 2 for j in range(k))
            assert sum(a) == S
            n0 += C(a) % 7 == 0
        ok7 &= n0 == 2 * comb(m, 3)
        # same counting set seen as parity words: k/L = 2m/(4m-3)
    print("paper 8 mod 7 ({1,2}, k=2m, S=4m-3, 4<=m<=11): N_7 = 2 binom(m,3)", "OK" if ok7 else "FAIL")
    return 0 if (ok and ok5 and ok7) else 1


if __name__ == "__main__":
    sys.exit(main())
