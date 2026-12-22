#!/usr/bin/env python3
"""Estimate dates for undated Old Babylonian contracts from the people named in them and from their wording.

Input:  ob.ndjson and ob_texts.ndjson, saved from cdli.earth by download.js.
Output: results/evaluation.json, results/test_tablets.csv, results/estimates_raw.csv
Usage:  python ob_dating.py ob.ndjson ob_texts.ndjson
"""
import argparse, collections as C, csv, hashlib, json, multiprocessing as mp, os, re
import numpy as np
from scipy.optimize import minimize
from scipy.sparse import hstack
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression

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
REIGN = {'Sumu-la-El': (-1880, -1845), 'Sumu-la-el': (-1880, -1845), 'Sabium': (-1844, -1831), 'Apil-Sin': (-1830, -1813),
         'Sin-muballit': (-1812, -1793), 'Hammurapi': (-1792, -1750), 'Samsu-iluna': (-1749, -1712), 'Abi-ešuḫ': (-1711, -1684),
         'Abi-ešuh': (-1711, -1684), 'Ammi-ditana': (-1683, -1647), 'Ammi-saduqa': (-1646, -1626), 'Samsu-ditana': (-1625, -1595),
         'Rim-Sin': (-1822, -1763), 'Warad-Sin': (-1834, -1823)}
FOLDS = 10
# Evidence from dated tablets: feature (m = name, q = father-son pair), kernel width in years, smoothing, same city or another one
PARTS = [('m', 5, 2, 'same'), ('q', 3, .5, 'same'), ('m', 12, 5, 'other'), ('q', 6, 1, 'other')]

# Shared name seen as a father in one tablet and as an active person in the other: the dates differ by about a generation.
# Key: role in the tablet to date, then role in the dated tablet (f = father only, a = active). Values: shift and width in years.
ROLES = {'aa': (0, 6), 'fa': (22, 14), 'af': (-22, 14), 'ff': (0, 12)}
# Name and title together (Ilshu-bani the scribe): width, smoothing, same city or another one
TITLED = [(4, .7, 'same'), (6, 1.5, 'other')]
NOT_TITLES = {'dumu', 'dumu-munus', 'u3', 'igi', 'ki', 'sza', 'a-na', 'i-na', 'kiszib3', 'kiszib', 'szu', 'dumu-mesz', 'it-ti', 'e2', 'da', 'ARAD', 'szesz', 'szesz-a-ni', 'szesz-ni',
              'i3-la2-e', 'in-szi-sa10', 'u2-sze-s,i2', 'ba-an-ti', '...', 'x', 'mu', 'iti', 'sag-bi', 'ka-ni-ik'}
# Shared names and father-son pairs beyond this number add no more certainty
MOST = 25
# Museum numbers close to each other often come from the same find or purchase
LOTS = (100, 1000)
# Wording model: 20-year periods, and the starting weights of all rows
PERIODS = np.arange(-1885, -1590, 20)
START = np.array([.9]+[.4]*5+[.1]*6+[.5]+[.3]*2)

# Only these kinds of tablets get an estimate. School texts and literature can copy older names.
DOCUMENTS = {'Legal', 'Administrative', 'Business / Contracts', 'Receipt', 'Marriage Documents', 'Dowries and other gifts', 'Purchase and sale contracts'}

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
                        provenience=(pv.get('provenience') if isinstance(pv, dict) else '') or '', dates_referenced=d if isinstance(d, str) else '',
                        genre={(z.get('genre') or {}).get('genre') for z in x.get('genres') or []}, school=bool(x.get('is_school_text')))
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

def without_date(lines):
    """Drop date formulas. Oaths ("by the life of the king") also start with mu and are kept."""
    text = lambda l: re.sub(r"^\S+ ", '', re.sub(r'[\[\]#!?_<>]', '', l))
    parts = ('@envelope', '@tablet', '@object', '@seal'); wit = [i for i, l in enumerate(lines) if LINE.match(l) and re.search(r'(^|\s)igi ', text(l))]
    out, skip = [], False
    for i, l in enumerate(lines):
        if l.startswith(parts): skip = False
        if not LINE.match(l): continue
        c = text(l); near = ' '.join(text(x) for x in lines[i:i+3] if LINE.match(x))
        before_witness = any(j > i and not any(x.startswith(parts) for x in lines[i:j]) for j in wit)
        oath = before_witness and re.search('in-pa|it-mu|tesz2', near) is not None
        if re.search(r'(^|\s)(igi|dumu|dumu-munus|kiszib3) ', c) or c.startswith('{disz}') or oath: skip = False
        elif re.match(r'(iti|u4 \d|mu )|.*\bu4 \d.*kam|.*\bmu ', c): skip = True
        if not skip: out.append(l)
    return out

def same_spelling(s):
    s = re.sub(r'(^|-)sin(?=-|$)', r'\1{d}suen', s).replace('ARAD2', 'ARAD').replace('i-li2', 'i3-li2')
    return re.sub(r'(?<=[a-z,])\d+(?=-|$)', '', s)
