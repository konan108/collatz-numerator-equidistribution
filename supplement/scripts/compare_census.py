"""Compares the output of c/census (separately written C census) with Experiments 8 + 12.
Usage (project root): python scripts/compare_census.py census_output.txt [LMAX] [QLO QHI]
Checks: (0) the output contains exactly one Q line for every q in [QLO, QHI] coprime to 6 (default: the range of the
Q lines found) and no other, and the number of C lines per q equals the count reported in its Q line;
(1) every q has overflow = undecided = 0; (2) for every q, the cycles of length <= LMAX coincide exactly
(minimum, L, k); (3) cycles with minimum <= min(W(q), 300) q coincide exactly, whatever their length.
Exit code 0 only if all checks pass, 1 otherwise."""
import json, sys
from collections import defaultdict
out = sys.argv[1]; LMAX = int(sys.argv[2]) if len(sys.argv) > 2 else 1000
C = defaultdict(set); Q = {}; nC = defaultdict(int); dupQ = []; dupC = []; malformed = []
for i, line in enumerate(open(out), 1):
    p = line.split()
    if not p: continue
    try:
        if p[0] == 'C':
            c = (int(p[2]), int(p[3]), int(p[4])); q = int(p[1])
            if c in C[q]: dupC.append((q, c))
            C[q].add(c); nC[q] += 1
        elif p[0] == 'Q':
            q = int(p[1])
            if q in Q: dupQ.append(q)
            Q[q] = (float(p[2]), int(p[3]), int(p[4]), int(p[5]), int(p[6]))
        else: malformed.append(i)
    except (IndexError, ValueError): malformed.append(i)
if len(sys.argv) > 4: QLO, QHI = int(sys.argv[3]), int(sys.argv[4])
elif Q: QLO, QHI = min(Q), max(Q)
else: QLO, QHI = 1, 0
expected = {q for q in range(QLO, QHI + 1) if q % 2 and q % 3}
missing = sorted(expected - set(Q)); extra = sorted(set(Q) - expected)
orphan = sorted(set(C) - set(Q))
count_mismatch = [q for q, v in Q.items() if v[4] != nC[q]]
ref = defaultdict(set)
for f in ('data/exp8_results_1_30000.json', 'data/exp8_results_30001_60000.json'):
    for z in json.load(open(f))['cycles']: ref[z['q']].add((z['min'], z['L'], z['k']))
for z in json.load(open('data/exp12_results_1_59999_L1000.json'))['cycles']: ref[z['q']].add((z['min'], z['L'], z['k']))
bad_safety = [q for q, v in Q.items() if v[2] or v[3]]
diffL = []; diffW = []; ncyc = 0
for q, (W, starts, over, und, nc) in sorted(Q.items()):
    a = {c for c in C[q] if c[1] <= LMAX}; b = {c for c in ref[q] if c[1] <= LMAX}
    if a != b: diffL.append((q, sorted(a - b)[:5], sorted(b - a)[:5]))
    w = min(W, 300) * q
    a2 = {c for c in C[q] if c[0] <= w}; b2 = {c for c in ref[q] if c[0] <= w}
    if a2 != b2: diffW.append((q, sorted(a2 - b2)[:5], sorted(b2 - a2)[:5]))
    ncyc += len(a)
print(f'q range [{QLO}, {QHI}]: expected {len(expected)} q, Q lines {len(Q)}; missing {len(missing)} {missing[:10]}; '
      f'unexpected {len(extra)} {extra[:10]}; duplicate Q lines {len(dupQ)} {dupQ[:10]}')
print(f'C lines without Q line: {len(orphan)} {orphan[:10]}; duplicate C lines: {len(dupC)} {dupC[:5]}; '
      f'q with reported != listed cycle count: {len(count_mismatch)} {count_mismatch[:10]}; malformed lines: {len(malformed)} {malformed[:10]}')
print(f'cycles of length <= {LMAX}: {ncyc}')
print(f'q with overflow or undecided starts: {len(bad_safety)} {bad_safety[:10]}')
print(f'q with a difference in cycles of length <= {LMAX}: {len(diffL)} {diffL[:5]}')
print(f'q with a difference in cycles with minimum <= min(W,300) q: {len(diffW)} {diffW[:5]}')
if Q:
    print('max window W:', max(v[0] for v in Q.values()), '  total start values:', sum(v[1] for v in Q.values()),
          '  CPU seconds:', round(sum(float(l.split()[7]) for l in open(out) if l.startswith('Q')), 1))
ok = not (missing or extra or dupQ or orphan or dupC or count_mismatch or malformed or bad_safety or diffL or diffW) and Q
print('RESULT:', 'PASS' if ok else 'FAIL')
sys.exit(0 if ok else 1)
