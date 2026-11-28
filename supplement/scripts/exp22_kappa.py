"""
Experiment 22 (plan: EXP22_PLAN_2026-10-09.md): numerical spectral constant kappa_new(d; r)
of Theorem 3.2.

M_z f = f o A + z f o B on functions on Z/dZ, A(x) = x/2, B(x) = (3x+1)/2 (inverses mod d).
In the Fourier basis chi_t(x) = e(tx/d), f = sum_t c_t chi_t, one has
    M_z chi_t = chi_{t/2} + z e((t/2)/d) chi_{3t/2},
so the coefficients transform as
    c'_s = c_{2s} + z * e(s * 3^{-1} / d) * c_{2 s 3^{-1}}        (indices mod d).
Since 2 and 3 are units mod d, gcd(t, d) is preserved, so W_d = span{chi_t : gcd(t,d)=1}
is invariant; V_d (sum-zero functions) = direct sum over g | d, g < d of span{chi_t : gcd(t,d)=g},
and the summand for g is the lift of W_{d/g}. Hence kappa(d) = max_{e | d, e > 1} kappa_new(e).

kappa_new(d; r) := max over the evaluated angles of rho(M_{r e^{i theta}} | W_d) / (1 + r).

Methods: (P) power iteration, growth rate of the norm over steps [n/2, n] ("full") and
         [3n/4, n] ("late");  (E) dense eigenvalues on W_d (validation);
         u_n: ||M_z^n restricted to V_d||^{1/n} / (1+r) by dense SVD (descriptive).
"""
import numpy as np, math

GAMMA = math.log(2) / math.log(3)
P_VALUES = [0.50, 0.62, GAMMA, 0.70]
P_DECISION = [0.62, GAMMA]


def r_of(p):
    return p / (1 - p)


def setup(d):
    t = np.arange(1, d, dtype=np.int64)
    t = t[np.gcd(t, d) == 1]
    pos = -np.ones(d, dtype=np.int64)
    pos[t] = np.arange(len(t))
    inv3 = pow(3, -1, d)
    src0 = pos[(2 * t) % d]
    src1 = pos[((2 * t) % d * inv3) % d]
    phase = np.exp(2j * np.pi * (((t * inv3) % d) / d))
    assert (src0 >= 0).all() and (src1 >= 0).all()
    return src0, src1, phase


def _power_block(s0, s1, ph, zs, n, rng):
    c = rng.standard_normal((len(s0), len(zs))) + 1j * rng.standard_normal((len(s0), len(zs)))
    c /= np.linalg.norm(c, axis=0)
    zph = ph[:, None] * zs[None, :]
    logs = np.zeros(len(zs))
    mark = {}
    for j in range(1, n + 1):
        c = c[s0, :] + zph * c[s1, :]
        nrm = np.linalg.norm(c, axis=0)
        logs += np.log(nrm)
        c /= nrm
        if j == n // 2 or j == 3 * n // 4:
            mark[j] = logs.copy()
    full = np.exp((logs - mark[n // 2]) / (n - n // 2)) / (1 + np.abs(zs))
    late = np.exp((logs - mark[3 * n // 4]) / (n - 3 * n // 4)) / (1 + np.abs(zs))
    return full, late


def kappa_power(d, zs, n=300, seed=0, setup_cache=None, max_elems=2 * 10**7):
    """returns arrays (full, late), one entry per z."""
    s0, s1, ph = setup_cache if setup_cache is not None else setup(d)
    zs = np.asarray(zs, dtype=complex)
    rng = np.random.default_rng([seed, d])
    per = max(1, max_elems // max(1, len(s0)))
    full, late = [], []
    for i in range(0, len(zs), per):
        f, l = _power_block(s0, s1, ph, zs[i:i + per], n, rng)
        full.append(f); late.append(l)
    return np.concatenate(full), np.concatenate(late)


def dense_W(d, z, setup_cache=None):
    s0, s1, ph = setup_cache if setup_cache is not None else setup(d)
    m = len(s0)
    M = np.zeros((m, m), dtype=complex)
    idx = np.arange(m)
    M[idx, s0] += 1
    M[idx, s1] += z * ph
    return M


def kappa_dense(d, zs, setup_cache=None):
    sc = setup_cache if setup_cache is not None else setup(d)
    return np.array([max(abs(np.linalg.eigvals(dense_W(d, z, sc)))) / (1 + abs(z)) for z in zs])


def norm_bound(d, z, ns):
    """u_n = ||M_z^n on V_d||^{1/n}/(1+|z|) for n in ns (dense, x-space, projected to V_d)."""
    inv2 = pow(2, -1, d)
    x = np.arange(d)
    A = (x * inv2) % d
    B = ((3 * x + 1) * inv2) % d
    M = np.zeros((d, d), dtype=complex)
    M[x, A] += 1
    M[x, B] += z
    # orthonormal basis of V_d
    Q = np.linalg.qr(np.eye(d)[:, 1:] - 1.0 / d)[0]
    Mv = Q.conj().T @ M @ Q
    out = {}
    P = np.eye(d - 1, dtype=complex)
    k = 0
    for n in sorted(ns):
        while k < n:
            P = Mv @ P
            k += 1
        out[n] = float(np.linalg.norm(P, 2) ** (1.0 / n) / (1 + abs(z)))
    return out


# ---------- number theory helpers ----------

def is_prime(n):
    if n < 2:
        return False
    for p in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if n % p == 0:
            return n == p
    dd, s = n - 1, 0
    while dd % 2 == 0:
        dd //= 2; s += 1
    for a in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        x = pow(a, dd, n)
        if x in (1, n - 1):
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


def next_prime(n):
    n += 1
    while not is_prime(n) or n % 2 == 0 or n % 3 == 0:
        n += 1
    return n


def mult_order(a, p):
    k, v = 1, a % p
    while v != 1:
        v = v * a % p
        k += 1
    return k


def subgroup23_size(p):
    """|<2,3>| in (Z/p)^* for prime p."""
    o2 = mult_order(2, p)
    H = set()
    v = 1
    for _ in range(o2):
        H.add(v); v = v * 2 % p
    o3 = mult_order(3, p)
    # smallest j with 3^j in <2>
    v, j = 3 % p, 1
    while v not in H:
        v = v * 3 % p; j += 1
    return o2 * j
