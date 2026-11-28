import json, math, sys
from sympy import divisors, mobius
R=json.load(open(sys.argv[1] if len(sys.argv)>1 else 'exp7_results.json')); C=R['cycles']; QM=max(R['done_q'])
G=math.log(2)/math.log(3)
def nprim(L,k): return sum(int(mobius(m))*math.comb(L//m,k//m) for m in divisors(math.gcd(L,k)))
def small_divs(D,QM): return [q for q in range(5,QM+1) if q%2 and q%3 and D%q==0]
bands=[(20,40),(40,60),(60,80),(80,100),(100,130),(130,170),(170,250),(250,400)]
print(f"main series k=floor(L*gamma), q <= {QM}:  predicted (rotation-class model) vs observed number of (cycle, q) incidences")
for a,b in bands:
    pred=0.0; obs=0; pred_pos=0.0; obs_pos=0
    for L in range(a,b):
        k=int(L*G); D=2**L-3**k; Np=nprim(L,k); lnN=math.log(math.comb(L,k))
        for q in small_divs(D,QM):
            e=Np*q/(L*D); pred+=e
            o=sum(1 for c in C if c['L']==L and c['k']==k and q%c['q']==0); obs+=o
            if math.log(D)-math.log(q)-lnN>0: pred_pos+=e; obs_pos+=o
    print(f"  L in [{a:3},{b:3}): predicted {pred:8.2f}  observed {obs:4}   | with g > N: predicted {pred_pos:6.3f}  observed {obs_pos}")