OATH = re.compile(r'in-pa|it-mu|tesz2|\bmu {d}|\bnisz ')
EARLY = re.compile(r'(su-mu-la-(el|dingir|il)|sa-bi-(um|u)|a-pil-{d}suen|{d}suen-mu-ba-li-it,?|ri-im-{d}suen|ARAD-{d}suen|im-me-ru-um|su-mu-a-bu-um|su-mu-el|{d}suen-i-din-nam|{d}suen-e-ri-ba-am|s,il-li-{d}iszkur)$')
DAMAGED = re.compile(r'\[|\]|\bx\b|\.\.\.|\(|\)|/|\|')
def restored(lines):
    """Drop the brackets around signs that the editor restored in full. Lines with a gap keep theirs."""
    return [l if re.search(r'\[[^\]]*(\.\.\.|\bx\b)', l) else re.sub(r'[\[\]]', '', l) for l in lines]
def join(lines):
    """Put a line that starts with dumu (son of) back on the line with the name before it. Common on seals."""
    out = []
    for l in lines:
        if out and LINE.match(l) and LINE.match(out[-1]) and re.match(r"^\S+\s+_?dumu(-munus)?[#_ ]", l) and 'dumu' not in out[-1]:
            w = tokens(out[-1])
            if w and '-' in w[-1]: out[-1] += ' '+re.sub(r"^\S+\s+", '', l); continue
        out.append(l)
    return out
def words(lines):
    for l in lines:
        for t in tokens(l):
            c = clean(t).replace('{disz}', '')
            if '-' in c: yield c
def lexicon(texts):
    """Words that usually follow a marker such as igi or dumu. They count as names without the marker too."""
    marked, total = C.Counter(), C.Counter()
    for lines in texts:
        L = without_date(restored(lines)); marked.update(same_spelling(x) for x in names(L)); total.update(same_spelling(x) for x in words(L))
    return {x for x in marked if marked[x] >= 3 and marked[x] >= .4*total[x]}
def people(lines, lex):
    """m: names (and a few titles), q: father-son pairs."""
    L = without_date(restored(lines)); J = join(L); f = features(J); q = {(same_spelling(x[1]), same_spelling(x[2])) for x in f if x[0] == 'p'}
    m = {same_spelling(x[1]) for x in f if x[0] == 'n'} | {x for p in q for x in p}
    m |= {same_spelling(x) for x in names(J) if x.startswith('ARAD') and not KINGS.search(x)}
    # Oaths name the king, and undated tablets rarely keep the oath, so unmarked words near one are not used.
    near = {i+k for i, l in enumerate(L) if OATH.search(re.sub(r'[#!?_<>]', '', l)) for k in range(-3, 2)}
    m |= {x for x in (same_spelling(c) for i, l in enumerate(L) if i not in near for c in words([l]) if not KINGS.search(c) and not EARLY.match(same_spelling(c))) if x in lex}
    return {'m': {x for x in m if not DAMAGED.search(x)}, 'q': {p for p in q if not DAMAGED.search(p[0]+p[1])}}
# Kings as written in oaths. Used only for undated contracts, never in the tests: there it would give the answer away.
OATH_KINGS = {'Hammurapi': 'ha-(am-)?mu-ra-(pi2|bi)', 'Samsu-iluna': 'sa-am-su2?-i-lu-na', 'Abi-ešuḫ': 'a-bi-e-szu-uh', 'Ammi-ditana': 'am-mi-di-ta-na',
              'Ammi-saduqa': 'am-mi-s,a-du-qa', 'Rim-Sin': 'ri-im-({d}suen|sin)', 'Sin-muballit': '({d}suen|sin)-mu-ba-li-it', 'Apil-Sin': 'a-pil-({d}suen|sin)',
              'Sabium': 'sa-bi-(um|u2)', 'Sumu-la-El': 'su-mu-la-(el3?|dingir|il)'}
def oath_king(lines):
    """The king by whom the parties swear, when exactly one is named."""
    L = [re.sub(r'[\[\]#!?_<>]', '', l) for l in without_date(lines)]; found = set()
    for i, l in enumerate(L):
        if re.search(r'in-pa|it-mu|tesz2|\bnisz ', l): found |= {k for k, r in OATH_KINGS.items() if re.search(r'(?<![\w-])(?:'+r+r')(?![\w-])', ' '.join(L[max(0, i-2):i+2]))}
    return found.pop() if len(found) == 1 else None
