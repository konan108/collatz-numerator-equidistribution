"""Compares the minima of all cycles of T_q, q < 20000 (Experiments 8 and 12), with Morley's OEIS A226607
(b-file data/external/b226607.txt, downloaded October 2026).  Usage (project root): python scripts/compare_oeis_a226607.py"""
import json
from collections import defaultdict
c = json.load(open('data/exp8_results_1_30000.json'))['cycles']
n = [z for z in json.load(open('data/exp12_results_1_59999_L1000.json'))['cycles'] if z['min'] > 300 * z['q']]
by = defaultdict(list)
for z in c + n:
    if z['q'] <= 19999: by[z['q']].append(z['min'])
ours = [m for q in range(1, 20000) if q % 2 and q % 3 for m in sorted(by[q])]
oe = [int(l.split()[1]) for l in open('data/external/b226607.txt') if l.strip() and not l.startswith('#')]
import sys
print(len(ours), len(oe), 'identical' if ours == oe else 'DIFFERENT')
sys.exit(0 if ours == oe else 1)
