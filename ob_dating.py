#!/usr/bin/env python3
"""Estimate dates for undated Old Babylonian contracts from the people named in them.

Input:  ob.ndjson, saved from cdli.earth by download.js.
Output: results/evaluation.json, results/estimates_raw.csv
Usage:  python ob_dating.py ob.ndjson
"""
import argparse, collections as C, csv, json, math, os, random, re
import numpy as np

# Middle Chronology, first regnal year (negative = BCE)
FIRST = {'Sumu-abum': -1894, 'Sumu-la-El': -1880, 'Sumu-la-el': -1880, 'Sabium': -1844, 'Apil-Sin': -1830,
         'Sin-muballit': -1812, 'Hammurapi': -1792, 'Samsu-iluna': -1749, 'Abi-ešuḫ': -1711, 'Abi-ešuh': -1711,
         'Ammi-ditana': -1683, 'Ammi-saduqa': -1646, 'Samsu-ditana': -1625, 'Rim-Sin': -1822, 'Warad-Sin': -1834}
LENGTH = {'Hammurapi': 43, 'Samsu-iluna': 38, 'Abi-ešuḫ': 28, 'Ammi-ditana': 37, 'Ammi-saduqa': 21, 'Rim-Sin': 60}
KINGS = re.compile(r'ha-(am-)?mu-ra-(pi2|bi)|sa-am-su2?-i-lu-na|a-bi-e-szu-uh|am-mi-di-ta-na|am-mi-s,a-du-qa|sa-am-su2?-di-ta-na')
MARK = {'igi', 'dumu', 'dumu-munus', 'ki', 'giri3', 'kiszib3', 'ARAD', '{disz}'}
NOT_NAMES = {'a-na-ku', 'a-na-ku-u2', 'szu-u2', 'at-ta', 'at-ta-a', 'at-ta-ma', 'szi-i', 'e2-dub-ba-a', 'e2-dub-ba', 'be-li2',
             'be-li', 'a-bi', 'um-ma-mi', 'szu-nu', 'at-tu-nu', 'dam-gar3'}
BROKEN = re.compile(r"\[|\]|\bx\b|\.\.\.|\(|\)|/|\||[A-Z]{2}")
PAIR_BROKEN = re.compile(r'\[|\]|\bx\b|\.\.\.')
LINE = re.compile(r"\d+'?\.")
YEARS = np.arange(-1900, -1590)
# Fixed on a 40% development split of the exactly dated tablets
H, A_NAME, A_PAIR, TEMPER = 4, 2, .5, .7

def load(path):
    """Read the records saved by download.js."""
    T, K = {}, {}
    with open(path, encoding='utf-8') as f:
        for l in f:
            if not l.strip(): continue
            x = json.loads(l); p = str(x['id']).zfill(6); d = x.get('dates_referenced'); pv = x.get('provenience')
            pub = [y.get('publication', {}).get('designation', '')+' '+str(y.get('exact_reference') or '')
                   for y in x.get('publications') or [] if y.get('publication_type') == 'primary']
            K[p] = dict(primary_publication=(pub or [x.get('designation') or ''])[0].strip(), museum_no=x.get('museum_no') or '',
                        provenience=(pv.get('provenience') if isinstance(pv, dict) else '') or '', dates_referenced=d if isinstance(d, str) else '')
            L = [z.strip() for z in ((x.get('inscription') or {}).get('atf') or '').split('\n') if z.strip()]
            if any(LINE.match(z) for z in L): T[p] = L
    return T, K

def clean(w): return re.sub(r'[#!?\*<>]', '', w).replace('_', '')
def tokens(l): return re.sub(r'\(\$.*?\$\)', '', re.sub(r"^\d+'?\.[a-z]?\s*", '', l)).split()

def names(lines):
    out = []
    for l in lines:
        if not LINE.match(l): continue
        w = tokens(l)
        for i, t in enumerate(w):
            c = clean(t); prev = re.sub(r'[\[\]]', '', clean(w[i-1])) if i else ''; n = None
            if c.startswith('{disz}') and len(c) > 6: n = t.replace('{disz}', '', 1)
            elif prev in MARK or prev.endswith('}igi'): n = t
            elif prev == 'um-ma': n = re.sub(r'-ma([#!?]*)$', '', t)
            if n and '-' in clean(n): out.append(clean(n))
    return out

