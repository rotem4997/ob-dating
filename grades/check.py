"""Pools the six tests and prints how often each grade was right. Usage: python check.py"""
import csv, collections as C
n = C.Counter(); near = C.Counter(); far = C.Counter()
for r in csv.DictReader(open('with_text.csv')):
    g, e = r['grade'], int(r['error_years']); n[g] += 1; near[g] += e <= 10; far[g] += e > 25
for r in csv.DictReader(open('names_only_counts.csv')):
    g = r['grade']; n[g] += int(r['tablets']); near[g] += int(r['within_10_years']); far[g] += int(r['more_than_25_years_off'])
for g in 'ABCD': print(f'{g}  {n[g]} tablets  within 10 years {near[g]/n[g]:.0%}  more than 25 years off {far[g]/n[g]:.0%}')
print(sum(n.values()), 'tablets')
