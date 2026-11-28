"""Experiment 5 (k away from floor(L*gamma), incl. k > L*gamma with Delta<0): primitive g* vs N_prim.
Writes data/exp5_primitive.json and prints summary."""
import json, math, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from primitive import count_all, n_primitive
from sympy import divisors as sd, mobius
def prim(L,k,d,c):
    D=abs(2**L-3**k); tot=c
    for m in sd(math.gcd(L,k)):
        if m==1 or mobius(m)==0: continue
        Lp,kp=L//m,k//m; quo=D//abs(2**Lp-3**kp)
        tot+=int(mobius(m))*count_all(Lp,kp,d//math.gcd(d,quo))
    return tot
raw=json.load(open(os.path.join(ROOT,"data/exp5_results.json")))
out=[]
for key,r in sorted(raw.items(), key=lambda t:(int(t[1]["L"]),-int(t[1]["k"]))):
    L,k=r["L"],r["k"]; D=abs(int(r["Delta"])); Np=n_primitive(L,k)
    g=1; 
    for d,v in r["divisors"].items():
        d=int(d); cp=prim(L,k,d,v["count"])
        assert cp>=0 and cp%L==0,(L,k,d,cp)
        if cp>0: g=max(g,d)
    k0=int(L*math.log(2)/math.log(3))
    out.append({"L":L,"k":k,"dk":k-k0,"Delta":D,"N_prim":Np,"g_prim":g,"log_g_over_N":math.log(g)-math.log(Np),"log_Delta_over_N":math.log(D)-math.log(Np)})
json.dump(out,open(os.path.join(ROOT,"data/exp5_primitive.json"),"w"),indent=1)
import collections
by=collections.defaultdict(list)
for o in out: by[o["dk"]].append(o)
print("dk  n   max(log g*/N_prim)  mean   #(g*>N_prim)   mean log(Delta/N)")
for dk in sorted(by):
    v=by[dk]; x=[o["log_g_over_N"] for o in v]
    print(f"{dk:3} {len(v):3} {max(x):+8.2f} {sum(x)/len(x):+8.2f} {sum(t>0 for t in x):4}   {sum(o['log_Delta_over_N'] for o in v)/len(v):+.2f}")
print("overall max",max(o["log_g_over_N"] for o in out), "n",len(out))
for o in sorted(out,key=lambda o:-o["log_g_over_N"])[:6]: print(o)
