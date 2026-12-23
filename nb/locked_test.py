"""One run on the locked archives. Everything here was fixed on the development archives first.
Weights: fitted on development archives. Range level: the highest one whose average range on
development archives is no wider than ProsopyEstimation's.
Usage: python locked_test.py preprocessed_whole_data.csv 1|0   (1 with kings, 0 without; run reproduce.py first)"""
import sys, json, collections as C, numpy as np, pandas as pd, load, nb_model as M, nb2, hashlib, multiprocessing as mp
kings = sys.argv[2] == '1'; tag = '' if kings else '_nokings'
d = load.load(sys.argv[1])
T = pd.read_csv(f'theirs_17{tag}.csv').dropna(subset=['lo']).set_index('Tablet ID')
D = nb2.Data2(d, kings); E = nb2.Ev2(D)
def rows(t): return E.rows(t)[0]
ts = [t for t in D.dated if t in T.index]; dev = [t for t in ts if not M.locked(D.archive[t])]; te = [t for t in ts if M.locked(D.archive[t])]
with mp.get_context('fork').Pool(2) as p: R = dict(zip(ts, p.map(rows, ts, chunksize=20)))
fold = lambda a: int(hashlib.md5(('f'+str(a)).encode()).hexdigest(), 16) % 10
CV = {}
for k in range(10):
    b = [t for t in dev if fold(D.archive[t]) == k]; a = [t for t in dev if fold(D.archive[t]) != k]
    if b: w = nb2.fit([R[t] for t in a], [D.year[t] for t in a]); CV.update({t: M.post(R[t], w) for t in b})
wd = lambda lv: np.mean([np.subtract(*M.interval(CV[t], lv)[::-1]) for t in dev]); target = (T.loc[dev].hi-T.loc[dev].lo).mean()
level = max(l for l in np.arange(.5, .96, .01) if wd(l) <= target)
w = nb2.fit([R[t] for t in dev], [D.year[t] for t in dev]); P = {t: M.post(R[t], w) for t in te}
rec = pd.DataFrame([dict(tablet=t, archive=D.archive[t], y=D.year[t], mid=M.median(P[t]), **dict(zip(('lo', 'hi'), M.interval(P[t], level))), tlo=T.lo[t], thi=T.hi[t]) for t in te])
def copies(t):
    c = C.Counter(u for p in {p for p, _ in D.people[t]} if len(D.docs[p]) <= 400 for u in D.docs[p] if u != t); n = lambda u: len({p for p, _ in D.people[u]})
    return any(k >= 4 and k >= .7*min(n(t), n(u)) for u, k in c.items())
rec['is_copy'] = [copies(t) for t in te]
def both(x, name):
    print(f'-- {name}: {len(x)} tablets, {x.archive.nunique()} archives'); 
    for a in (M.report('theirs', x.y, (x.tlo+x.thi)/2, x.tlo, x.thi), M.report('ours', x.y, x.mid, x.lo, x.hi)): print('  ', {k: (float(v) if k != 'model' else v) for k, v in a.items()})
print('KINGS', kings, 'level', round(level, 2)); both(rec, 'LOCKED'); both(rec[rec.archive != 'Egibi Nūr-Sîn'], 'without Egibi'); both(rec[~rec.is_copy], 'without likely copies')
h1 = ((rec.y >= rec.lo-1) & (rec.y <= rec.hi+1)).astype(float); h0 = ((rec.y >= rec.tlo-1) & (rec.y <= rec.thi+1)).astype(float); e1 = (rec.mid-rec.y).abs(); e0 = ((rec.tlo+rec.thi)/2-rec.y).abs()
print('exact hit, no tolerance', ((rec.y >= rec.tlo) & (rec.y <= rec.thi)).mean().round(3), ((rec.y >= rec.lo) & (rec.y <= rec.hi)).mean().round(3))
r = np.random.default_rng(0); g = [x.to_numpy() for x in rec.groupby('archive').groups.values()]
for nm, dd in (('hit gain', h1-h0), ('mean error gain', e0-e1)):
    dd = dd.to_numpy(); A = [dd[r.integers(0, len(dd), len(dd))].mean() for _ in range(4000)]; B = [np.concatenate([dd[g[i]] for i in r.integers(0, len(g), len(g))]).mean() for _ in range(4000)]
    print(nm, dd.mean().round(3), 'by tablet', np.percentile(A, [2.5, 97.5]).round(3), 'by archive', np.percentile(B, [2.5, 97.5]).round(3))
rec.to_csv(f'locked{tag}.csv', index=False); json.dump(dict(level=float(level), weights=dict(zip(nb2.NAMES, map(float, w)))), open(f'frozen{tag}.json', 'w'), indent=1)
