"""Date Neo-Babylonian tablets from the people named in them (Prosobab format).

A tablet's date gets a probability for every year: an archive prior times one factor for each
person, built from that person's other tablets. Weights are learned on development archives only.
Every dated tablet is estimated with its own date hidden, as in ProsopyEstimation.
"""
import collections as C, hashlib
import numpy as np, pandas as pd
from scipy.optimize import minimize

YEARS = np.arange(-760, -279)          # negative = BCE
N = len(YEARS)
KERNELS = (3, 10)                       # Laplace widths in years
LAP = {h: np.exp(-abs(YEARS[:, None]-YEARS[None, :])/h)/(2*h) for h in KERNELS}
WIDE = np.exp(-.5*((YEARS[:, None]-YEARS[None, :])/12)**2); WIDE /= WIDE.sum(0)
ALPHA = {3: .5, 10: .5}                 # smoothing: pseudo-observations from the prior
GROUPS = ('main', 'witness', 'scribe', 'ancestor', 'king')

def group(role):
    r = str(role).lower()
    if 'king' in r: return 'king'
    if 'scribe' in r: return 'scribe'
    if 'witness' in r: return 'witness'
    if 'father' in r or 'ancestor' in r or 'patronym' in r: return 'ancestor'
    return 'main'

class Data:
    def __init__(s, df, kings=True):
        df = df[df['PID'].notna()].copy()
        df['g'] = df['Role'].map(group)
        if not kings: df = df[df['g'] != 'king']
        y = pd.to_numeric(df['Split_Julian_dates'], errors='coerce')
        s.year = {t: -int(v) for t, v in y.groupby(df['Tablet ID']).first().items() if pd.notna(v)}
        s.tabs = sorted(df['Tablet ID'].unique())
        s.archive = df.groupby('Tablet ID')['Archive'].first().fillna('-').astype(str).to_dict()
        s.people = {t: list({(p, g) for p, g in zip(x['PID'], x['g'])}) for t, x in df.groupby('Tablet ID')}
        s.docs = C.defaultdict(set)
        for t, ps in s.people.items():
            for p, _ in ps: s.docs[p].add(t)
        s.dated = [t for t in s.tabs if t in s.year]

def ix(y): return int(y-YEARS[0])

class Evidence:
    """Counts of dates per person and archive; a tablet's own date is subtracted when it is estimated."""
    def __init__(s, D, soft=None):
        s.D = D; s.hist = C.defaultdict(lambda: np.zeros(N)); s.arch = C.defaultdict(lambda: np.zeros(N)); s.all = np.zeros(N)
        for t in D.dated:
            i = ix(D.year[t]); s.all[i] += 1; s.arch[D.archive[t]][i] += 1
            for p in {p for p, _ in D.people[t]}: s.hist[p][i] += 1
    def rows(s, t):
        """One row for the prior, then one for each (group, kernel); last, how many people carry evidence."""
        D = s.D; own = np.zeros(N)
        if t in D.year: own[ix(D.year[t])] = 1
        g = WIDE@(s.all-own); g = (g+1e-3/N)/(g+1e-3/N).sum()
        a = s.arch[D.archive[t]]-own if D.archive[t] in s.arch else np.zeros(N)
        known = D.archive[t] not in ('-', '', 'nan', 'Unknown')
        prior = (WIDE@a+3*g)/(a.sum()+3) if known else g
        R = {(q, h): np.zeros(N) for q in GROUPS for h in KERNELS}; used = 0
        for p, q in D.people[t]:
            if p not in s.hist: continue
            H = s.hist[p]-own; n = H.sum()
            if n < .5: continue
            used += 1
            for h in KERNELS: R[q, h] += np.log((LAP[h]@H+ALPHA[h]*prior)/(n+ALPHA[h])/prior)
        return np.vstack([np.log(prior)]+[R[q, h] for q in GROUPS for h in KERNELS]), used

def post(X, w): L = w@X; P = np.exp(L-L.max()); return P/P.sum()

def fit(XS, ys, l2=.02):
    """Weights that maximise the probability given to the true year, pulled towards modest values."""
    X = np.stack(XS); I = np.array([ix(y) for y in ys]); m = len(I)
    w0 = np.array([1.]+[.4]*(X.shape[1]-1)); at = X[np.arange(m), :, I]
    def f(w):
        L = np.einsum('k,mkn->mn', w, X); M = L.max(1, keepdims=True); P = np.exp(L-M); Z = P.sum(1); P /= Z[:, None]
        ll = L[np.arange(m), I]-M[:, 0]-np.log(Z)
        return -ll.mean()+l2*((w-w0)**2).sum(), -(at-np.einsum('mkn,mn->mk', X, P)).mean(0)+2*l2*(w-w0)
    return minimize(f, w0, jac=True, method='L-BFGS-B', bounds=[(0, 2)]*len(w0)).x

def interval(P, level):
    """Shortest run of years holding `level` of the probability."""
    c = np.concatenate([[0], P.cumsum()]); best = (N, 0, N-1); j = 0
    for i in range(N):
        while j < N and c[j+1]-c[i] < level-1e-12: j += 1
        if j >= N: break
        if j-i < best[0]: best = (j-i, i, j)
    return YEARS[best[1]], YEARS[best[2]]

def median(P): return YEARS[min(np.searchsorted(P.cumsum(), .5), N-1)]
def locked(archive, share=40): return int(hashlib.md5(('nb-lock-1'+str(archive)).encode()).hexdigest(), 16) % 100 < share

def report(name, y, mid, lo, hi, tol=1):
    y, mid, lo, hi = map(np.asarray, (y, mid, lo, hi)); e = abs(mid-y); hit = (y >= lo-tol) & (y <= hi+tol)
    return dict(model=name, n=len(y), hit=round(100*hit.mean(), 2), median=float(np.median(e)), mean=round(e.mean(), 2),
                over20=round(100*(e > 20).mean(), 2), width=round(float((hi-lo).mean()), 2))