def titles(lines, who):
    """Name with the one or two words after it, such as dub-sar (scribe) or sanga {d}utu. A father's name in between is skipped."""
    out = set()
    for l in join(without_date(restored(lines))):
        w = [re.sub(r'[\[\]]', '', clean(t)).replace('{disz}', '') for t in tokens(l)]
        for i, x in enumerate(w):
            name = same_spelling(x); r = []; j = i+1
            if name not in who['m']: continue
            if j+1 < len(w) and w[j] in ('dumu', 'dumu-munus'): j += 2
            while j < len(w) and len(r) < 2 and w[j] not in NOT_TITLES and same_spelling(w[j]) not in who['m'] and not re.match(r'^\d|.*(\.\.\.|\bx\b)', w[j]): r.append(w[j]); j += 1
            out |= {(name, ' '.join(r[:k])) for k in range(1, len(r)+1)}
    return out
def bucket(s): return int(hashlib.md5(s.encode()).hexdigest(), 16) % 100

def body(lines):
    """The contract before the first witness, and the witness lines. Dates come after the witnesses, so nothing near one is left."""
    L = without_date(restored(lines)); t = lambda l: re.sub(r"^\S+ ", '', re.sub(r'[\[\]#!?_<>]', '', l))
    k = [i for i, l in enumerate(L) if re.match(r'(igi|kiszib3?) ', t(l))]
    if not k: return []
    L = [l for i, l in enumerate(L) if i < k[0] or t(l).startswith('igi ')]
    near = {i+k for i, l in enumerate(L) if OATH.search(re.sub(r'[#!?_<>]', '', l)) for k in range(-3, 2)}
    return [l for i, l in enumerate(L) if i not in near]
def wording(lines, who):
    """Three views of the text: words with names and numbers masked, signs used to write names, signs used to write other words."""
    known = who['m'] | {z for q in who['q'] for z in q}; text, signs = [], {True: [], False: []}
    for l in body(lines):
        w = []
        for t in tokens(l):
            c = re.sub(r'[\[\]]', '', clean(t)).replace('{disz}', ''); g = c.split('-')
            if not c or 'x' in g or '...' in c or c in ('iti', 'mu') or c.endswith('-kam'): continue
            royal = KINGS.search(c) or EARLY.match(same_spelling(c)); name = same_spelling(c) in known; number = re.match(r'^\d', c)
            w.append('NAME' if royal or name else 'NUM'+re.sub(r'^[\d/]*', '', c) if number else c)
            if len(g) > 1 and not royal and not number: signs[name] += g+[a+'_'+b for a, b in zip(g, g[1:])]
        text.append(' '.join(w))
    return ' EOL '.join(text), ' '.join(signs[True]), ' '.join(signs[False])

DIST = abs(YEARS[:, None]-YEARS[None, :])
LAP = {h: np.exp(-DIST/h)/(2*h) for h in (3, 4, 5, 6, 12)}
WIDE = np.exp(-.5*(DIST/15)**2)
def shifted(shift, h): return np.exp(-abs(YEARS[:, None]-YEARS[None, :]-shift)/h)/(2*h)

class Corpus:
    """Everything that does not depend on which tablets are hidden."""
    def __init__(s, T, K, more=None):
        """more: first and last possible year of tablets that CDLI does not date in a usable form."""
        more = more or {}; s.T, s.K = T, K; s.Y = {p: more[p][0] if p in more and more[p][0] == more[p][1] else year(K, p) for p in T}; lex = lexicon(T.values()); s.F = {p: people(T[p], lex) for p in T}
        s.city = {p: city(K, p) for p in T}; s.series = {p: series(K, p) for p in T}; s.span, s.idx = {}, {'m': C.defaultdict(list), 'q': C.defaultdict(list)}
        for p in T:
            k = king(K, p)[0]
            if s.Y[p] is not None: s.span[p] = (s.Y[p], s.Y[p])
            elif p in more: s.span[p] = more[p]
            elif k in REIGN: s.span[p] = REIGN[k]
            for f in 'mq':
                for x in s.F[p][f]: s.idx[f][x].append(p)
        cut = lambda M, p: M[s.span[p][0]-YEARS[0]:s.span[p][1]-YEARS[0]+1].mean(0)
        s.lap = {h: {p: cut(LAP[h], p) for p in s.span} for h in LAP}; s.wide = {p: cut(WIDE, p) for p in s.span}
        s.role = {r: {p: shifted(*v)[:, s.span[p][0]-YEARS[0]:s.span[p][1]-YEARS[0]+1].mean(1) for p in s.span} for r, v in ROLES.items()}
        s.fathers = {p: {b for a, b in s.F[p]['q']} for p in T}; s.sons = {p: {a for a, b in s.F[p]['q']} for p in T}
        s.lot, s.by_lot = {}, C.defaultdict(list)
        for p in T:
            m = re.match(r'([A-Za-z][A-Za-z .]*?)\s*(?:\d{4}-)?0*(\d+)', K[p]['museum_no'] or ''); s.lot[p] = (m.group(1).strip(), int(m.group(2))) if m else None
            if m and p in s.span: s.by_lot[s.lot[p][0]].append(p)
        s.titles = {p: titles(T[p], s.F[p]) for p in T}; s.titled = C.defaultdict(list)
        for p in T:
            for x in s.titles[p]: s.titled[x].append(p)
        s.words = {p: wording(T[p], s.F[p]) for p in T if is_witnessed(T[p])}
        s.dated = sorted(p for p in T if s.Y[p] is not None); s.test = [p for p in s.dated if is_witnessed(T[p])]; s._copies = {}
    def copies(s, p):
        """Copies of the same contract, dated or not: never used as evidence."""
        if p not in s._copies:
            c = C.Counter(q for f in 'mq' for x in s.F[p][f] for q in s.idx[f][x] if q != p); n = lambda q: sum(map(len, s.F[q].values()))
            s._copies[p] = {q for q, k in c.items() if k >= 4 and k >= .7*min(n(p), n(q))} | {p}
        return s._copies[p]

