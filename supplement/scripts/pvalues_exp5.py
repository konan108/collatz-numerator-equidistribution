"""Rotation-class Poisson model: p-value of observed g* for each (L,k) of Exp. 5.
P(max g >= g_obs) <= sum_{d | Delta, d >= g_obs} (N_prim/L)/d  (union bound over divisors)."""
import json, os, math
from sympy import divisors
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
out=json.load(open(os.path.join(ROOT,"data/exp5_primitive.json")))
ps=[]
for o in out:
    D=o["Delta"]; cl=o["N_prim"]/o["L"]
    # coprime to 6 automatically
    e=sum(cl/d for d in divisors(D) if d>=o["g_prim"])
    ps.append((min(1.0,e),o["L"],o["k"],o["dk"]))
ps.sort()
print("smallest p:",[(round(p,3),L,k) for p,L,k,_ in ps[:6]])
print("n(p<0.05)=",sum(p<0.05 for p,*_ in ps),"of",len(ps),"(expected ~", round(0.05*len(ps),1),")")
print("n(p<0.01)=",sum(p<0.01 for p,*_ in ps))
print("median p:",ps[len(ps)//2][0])
