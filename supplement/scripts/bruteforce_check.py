import numpy as np
def all_betas_mod(L,k,m):
    # direct enumeration of beta = sum 3^{k-1-i} 2^{sigma_i} mod m, built left->right over positions
    vals={0:np.array([0],dtype=np.int64)}
    for s in range(L):
        new={}
        for i,a in vals.items():
            if (L-s-1)>=(k-i): new.setdefault(i,[]).append(a)
            if i<k: new.setdefault(i+1,[]).append((a+pow(3,k-1-i,m)*pow(2,s,m))%m)
        vals={i:np.concatenate(x) for i,x in new.items()}
    return vals[k]
for L,k,d,claimed in [(20,12,1753,250),(26,16,14753,1599),(28,17,332447,28),(32,20,24917,16008)]:
    b=all_betas_mod(L,k,d); print(f"L={L} d={d}: brute-force count={(b==0).sum()}  meet-in-middle={claimed}  N={len(b)}")