def norm(s):
    s = re.sub(r'[#!?_<>\*]', '', s).replace('{disz}', '')
    return re.sub(r'(^|-)sin(?=-|$)', r'\1{d}suen', s)

def pairs(lines):
    for l in lines:
        if not LINE.match(l): continue
        w = [x for x in (norm(x) for x in re.sub(r"^\d+'?\.", '', l).split()) if x and x not in '[]']
        for i, x in enumerate(w):
            if x.strip('[]') in ('dumu', 'dumu-munus') and 0 < i < len(w)-1:
                a, b = w[i-1], w[i+1]
                if '-' in a and '-' in b and not PAIR_BROKEN.search(a+' '+b) and not KINGS.search(a+' '+b): yield a, b

def features(lines):
    s = {('n', n) for n in set(names(lines)) if not BROKEN.search(n) and n not in NOT_NAMES and not KINGS.search(n)}
    return s | {('p', a, b) for a, b in pairs(lines)}

def king(K, p):
    m = re.match(r'([^.;]+)\.(\d\d)?', K[p]['dates_referenced'].strip())
    return (m.group(1), m.group(2)) if m else (None, None)
def year(K, p):
    k, y = king(K, p)
    return FIRST[k]+int(y)-1 if k in FIRST and y and y != '00' and int(y) <= LENGTH.get(k, 60) else None
def series(K, p):
    """Publication a tablet appeared in, without the text number."""
    s = K[p]['primary_publication'] or K[p]['museum_no']
    return re.sub(r'\s*[,(]?\s*(p?pl?\.|p\.|no\.|\d).*', '', s).strip() or s
def city(K, p): return K[p]['provenience'].split(' (')[0].split('-')[0]
def is_witnessed(lines):
    return sum(1 for l in lines if LINE.match(l) and re.search(r'(^|[\s_\[#])igi[\]_#]* ', re.sub(r"^\S+ ", '', l))) >= 2

def smooth(ys, h=15):
    g = np.full(len(YEARS), 1e-4)
    for y in ys: g += np.exp(-.5*((YEARS-y)/h)**2)
    return g/g.sum()

class Dater:
    def __init__(s, T, K):
        s.T, s.K = T, K; s.Y = {p: year(K, p) for p in T}; s.F = {p: features(T[p]) for p in T}
        s.dated = sorted(p for p in T if s.Y[p] is not None)
        s.idx, s.bycity, s.byseries = C.defaultdict(list), C.defaultdict(list), C.defaultdict(set)
        for p in s.dated:
            s.bycity[city(K, p)].append(p); s.byseries[series(K, p)].add(p)
            for f in s.F[p]: s.idx[f].append(p)
        s.kern = {d: np.exp(-abs(YEARS-d)/H)/(2*H) for d in YEARS}; s.all = smooth([s.Y[p] for p in s.dated])
    def copies(s, p):
        """Copies of the same contract: never used as evidence."""
        c = C.Counter(q for f in s.F[p] for q in s.idx[f] if q != p)
        return {q for q, k in c.items() if k >= 4 and k >= .7*min(len(s.F[p]), len(s.F[q]))}
    def predict(s, p, hide_series=False):
        ex = {p} | s.copies(p) | (s.byseries[series(s.K, p)] if hide_series else set()); c0 = city(s.K, p)
        loc = [s.Y[q] for q in s.bycity[c0] if q not in ex] if c0 not in ('', 'uncertain') else []
        g = smooth(loc) if len(loc) >= 5 else s.all
        L, used = np.zeros(len(YEARS)), []
        for f in sorted(s.F[p]):
            qs = [q for q in s.idx[f] if q not in ex and city(s.K, q) == c0]
            if not qs: continue
            a = A_NAME if f[0] == 'n' else A_PAIR
            L += np.log((sum(s.kern[s.Y[q]] for q in qs)+a*g)/(len(qs)+a)/g); used.append((f, qs))
        L = TEMPER*L+np.log(g); P = np.exp(L-L.max()); c = (P/P.sum()).cumsum()
        z = lambda v, q: int(YEARS[np.searchsorted(v, q)])
        return z(c, .5), z(c, .1), z(c, .9), used, z(g.cumsum(), .5)