class Model:
    """Evidence for a tablet when the dates of the tablets in `hidden` are unknown."""
    def __init__(s, D, hidden=()):
        s.D, s.ref = D, {p for p in D.span if p not in hidden}
        s.all = s.background(s.ref); s.local = C.defaultdict(list)
        for p in sorted(s.ref): s.local[D.city[p]].append(p)
    def background(s, ps):
        g = np.full(len(YEARS), 1e-4)
        for p in sorted(ps): g += s.D.wide[p]
        return g/g.sum()
    def links(s, p, f):
        ex = s.D.copies(p)
        for x in sorted(s.D.F[p][f]):
            Q = [q for q in s.D.idx[f][x] if q not in ex]
            if len(Q) <= 400: yield x, Q
    def evidence(s, p):
        """Prior from the city, then one row for each entry of PARTS."""
        D, c0 = s.D, s.D.city[p]; known = c0 not in ('', 'uncertain'); ex = D.copies(p)
        loc = [q for q in s.local[c0] if q not in ex] if known else []; g0 = s.background(loc) if len(loc) >= 5 else s.all
        rows = [np.log(g0)]
        for f, h, a, scope in PARTS:
            g = g0 if scope == 'same' else s.all; L = np.zeros(len(YEARS))
            for x, Q in s.links(p, f):
                Q = [q for q in Q if q in s.ref and (known and D.city[q] == c0) == (scope == 'same')]
                if Q: L += np.log((sum(D.lap[h][q] for q in Q)+a*g)/(len(Q)+a)/g)
            rows.append(L)
        return np.array(rows)
    def full(s, p):
        """`evidence`, then dated tablets that share several people."""
        D, rows = s.D, list(s.evidence(p))
        near = C.Counter()
        for f, w in (('m', 1), ('q', 2)):
            for x, Q in s.links(p, f):
                Q = [q for q in Q if q in s.ref]
                if len(Q) <= 150:
                    for q in Q: near[q] += w/np.log(2+len(Q))*(1 if D.city[q] == D.city[p] else .5)
        v = {q: n**3 for q, n in sorted(near.items())}
        rows.append(np.log((sum(n*D.lap[4][q] for q, n in v.items())+s.all)/(sum(v.values())+1)/s.all) if v else np.zeros(len(YEARS)))
        return np.array(rows)

    def more(s, p):
        """Rows for ROLES and LOTS."""
        D = s.D; g = np.exp(s.evidence(p)[0]); g /= g.sum(); out = {k: np.zeros(len(YEARS)) for k in (*ROLES, *LOTS)}
        role = lambda q, x: 'f' if x in D.fathers[q] and x not in D.sons[q] else 'a'; weight = lambda q: 1 if D.city[q] == D.city[p] else .3
        for x, Q in s.links(p, 'm'):
            by = C.defaultdict(list)
            for q in Q:
                if q in s.ref: by[role(p, x)+role(q, x)].append(q)
            for r, L in by.items(): out[r] += np.log((sum(weight(q)*D.role[r][q] for q in L)+2*g)/(sum(map(weight, L))+2)/g)
        if D.lot[p]:
            a, z = D.lot[p]; ex = D.copies(p); V = [(q, abs(D.lot[q][1]-z)) for q in D.by_lot[a] if q in s.ref and q not in ex]
            for h in LOTS:
                w = [(q, np.exp(-d/h)) for q, d in V if d < 5*h]
                if w: out[h] = np.log((sum(v*D.wide[q]/D.wide[q].sum() for q, v in w)+2*g)/(sum(v for _, v in w)+2)/g)
        return np.array(list(out.values()))
    def offices(s, p):
        """Rows for TITLED. Each person counts once, with the longest title that is known from a dated tablet."""
        D, c0 = s.D, s.D.city[p]; known = c0 not in ('', 'uncertain'); ex = D.copies(p); g0 = np.exp(s.evidence(p)[0]); g0 /= g0.sum(); out = np.zeros((len(TITLED), len(YEARS))); best = {}
        for name, title in D.titles[p]:
            Q = [q for q in D.titled[name, title] if q in s.ref and q not in ex]
            if Q and len(title) > len(best.get(name, ('',))[0]): best[name] = title, Q
        for _, Q in best.values():
            for k, (h, a, scope) in enumerate(TITLED):
                q = [z for z in Q if (known and D.city[z] == c0) == (scope == 'same')]; g = g0 if scope == 'same' else s.all
                if q: out[k] += np.log((sum(D.lap[h][z] for z in q)+a*g)/(len(q)+a)/g)
        return out
    def amount(s, p):
        """How much evidence there is: dated texts from the place, whether the place is known, shared people there and elsewhere, shared father-son pairs, words."""
        D = s.D; c = D.city[p]; known = c not in ('', 'uncertain'); ex = D.copies(p); same = other = pair = 0
        for f in 'mq':
            for _, Q in s.links(p, f):
                Q = [q for q in Q if q in s.ref]
                if not Q: continue
                if f == 'q': pair += 1
                elif known and any(D.city[q] == c for q in Q): same += 1
                else: other += 1
        place = sum(q not in ex for q in s.local[c]) if known else 0
        return np.array([np.log1p(place), known, np.log1p(same), np.log1p(other), np.log1p(pair), np.log1p(len(D.words[p][0].split())), c.startswith('Sippar')], float)
    def rows(s, ps, skip=()):
        """Everything, for the tablets that share at least one person with a dated tablet."""
        X = {p: s.full(p) for p in ps}; ps = [p for p in ps if X[p][1:5].any()]; W = s.style(ps, skip) if ps else {}
        return {p: s.limit(p, np.vstack([X[p], s.more(p), W[p], s.offices(p)])) for p in ps}
    def limit(s, p, X):
        """Shared names are counted one by one, so a long list of names would look certain. Beyond MOST links the rows built from names stop growing."""
        links = np.expm1(s.amount(p)[2:5]).sum(); by_name = np.r_[1:1+len(PARTS), len(PARTS)+2:len(PARTS)+2+len(ROLES), len(X)-len(TITLED):len(X)]
        if links > MOST: X[by_name] *= MOST/links
        return X
    def style(s, ps, skip=()):
        """One row per tablet: how much more likely each year is given the wording. Learned from dated contracts, copies of `ps` left out."""
        D = s.D; ex = set(skip).union(*(D.copies(p) for p in ps)); tr = [p for p in D.test if p in s.ref and p not in ex]
        y = np.array([np.argmin(abs(PERIODS-D.Y[p])) for p in tr]); A, B = [], []
        for k in range(3):
            v = TfidfVectorizer(token_pattern=r'\S+', lowercase=k == 0, ngram_range=(1, 2 if k == 0 else 1), min_df=5, sublinear_tf=True)
            A.append(v.fit_transform([D.words[p][k] for p in tr])); B.append(v.transform([D.words[p][k] for p in ps]))
        # Short runs of characters catch endings and spellings that whole words miss
        v = TfidfVectorizer(analyzer='char', ngram_range=(3, 5), min_df=8, sublinear_tf=True, max_features=40000)
        A.append(v.fit_transform([D.words[p][0] for p in tr])); B.append(v.transform([D.words[p][0] for p in ps]))
        m = LogisticRegression(C=3, max_iter=300).fit(hstack(A).tocsr(), y); P = m.predict_proba(hstack(B).tocsr())
        K = np.exp(-.5*((YEARS[None]-PERIODS[m.classes_][:, None])/12)**2); K /= K.sum(1, keepdims=True); prior = np.bincount(y, minlength=len(PERIODS))[m.classes_]/len(y)
        return dict(zip(ps, np.log((P@K+1e-4)/(prior@K+1e-4))))

