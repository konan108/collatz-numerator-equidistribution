"""Mechanism test: rotation acts on residues by r -> r*3^{w0}/2, so the residue counts
should be nearly constant on cosets of H = <2,3> in (Z/p)^*, while class 0 is its own orbit
and is not averaged. Compare the spread WITHIN cosets with the spread of class 0."""
import sys, numpy as np, math
sys.path.insert(0, '.')
exec(open('/home/claude/collatz_ext/exp1_fluctuations.py').read().split('def self_test')[0])
from sympy import n_order
def subgroup(p):
    H={1}; frontier=[1]
    while frontier:
        x=frontier.pop()
        for g in (2,3):
            y=x*g%p
            if y not in H: H.add(y); frontier.append(y)
    return sorted(H)
for L,k,p in [(20,12,1753),(26,16,14753),(54,34,3607),(52,32,877),(48,30,499),(28,17,332447)]:
    c=residue_distribution(L,k,p); mean=c.sum()/p
    H=subgroup(p); idx=(p-1)//len(H)
    seen=set(); within=[]; coset_means=[]
    for a in range(1,p):
        if a in seen: continue
        cos=[a*h%p for h in H]; seen.update(cos)
        v=c[cos]; within.append(v.std()); coset_means.append(v.mean())
    print(f"L={L} p={p}: |H|={len(H)}, #cosets={idx} | within-coset std/mean = {np.mean(within)/mean:.2e} | "
          f"between-coset std/mean = {np.std(coset_means)/mean:.2e} | class 0 deviation = {(c[0]-mean)/mean:+.2e}")