def wbin(w): return 0 if w <= 12 else 1 if w <= 25 else 2 if w <= 50 else 3
def widen(E):
    E = np.sort(E); return max(0, int(E[min(int(np.ceil((len(E)+1)*.8))-1, len(E)-1)]))
def quantiles(R): return {i: widen([max(r[2]-r[0], r[0]-r[3]) for r in R if wbin(r[3]-r[2]) == i]) for i in range(4)}

def evaluate(D, tablets, hide_series):
    R = []
    for p in tablets:
        m, lo, hi, u, b = D.predict(p, hide_series)
        if u: R.append((D.Y[p], m, lo, hi, b, series(D.K, p)))
    e = np.array([abs(r[0]-r[1]) for r in R]); eb = np.array([abs(r[0]-r[4]) for r in R])
    return R, dict(tablets=len(R), median_error=float(np.median(e)), mean_error=round(float(e.mean()), 1), within_5=round(float((e <= 5).mean()), 3),
        within_15=round(float((e <= 15).mean()), 3), over_40=round(float((e > 40).mean()), 3), baseline_median_error=float(np.median(eb)), baseline_mean_error=round(float(eb.mean()), 1))

def coverage(R):
    """Calibrate on half of the publications, measure on the other half, 200 times."""
    G, rg, cov, wid = sorted({r[5] for r in R}), random.Random(0), C.defaultdict(list), C.defaultdict(list)
    for _ in range(200):
        rg.shuffle(G); h = set(G[:len(G)//2]); q = quantiles([r for r in R if r[5] in h])
        for r in R:
            if r[5] in h: continue
            i = wbin(r[3]-r[2]); lo, hi = r[2]-q[i], r[3]+q[i]; w = '<=50' if hi-lo <= 50 else '>50'
            cov[w].append(lo <= r[0] <= hi); wid[w].append(hi-lo)
    return {w: dict(coverage=round(float(np.mean(cov[w])), 3), median_width=float(np.median(wid[w]))) for w in cov}

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('data'); ap.add_argument('--out', default='results')
    a = ap.parse_args(); os.makedirs(a.out, exist_ok=True)
    T, K = load(a.data); D = Dater(T, K)
    test = [p for p in D.dated if is_witnessed(T[p])]
    R, strict = evaluate(D, test, True); _, loose = evaluate(D, test, False); Q = quantiles(R)
    ev = dict(texts=len(T), exactly_dated=len(D.dated), dated_contracts_with_witnesses=len(test), hiding_whole_publication=strict,
              hiding_one_tablet=loose, ranges=coverage(R), widening=Q)
    json.dump(ev, open(f'{a.out}/evaluation.json', 'w'), indent=1); print(json.dumps(ev, indent=1))
    rows = []
    for p in sorted(T):
        if D.Y[p] is None and is_witnessed(T[p]) and not (king(K, p)[0] or '').strip('0 -x'):
            m, lo, hi, u, _ = D.predict(p)
            if not u: continue
            q = Q[wbin(hi-lo)]
            best = sorted(u, key=lambda f: (f[0][0] != 'p', len(f[1]), f[0]))[:6]
            rows.append(dict(cdli='P'+p, publication=K[p]['primary_publication'], museum_no=K[p]['museum_no'], place=K[p]['provenience'].split(' (')[0],
                estimate_bce=-m, earliest_bce=-(lo-q), latest_bce=-(hi+q), width_years=hi-lo+2*q, shared_people=len(u), father_son_matches=sum(f[0] == 'p' for f, _ in u),
                evidence=' | '.join(' son of '.join(f[1:])+': '+', '.join(f'P{x} ({-D.Y[x]})' for x in qs[:3]) for f, qs in best)))
    rows.sort(key=lambda r: (r['width_years'], r['cdli']))
    with open(f'{a.out}/estimates_raw.csv', 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, rows[0].keys()); w.writeheader(); w.writerows(rows)
    print(len(rows), 'undated contracts estimated;', sum(r['width_years'] <= 50 for r in rows), 'with a range of 50 years or less')
if __name__ == '__main__': main()