def posterior(X, w): L = w@X; P = np.exp(L-L.max()); return P/P.sum()
def quantile(P, q): return int(YEARS[min(np.searchsorted(P.cumsum(), q), len(YEARS)-1)])
# Reliability of an estimate, from the probability the model gives to the ten years on each side of it.
# D also covers every place with fewer than FEW dated texts: there the model is often sure and wrong.
GRADES, FEW = [('A', .85), ('B', .65), ('C', .4), ('D', 0)], 5
def chance(P): return P[abs(YEARS-quantile(P, .5)) <= 10].sum()
def grade(P, dated_nearby):
    p = chance(P)
    return 'D' if dated_nearby is not None and dated_nearby < FEW else next(g for g, least in GRADES if p >= least)
def summary(P): return quantile(P, .5), quantile(P, .1), quantile(P, .9)

def fit(XS, ys, l2=.3):
    """Weights that minimise the continuous ranked probability score, pulled towards modest values."""
    w0 = START[:len(XS[0])]
    def f(w):
        s, g = 0, np.zeros(len(w))
        for X, y in zip(XS, ys):
            P = posterior(X, w); c = P.cumsum(); r = c-(YEARS >= y); s += (r**2).sum(); g += 2*(np.cumsum(X*P, 1)-np.outer(X@P, c))@r
        return s/len(XS)+l2*((w-w0)**2).sum(), g/len(XS)+2*l2*(w-w0)
    return minimize(f, w0, jac=True, method='L-BFGS-B', bounds=[(0, 2)]*len(w0)).x

