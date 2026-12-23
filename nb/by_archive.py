"""Hits per archive, from the file that locked_test.py writes. Done after the test was opened.
Usage: python by_archive.py locked.csv"""
import csv, sys, collections as C
groups = C.defaultdict(list)
for r in csv.DictReader(open(sys.argv[1], encoding='utf8')):
    y, lo, hi, tlo, thi = (float(r[k]) for k in ('y', 'lo', 'hi', 'tlo', 'thi'))
    groups[r['archive']].append((lo-1 <= y <= hi+1, tlo-1 <= y <= thi+1))
more = same = 0
for name, v in sorted(groups.items(), key=lambda x: -len(x[1])):
    ours, theirs = sum(a for a, _ in v), sum(b for _, b in v)
    more += ours > theirs; same += ours == theirs
    print(f'{name:32s} {len(v):5d} tablets  ours {ours/len(v):.1%}  ProsopyEstimation {theirs/len(v):.1%}')
print(f'{len(groups)} archives: ours holds more often in {more}, equally often in {same}')
