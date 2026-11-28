import json, math, glob
data = sum((json.load(open(f)) for f in sorted(glob.glob("stress_*.json"))), [])
data.sort(key=lambda r: r["L"])
# 1) large-expectation regime: count/expected
big = [(r["L"], d["d"], d["count"], d["expected"]) for r in data for d in r["divisors"] if d["expected"] >= 20]
rat = [c/e for _,_,c,e in big]
print(f"(1) divisors with N/d >= 20: {len(big)}; count/expected: min {min(rat):.3f}  median {sorted(rat)[len(rat)//2]:.3f}  max {max(rat):.3f}")
worst = sorted(big, key=lambda x: abs(math.log((x[2]+0.5)/x[3])))[-12:]
for L,d,c,e in worst: print(f"     L={L} d={d} count={c} expected={e:.1f} ratio={c/e:.3f}")
# 2) small-expectation regime: Poisson hit probability vs observed
bins = [(0,0.1),(0.1,0.5),(0.5,1),(1,3),(3,20)]
print("(2) hit rate in small-expectation regime (Poisson prediction 1-exp(-lambda)):")
for lo,hi in bins:
    sel = [(d["count"]>0, d["expected"]) for r in data for d in r["divisors"] if lo <= d["expected"] < hi]
    if not sel: continue
    obs = sum(h for h,_ in sel); pred = sum(1-math.exp(-e) for _,e in sel)
    print(f"     N/d in [{lo},{hi}): {len(sel):4} divisors, observed hits {obs:4}, predicted {pred:7.1f}")
# 3) full divisibility (d = Delta): this is the cycle condition
lam = sum(r["N"]/r["Delta"] for r in data)
print(f"(3) d = Delta (cycle condition): total expected under random model {lam:.2f}, observed {sum(r['divisors'][-1]['count'] for r in data)}")
# 4) margin
print("(4) max over L>=20 of  log(maxgcd)/log(Delta) - log(N)/log(Delta):",
      f"{max(r['ratio_logDelta']-r['logN_over_logDelta'] for r in data if r['L']>=20):+.3f}")
# 5) orbit model: hits come in rotation classes of size ~L -> P(hit) = 1-exp(-N/(L d))
print("(5) small-expectation regime, naive Poisson vs rotation-orbit model:")
for lo,hi in [(0,0.5),(0.5,3),(3,20),(20,200)]:
    sel=[(d["count"]>0, d["expected"], r["L"]) for r in data for d in r["divisors"] if lo<=d["expected"]<hi]
    if not sel: continue
    obs=sum(h for h,_,_ in sel); naive=sum(1-math.exp(-e) for _,e,_ in sel); orb=sum(1-math.exp(-e/L) for _,e,L in sel)
    print(f"     N/d in [{lo},{hi}): {len(sel):3} divisors | observed {obs:3} | naive {naive:6.1f} | orbit model {orb:6.1f}")
lam=sum(r["N"]/(r["L"]*r["Delta"]) for r in data)
print(f"(6) cycle condition d=Delta under orbit model: expected {lam:.2f} rotation classes in total (observed 0)")