def fold(D, p, how='publication'): return bucket('F'+D.series[p]) % FOLDS if how == 'publication' else bucket('T'+p) % FOLDS
def one_fold(a):
    i, tablets, skip, how = a; D = SHARED[0]; ps = [p for p in tablets if fold(D, p, how) == i]
    if how == 'publication': S = {D.series[p] for p in ps}; hidden = {q for q in D.span if D.series[q] in S}
    else: hidden = set(ps).union(*(D.copies(p) for p in ps))
    M = Model(D, hidden); X = M.rows(ps, skip); return {p: (x, M.amount(p)) for p, x in X.items()}
SHARED = []
def hide(D, tablets, skip=(), how='publication'):
    """Evidence for each tablet with its whole publication hidden (the strict test), or with only a tenth of the tablets hidden.
    The second way is how the model meets a tablet that really has no date: other texts of its archive may be dated.
    The wording model does not learn from `skip`."""
    SHARED[:] = [D]
    for p in tablets: D.copies(p)
    with mp.get_context('fork').Pool(min(4, os.cpu_count())) as pool:
        return {p: x for r in pool.map(one_fold, [(i, tablets, skip, how) for i in range(FOLDS)]) for p, x in r.items()}

class Calibration:
    """Corrects how sure the model is. People linked to a contract are active for decades, so all the evidence can be off together
    by part of a career, and more shared people do not help against that. The estimate is sharpened or flattened, then mixed with a
    copy of itself blurred over part of a career, and with a little of a very broad distribution. How much of each depends on the
    amount of evidence. Learned by log score from estimates of dated contracts made with those contracts hidden."""
    GAP = abs(YEARS[:, None]-YEARS[None, :]).astype(float); WORDING = len(PARTS)+2+len(ROLES)+len(LOTS)
    def __init__(s, P, X, A, y, l2=.01):
        Z = s.features(P, X, A); s.mean, s.sd = Z.mean(0), Z.std(0); s.sd[s.sd == 0] = 1; Z = (Z-s.mean)/s.sd; L = np.log(P+1e-12); B = s.broad(X); k = Z.shape[1]
        T = np.exp(-s.GAP/2); T = (T/T.sum(0))[:, np.asarray(y)-YEARS[0]].T   # a year is credited with its near neighbours
        def loss(t):
            q, g, a, b, M = s.parts(t, L, Z, B); S = np.array([(q*T).sum(1), (g*T).sum(1), (B*T).sum(1)]); e = (a*S).sum(0)+1e-12; h = -1/(len(e)*e); G = np.zeros(len(t))
            V = a[0][:, None]*T+a[1][:, None]*(T@M.T); d = h*b*((q*V*L).sum(1)-(q*V).sum(1)*(q*L).sum(1)); G[0] = d.sum(); G[1:k+1] = d@Z
            W = s.GAP/np.exp(t[k+1]); G[k+1] = (h*a[1]*((q@(M*(W-(M*W).sum(1, keepdims=True))))*T).sum(1)).sum()
            d = h*a[1]*(S[1]-e); G[k+2] = d.sum(); G[k+3:-1] = d@Z; G[-1] = (h*a[2]*(S[2]-e)).sum(); r = np.zeros(len(t)); r[1:k+1] = t[1:k+1]; r[k+3:-1] = t[k+3:-1]
            return -np.log(e).mean()+l2*(r**2).sum(), G+2*l2*r
        t = np.zeros(2*k+4); t[k+1:k+3] = np.log(15), -1; t[-1] = -3; s.t = minimize(loss, t, jac=True, method='L-BFGS-B', options=dict(maxiter=150)).x
    def features(s, P, X, A):
        soft = lambda L: (lambda q: q/q.sum(1, keepdims=True))(np.exp(L-L.max(1, keepdims=True))); mid = lambda P, q: np.array([quantile(p, q) for p in P])
        by_words = soft(X[:, 0]+X[:, s.WORDING]); by_people = soft(X[:, 0]+.3*X[:, 1:6].sum(1))
        return np.column_stack([A, np.log1p(abs(mid(by_words, .5)-mid(by_people, .5))), np.log1p(mid(P, .9)-mid(P, .1))])
    def broad(s, X):
        K = np.exp(-s.GAP/25); q = np.exp(X[:, 0]-X[:, 0].max(1, keepdims=True)); q = q/q.sum(1, keepdims=True)@(K/K.sum(1, keepdims=True)); return .5*q/q.sum(1, keepdims=True)+.5/len(YEARS)
    def parts(s, t, L, Z, B):
        k = Z.shape[1]; b = np.exp(t[0]+Z@t[1:k+1]); q = L*b[:, None]; q = np.exp(q-q.max(1, keepdims=True)); q /= q.sum(1, keepdims=True)
        M = np.exp(-s.GAP/np.exp(t[k+1])); M /= M.sum(1, keepdims=True); a = np.array([np.zeros(len(Z)), t[k+2]+Z@t[k+3:-1], np.full(len(Z), t[-1])]); a = np.exp(a-a.max(0)); return q, q@M, a/a.sum(0), b, M
    def __call__(s, P, X, A):
        B = s.broad(X); q, g, a, _, _ = s.parts(s.t, np.log(P+1e-12), (s.features(P, X, A)-s.mean)/s.sd, B); return a[0][:, None]*q+a[1][:, None]*g+a[2][:, None]*B

