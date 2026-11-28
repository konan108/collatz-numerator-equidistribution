"""EXPERIMENT 15 -- necessary separation condition for integer cycles: two elements of an integer cycle whose next m
parities agree differ by a nonzero multiple of 2^m.  Proportion of random parity vectors (k = L/2) whose rational cycle
q*x_j satisfies this (and min >= 1), for u = L/sqrt(q).  Usage: python scripts/exp15_separation.py"""
import math, numpy as np, sys
rng=np.random.default_rng(5)
def passes(w,q,MMAX=44):
    L=len(w); k=int(w.sum())
    z=0.0
    for b in w: z=(3*z+1)/2 if b else z/2
    x=z/(1-math.exp(k*math.log(3)-L*math.log(2)))
    xs=np.empty(L)
    for i,b in enumerate(w):
        xs[i]=x; x=(3*x+1)/2 if b else x/2
    y=xs*q
    if y.min()<1-1e-9: return 0,False
    ww=np.concatenate([w,w]).astype(np.int64)
    key=np.zeros(L,dtype=np.int64)
    for m in range(0,MMAX+1):
        if m>0: key=key*2+ww[m-1:m-1+L]
        o=np.lexsort((y,key)); ks=key[o]; ys=y[o]
        same=ks[1:]==ks[:-1]
        if not same.any(): break
        if (np.diff(ys)[same] < 2.0**m*(1-1e-9)).any(): return m,False
    return -1,True
def run(q,u,NS,kap=0.5):
    L=int(round(u*math.sqrt(q))); k=int(round(kap*L)); ok=0; fm=[]
    for _ in range(NS):
        w=np.zeros(L,dtype=bool); w[rng.choice(L,k,replace=False)]=True
        m,p=passes(w,q); ok+=p
        if not p: fm.append(m)
    return L,ok/NS,(np.mean(fm) if fm else float('nan'))
for kap in (0.5,):
    for q in (5000,40000):
        for u in (0.5,1,2,4,7,10):
            NS=600 if u<=2 else 300
            L,p,fm=run(q,u,NS,kap); print(f'kappa {kap} q {q} u {u}: L={L}  P(separated)={p:.3f}  mean failing depth m={fm:.1f}',flush=True)
