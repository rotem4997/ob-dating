"""Second version: safer prior, reign boundaries, relatives, shared groups and undated tablets."""
import collections as C, numpy as np, pandas as pd
import nb_model as M
from nb_model import YEARS, N, WIDE, ix, post
KER = (1.5, 5, 15); ABS = abs(YEARS[:, None]-YEARS[None, :])
LAP = {h: np.exp(-ABS/h)/np.exp(-ABS/h).sum(0) for h in KER+(8,)}
SHIFT = {k: np.exp(-.5*((YEARS[:, None]-YEARS[None, :]-k)/14)**2) for k in (-30, 30)}   # a parent about 30 years earlier or later
for k in SHIFT: SHIFT[k] /= SHIFT[k].sum(0)+1e-9
GR = ('main', 'witness', 'scribe')
NAMES = ['prior', 'archive']+[f'{g}{h}' for g in GR for h in KER]+['king_box', 'king5', 'sibling', 'child', 'parent', 'shared', 'soft', 'soft_shared']
BASE = np.array([1, .3]+[.35]*9+[.5, .2, .1, .1, .1, .2, .2, .1])
def clean(x): x = str(x); return x if x not in ('-', 'nan', '') and '[' not in x and '.' not in x else None

class Data2(M.Data):
    def __init__(s, df, kings=True):
        super().__init__(df, kings); s.has_kings = kings
        u = df.drop_duplicates('PID'); s.sib, s.kid, s.par = C.defaultdict(set), C.defaultdict(set), C.defaultdict(set)
        by, name = C.defaultdict(set), {}
        for p, n, f, h in zip(u['PID'], u['ind.Name'], u['ind.Patronym'], u['ind.Family name']):
            n, f, h = clean(n), clean(f), clean(h); name[p] = (n, f, h)
            if f and h: by['c', f, h].add(p)
            if n and h: by['s', n, h].add(p)
        for p, (n, f, h) in name.items():
            if f and h:
                q = by['c', f, h]-{p}
                if len(q) <= 12: s.sib[p] = q
                q = by['s', f, h]-{p}
                if len(q) <= 5: s.par[p] = q
            if n and h:
                q = by['c', n, h]-{p}
                if len(q) <= 12: s.kid[p] = q

class Ev2:
    def __init__(s, D, hide=()):
        """`hide`: tablets whose dates are treated as unknown throughout."""
        s.D = D; s.y = {t: D.year[t] for t in D.dated if t not in hide}
        s.hist = C.defaultdict(lambda: np.zeros(N)); s.arch = C.defaultdict(lambda: np.zeros(N)); s.all = np.zeros(N); s.soft = {}; s.shist = {}
        for t, y in s.y.items():
            i = ix(y); s.all[i] += 1; s.arch[D.archive[t]][i] += 1
            for p in {p for p, _ in D.people[t]}: s.hist[p][i] += 1
    def add_soft(s, P):
        """P: probabilities per year for undated tablets, each estimated from dated tablets only."""
        s.soft = P; s.shist = C.defaultdict(lambda: np.zeros(N))
        for t, v in P.items():
            for p in {p for p, _ in s.D.people[t]}: s.shist[p] += v
    def rows(s, t):
        D = s.D; own = np.zeros(N)
        if t in s.y: own[ix(s.y[t])] = 1
        g = WIDE@(s.all-own)+.02; g /= g.sum(); A = D.archive[t]; known = A not in ('-', '', 'nan') and 'Unknown' not in A
        a = s.arch[A]-own if known and A in s.arch else np.zeros(N)
        pr = (WIDE@a+5*g)/(a.sum()+5); out = {k: np.zeros(N) for k in NAMES}; out['prior'] = np.log(pr); out['archive'] = np.log(pr/g)
        lr = lambda K, H, al: np.log((K@H+al*pr)/(H.sum()+al)/pr)
        used = 0; people = {}
        for p, q in sorted(D.people[t]): people[p] = q if q != 'ancestor' else 'main'
        near = C.Counter(); snear = C.Counter()
        for p, q in people.items():
            H = s.hist[p]-own if p in s.hist else np.zeros(N); n = H.sum()
            if q == 'king':
                if n > .5:
                    i = np.flatnonzero(H > .5); box = np.zeros(N); box[max(0, i[0]-1):i[-1]+2] = 1; box /= box.sum()
                    out['king_box'] += np.log((n*box+.3*pr)/(n+.3)/pr); out['king5'] += lr(LAP[5], H, .5); used += 1
                continue
            if n > .5:
                used += 1
                for h in KER: out[f'{q}{h}'] += lr(LAP[h], H, .5)
            if s.shist and p in s.shist:
                S = s.shist[p]-(s.soft[t] if t in s.soft else 0); S = np.maximum(S, 0)
                if S.sum() > .5: out['soft'] += lr(LAP[5], S, 1)
            for key, rel, K in (('sibling', D.sib, LAP[15]), ('child', D.kid, SHIFT[-30]), ('parent', D.par, SHIFT[30])):
                R = sum((s.hist[r] for r in rel.get(p, ()) if r in s.hist and r not in people), np.zeros(N))-0
                if R.sum() > .5: out[key] += lr(K, np.minimum(R, 3), 1)
            Q = D.docs[p]
            if len(Q) <= 200:
                for u in Q:
                    if u == t: continue
                    v = 1/np.log(2+len(Q))
                    if u in s.y: near[u] += v
                    elif u in s.soft: snear[u] += v
        if near:
            H = np.zeros(N)
            for u, v in sorted(near.items()): H[ix(s.y[u])] += v**3
            out['shared'] = lr(LAP[1.5], H, .3)
        if snear: out['soft_shared'] = lr(LAP[5], sum(v**3*s.soft[u] for u, v in snear.items()), .3)
        return np.array([out[k] for k in NAMES]), used

def fit(XS, ys, l2=.01): 
    from scipy.optimize import minimize
    X = np.stack(XS); I = np.array([ix(y) for y in ys]); r = np.arange(len(I)); at = X[r, :, I]
    def f(w):
        L = np.einsum('k,mkn->mn', w, X); m = L.max(1, keepdims=True); P = np.exp(L-m); Z = P.sum(1); P /= Z[:, None]
        return -(L[r, I]-m[:, 0]-np.log(Z)).mean()+l2*((w-BASE)**2).sum(), -(at-np.einsum('mkn,mn->mk', X, P)).mean(0)+2*l2*(w-BASE)
    return minimize(f, BASE, jac=True, method='L-BFGS-B', bounds=[(0, 2)]*len(BASE)).x