def wbin(w): return 0 if w <= 20 else 1 if w <= 40 else 2 if w <= 70 else 3
def widen(E): E = np.sort(E); return max(0, int(E[min(int(np.ceil((len(E)+1)*.8))-1, len(E)-1)]))
def scores(e):
    e = np.array(e); return dict(tablets=len(e), median_error=float(np.median(e)), mean_error=round(float(e.mean()), 1), within_5=round(float((e <= 5).mean()), 3),
                                 within_15=round(float((e <= 15).mean()), 3), over_40=round(float((e > 40).mean()), 3))

def nearby(D, p, how='tablet'):
    """Dated texts from the same place that the model could see, or None if the place is unknown."""
    if D.city[p] in ('', 'uncertain'): return None
    return sum(1 for q in D.span if D.city[q] == D.city[p] and q != p and (how == 'tablet' or D.series[q] != D.series[p]))
def by_grade(D, R):
    """What each grade was worth on dated tablets."""
    out = {}
    for g, _ in GRADES:
        v = [(abs(R[p][0]-D.Y[p]), R[p][3] <= D.Y[p] <= R[p][4]) for p in R if R[p][5] == g]
        if v: e = np.array([x[0] for x in v]); out[g] = dict(tablets=len(v), median_error=float(np.median(e)), mean_error=round(float(e.mean()), 1), within_10=round(float((e <= 10).mean()), 3), over_40=round(float((e > 40).mean()), 3), wide_range_holds=round(float(np.mean([x[1] for x in v])), 3))
    return out
def train(D, tablets, skip=(), how='publication'):
    """Weights, calibration, widening of the ranges, and the estimate for each tablet made without it."""
    E = hide(D, tablets, skip, how); ps = sorted(E); X, A = (np.array([E[p][k] for p in ps]) for k in (0, 1)); y = np.array([D.Y[p] for p in ps]); f = np.array([fold(D, p, how) for p in ps]); P = np.zeros((len(ps), len(YEARS))); S = np.zeros_like(P)
    for i in range(FOLDS):
        w = fit(X[f != i], y[f != i]); P[f == i] = [posterior(x, w) for x in X[f == i]]
    for i in range(FOLDS): k = f == i; S[k] = Calibration(P[~k], X[~k], A[~k], y[~k])(P[k], X[k], A[k])
    R = {p: (*summary(c), quantile(c, .025), quantile(c, .975), grade(c, nearby(D, p, how))) for p, c in zip(ps, S)}
    Q = {b: widen([max(R[p][1]-D.Y[p], D.Y[p]-R[p][2]) for p in ps if wbin(R[p][2]-R[p][1]) == b]) for b in range(4)}
    return fit(X, y), Calibration(P, X, A, y), Q, R
