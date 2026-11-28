import random, numpy as np
from collections import Counter
def beta(w):  # correct form: sum over ones of 3^{#ones to the right} 2^{position}
    L=len(w); return sum(3**sum(w[j+1:])*2**j for j in range(L) if w[j])
# (a) identity 2*beta(shift w) = 3^{w0} beta(w) + w0*Delta
bad=0
for _ in range(20000):
    L=random.randint(2,40); k=random.randint(0,L); w=[1]*k+[0]*(L-k); random.shuffle(w)
    D=2**L-3**k; sw=w[1:]+w[:1]
    bad += (2*beta(sw) != 3**w[0]*beta(w) + w[0]*D)
print("(a) identity 2*beta(shift) = 3^{w0}*beta + w0*Delta: violations in 20000 random tests:", bad)
# (b) residue distribution of beta mod p for an outlier (L=20, p=1753)
L,k,p=20,12,1753
vals={0:np.array([0],dtype=np.int64)}
for s in range(L):
    new={}
    for i,a in vals.items():
        if (L-s-1)>=(k-i): new.setdefault(i,[]).append(a)
        if i<k: new.setdefault(i+1,[]).append((a+pow(3,k-1-i,p)*pow(2,s,p))%p)
    vals={i:np.concatenate(x) for i,x in new.items()}
c=np.bincount(vals[k],minlength=p); mean=c.mean()
print(f"(b) L=20, p=1753: N/p={mean:.1f}; residue-class counts min {c.min()}, max {c.max()}, std {c.std():.1f}; class 0 -> {c[0]}")
print("    Poisson std would be", round(mean**0.5,1), "; with rotation clustering ~", round((mean*L)**0.5,1))
top=np.argsort(c)[-5:][::-1]; print("    most frequent classes:", [(int(r),int(c[r])) for r in top])
