"""EXPERIMENT 11 -- model prediction vs census: expected number of T_q-cycles per (L,k) is
Prim(L,k)*phi(q)/Delta for q | Delta=2^L-3^k (no free parameter). Usage: python scripts/exp11_model_prediction.py QMIN QMAX
Needs data/exp8_results_1_30000.json, data/exp8_results_30001_60000.json and data/exp12_results_1_59999_L1000.json
(the cycles beyond the 300q window found by Experiment 12 are added, so the census is complete for L <= 1000).
Run from the project root."""
import json, math, sys, numpy as np
from math import comb, gcd
from collections import defaultdict
from mpmath import mp, mpf
mp.dps=50
d=json.load(open('data/exp8_results_1_30000.json'))
import sys
lo,hi=int(sys.argv[1]),int(sys.argv[2])
d2=json.load(open('data/exp8_results_30001_60000.json'))
d3=[z for z in json.load(open('data/exp12_results_1_59999_L1000.json'))['cycles'] if z['min']>300*z['q']]
cyc=[z for z in d['cycles']+d2['cycles']+d3 if lo<=z['q']<=hi]; Q=[q for q in range(lo,hi+1) if gcd(q,6)==1]
keys=[(z['q'],z['min']) for z in cyc]
if len(keys)!=len(set(keys)): sys.exit('duplicate cycles (q, min) in the combined census -- abort')
print('cycles from Exp 8:',len(cyc)-sum(1 for z in d3 if lo<=z['q']<=hi),' added from Exp 12 (min > 300q):',sum(1 for z in d3 if lo<=z['q']<=hi))
nc=sum(1 for z in cyc if gcd(z['min'],z['q'])>1)
bad=sum(1 for z in cyc if (pow(2,z['L'],z['q'])-pow(3,z['k'],z['q']))%z['q']!=0)
print('cycles',len(cyc),'non-coprime min',nc,'q not dividing Delta',bad)
LM=400
def mob(n):
    r=1;p=2
    while p*p<=n:
        if n%p==0:
            n//=p
            if n%p==0: return 0
            r=-r
        p+=1
    if n>1: r=-r
    return r
def prim(L,k):
    g=gcd(L,k); s=0
    for m in range(1,g+1):
        if g%m==0: s+=mob(m)*comb(L//m,k//m)
    return s//L
def phi(n):
    r=n;p=2;m=n
    while p*p<=m:
        if m%p==0:
            while m%p==0: m//=p
            r-=r//p
        p+=1
    if m>1: r-=r//m
    return r
S=np.zeros((LM+1,LM+1))
for q in Q:
    a=np.ones(LM+1,dtype=np.int64); b=np.ones(LM+1,dtype=np.int64)
    for i in range(1,LM+1):
        a[i]=a[i-1]*2%q; b[i]=b[i-1]*3%q
    S+= (a[:,None]==b[None,:])*phi(q)
pred={}; 
for L in range(1,LM+1):
    for k in range(1,L):
        D=2**L-3**k
        if D<=0: break
        if S[L,k]==0: continue
        pred[(L,k)]=float(mpf(prim(L,k))*mpf(S[L,k])/mpf(D))
obs=defaultdict(int)
for z in cyc:
    if z['L']<=LM and gcd(z['min'],z['q'])==1: obs[(z['L'],z['k'])]+=1
def Bf(L,k): return float(1/(mpf(2)**(mpf(L)/k)-3))
def ismain(L,k): return 3**k<2**L<3**(k+1)
def report(name,sel):
    P=sum(v for p,v in pred.items() if sel(*p)); O=sum(v for p,v in obs.items() if sel(*p))
    print(f'{name:45s} pred {P:10.1f} obs {O:7d} ratio {O/P if P else float("nan"):.3f}  z={(O-P)/math.sqrt(P) if P else 0:+.1f}')
report('all pairs L<=400',lambda L,k:True)
report('all, Belaga window <= 300q',lambda L,k:Bf(L,k)<=300)
report('main',lambda L,k:ismain(L,k))
report('main, Belaga window <= 300q',lambda L,k:ismain(L,k) and Bf(L,k)<=300)
report('main, window > 300q (found by Exp 12)',lambda L,k:ismain(L,k) and Bf(L,k)>300)
for lo,hi in ((1,20),(21,40),(41,60),(61,80),(81,100),(101,130),(131,160),(161,200),(201,250),(251,400)):
    report(f'main, window <= 300q, L {lo}-{hi}',lambda L,k:ismain(L,k) and Bf(L,k)<=300 and lo<=L<=hi)
for lo,hi in ((0.0,0.45),(0.45,0.5),(0.5,0.55),(0.55,0.6),(0.6,0.62),(0.62,0.631)):
    report(f'window <= 300q, k/L in [{lo},{hi})',lambda L,k:Bf(L,k)<=300 and lo<=k/L<hi)
json.dump({'pred':{f'{L},{k}':v for (L,k),v in pred.items()},'obs':{f'{L},{k}':v for (L,k),v in obs.items()}},open('data/exp11_pred_obs_'+sys.argv[1]+'_'+sys.argv[2]+'.json','w'))