def estimate(E, w, calibration):
    """Probability of each year for each tablet, from {tablet: (rows, amount of evidence)}."""
    ps = sorted(E); X, A = (np.array([E[p][k] for p in ps]) for k in (0, 1)); return dict(zip(ps, calibration(np.array([posterior(x, w) for x in X]), X, A)))

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('data', nargs='+'); ap.add_argument('--out', default='results'); ap.add_argument('--dates', help='more dates, made by read_years.py')
    a = ap.parse_args(); os.makedirs(a.out, exist_ok=True)
    T, K = load(a.data[0]); first = set(K)
    for f in a.data[1:]:
        t, k = load(f); T.update({p: x for p, x in t.items() if p not in K}); K.update({p: x for p, x in k.items() if p not in K})
    more = {}
    if a.dates:
        with open(a.dates, encoding='utf-8') as f: more = {r['cdli'][1:]: (-int(r['first_bce']), -int(r['last_bce'])) for r in csv.DictReader(f)}
    D = Corpus(T, K, more)
    # Test: 40% of the publications, tablets of the first file only, dated by CDLI. The second file was added later and is used for development.
    held = [p for p in D.test if p in first and p not in more and bucket('lock'+D.series[p]) < 40]; dev = sorted(set(D.test)-set(held))
    w, cal, Q, R = train(D, dev, held); H = {p: summary(P) for p, P in estimate(hide(D, held), w, cal).items()}
    cov, table = C.defaultdict(list), []
    for p, (m, lo, hi) in H.items():
        q = Q[wbin(hi-lo)]; lo, hi = lo-q, hi+q; cov['<=50' if hi-lo <= 50 else '>50'].append((lo <= D.Y[p] <= hi, hi-lo, abs(m-D.Y[p])))
        table.append(dict(cdli='P'+p, publication=K[p]['primary_publication'], true_bce=-D.Y[p], estimate_bce=-m, earliest_bce=-lo, latest_bce=-hi, error_years=abs(m-D.Y[p]), in_range='yes' if lo <= D.Y[p] <= hi else 'no'))
    ev = dict(texts=len(T), exactly_dated=len(D.dated), dated_contracts_with_witnesses=len(D.test), development=scores([abs(R[p][0]-D.Y[p]) for p in R]),
              test=scores([abs(H[p][0]-D.Y[p]) for p in H]), test_publications=len({D.series[p] for p in H}),
              test_ranges={k: dict(tablets=len(v), coverage=round(float(np.mean([x[0] for x in v])), 3), median_width=float(np.median([x[1] for x in v])), median_error=float(np.median([x[2] for x in v]))) for k, v in cov.items()},
              weights=[round(float(x), 3) for x in w], widening=Q, grades_publication_hidden=by_grade(D, R))
    w, cal, Q, R = train(D, dev, held, 'tablet'); ev['development_with_sister_tablets_visible'] = scores([abs(R[p][0]-D.Y[p]) for p in R]); ev['grades_with_sister_tablets_visible'] = by_grade(D, R); ev['weights_for_undated'] = [round(float(x), 3) for x in w]; ev['widening_for_undated'] = Q
    json.dump(ev, open(f'{a.out}/evaluation.json', 'w'), indent=1); print(json.dumps(ev, indent=1))
    save(f'{a.out}/test_tablets.csv', sorted(table, key=lambda r: (r['error_years'], r['cdli'])))
    M = Model(D); rows = []; dated_in = C.Counter(D.city[p] for p in D.span)
    ps = [p for p in sorted(T) if p not in D.span and is_witnessed(T[p]) and not (king(K, p)[0] or '').strip('0 -x') and K[p]['genre'] & DOCUMENTS and not K[p]['school']]; X = M.rows(ps)
    for p, P in estimate({p: (x, M.amount(p)) for p, x in X.items()}, w, cal).items():
        g = grade(P, nearby(D, p)); a95, b95 = quantile(P, .025), quantile(P, .975); k = oath_king(T[p]); m, lo, hi = summary(P); q = Q[wbin(hi-lo)]; lo, hi = lo-q, hi+q
        if k:
            start, end = REIGN[k]; inside = (YEARS >= start) & (YEARS <= end); P = P*inside; P /= P.sum(); g = grade(P, nearby(D, p)); a95, b95 = quantile(P, .025), quantile(P, .975); m, lo, hi = summary(P); q = Q[wbin(hi-lo)]; lo, hi = max(start, lo-q), min(end, hi+q)
        a95, b95 = min(a95, lo), max(b95, hi)
        u = [(f, x, [z for z in L if z in M.ref]) for f in 'qm' for x, L in M.links(p, f)]; u = [z for z in u if z[2]]
        date = lambda z: str(-D.span[z][0]) if D.Y[z] is not None else f'{-D.span[z][0]}-{-D.span[z][1]}'
        best = sorted(u, key=lambda z: (z[0] != 'q', len(z[2]), z[1]))[:6]
        rows.append(dict(cdli='P'+p, publication=K[p]['primary_publication'], museum_no=K[p]['museum_no'], genre=', '.join(sorted(K[p]['genre'])), place=K[p]['provenience'].split(' (')[0],
            reliability=g, chance_within_10_years=round(float(chance(P)), 2), estimate_bce=-m, earliest_bce=-lo, latest_bce=-hi, width_years=hi-lo, earliest_95_bce=-a95, latest_95_bce=-b95, king_in_oath=k or '', dated_texts_from_place=dated_in[D.city[p]] if D.city[p] not in ('', 'uncertain') else '', shared_people=len(u), father_son_matches=sum(z[0] == 'q' for z in u),
            evidence=' | '.join((' son of '.join(x) if f == 'q' else x)+': '+', '.join(f'P{z} ({date(z)})' for z in L[:3]) for f, x, L in best)))
    rows.sort(key=lambda r: (r['reliability'], -r['chance_within_10_years'], r['cdli'])); save(f'{a.out}/estimates_raw.csv', rows)
    print(len(rows), 'undated documents estimated;', sum(r['width_years'] <= 50 for r in rows), 'with a range of 50 years or less')
def save(path, rows):
    with open(path, 'w', newline='', encoding='utf-8') as f: w = csv.DictWriter(f, rows[0].keys()); w.writeheader(); w.writerows(rows)
if __name__ == '__main__': main()
