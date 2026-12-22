#!/usr/bin/env python3
"""Find dates that ob_dating.py cannot use as CDLI records them.

1. Tablets that CDLI dates to kings outside the table in ob_dating.py (Larsa, Isin, Uruk), and kings with another spelling.
2. Tablets whose text ends with a year name but that have no usable date in the catalogue. The year name is compared
   with those on dated tablets. It is accepted only if it is close to them and they agree on the year.
Output: new_dates.csv, for the --dates option of ob_dating.py
Usage:  python read_years.py ob.ndjson ob_texts.ndjson
"""
import collections as C, csv, re, sys
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
import ob_dating as O

# First year and length of reign, Middle Chronology
KINGS = {'Sumuel': (-1894, 29), 'Sumu-el': (-1894, 29), 'Nur-Adad': (-1865, 16), 'Sin-iddinam': (-1849, 7), 'Sin-eribam': (-1842, 2), 'Sin-iqisham': (-1840, 5),
         'Silli-Adad': (-1835, 1), 'Damiq-ilišu': (-1816, 23), 'Rim-Sin2': (-1741, 2), 'Rim-Anum': (-1741, 2),
         'Samsuiluna': (-1749, 38), 'Ammi-ṣaduqa': (-1646, 21), 'Ammiditanna': (-1683, 37), 'Ammi.ditana': (-1683, 37), 'Samsu-ditina': (-1625, 31),
         'Rim-sin': (-1822, 60), 'Apil-sin': (-1830, 18), 'Abi-ešuh': (-1711, 28)}
# A year name that mentions a king is only compared with year names of the same king
MENTIONS = [r'ha-(am-)?mu-ra|ammu-ra', r'sa-am-su-?i-lu', r'a-bi-e-szu', r'am-mi-di-ta', r'am-mi-s,a-du', r'sa-am-su-di', r'ri-im-suen', r'ri-im-a-nu', r'da-mi-iq',
            r'zi-im-ri', r'su-mu-el', r'szamszi|sa-bi|a-pil-suen', r'i-ba-al|du-szu|i-lu-ni']
SIMILAR, AGREE, LETTERS = .75, .75, 9

def year_name(lines):
    """The longest year name among the lines that ob_dating.py removes as dates, in a uniform spelling."""
    keep, out, cur = {id(l) for l in O.without_date(lines)}, [], None
    for l in lines:
        if l.startswith(('@seal', '@envelope', '@tablet', '@object')): cur = None
        if not O.LINE.match(l): continue
        c = re.sub(r"^\S+ ", '', re.sub(r'[#!?_<>*]', '', l)); m = re.search(r'(?:^|\s)mu (?!\d+\(\w+\)-kam)(.*)', c)
        if id(l) in keep or re.search(r'in-pa|it-mu|tesz2', c): cur = None; continue
        if m and not re.match(r'(sze3|\{d\}utu$)', m.group(1)): cur = [m.group(1)]; out.append(cur)
        elif cur is not None and not re.match(r'(iti|u4) ', c): cur.append(c)
    names = [re.sub(r'\s+', ' ', re.sub(r'\[|\]', '', ' '.join(f))).strip() for f in out]
    n = max((f for f in names if len(re.sub(r'x|\.|\s', '', f)) >= 5), key=len, default='')
    return re.sub(r'(?<=[a-z,])\d+(?=[\s\-}]|$)', '', n.replace('{d}', '').replace('sin', 'suen').replace('lugal-e', '').replace(' lugal ', ' '))

def main():
    T, K = O.load(sys.argv[1])
    for f in sys.argv[2:]:
        t, k = O.load(f); T.update({p: x for p, x in t.items() if p not in K}); K.update({p: x for p, x in k.items() if p not in K})
    name = {p: year_name(T[p]) for p in T}; series = {p: O.series(K, p) for p in T}
    dated = {p: O.year(K, p) for p in T if O.year(K, p) is not None}; reign = {p: O.REIGN[O.king(K, p)[0]] for p in T if p not in dated and O.king(K, p)[0] in O.REIGN}
    known, new = dict(dated), {}
    for p in T:
        if p in dated: continue
        for k, (start, length) in KINGS.items():
            m = re.match(re.escape(k)+r'\.(\d\d)?', K[p]['dates_referenced'].strip())
            if not m: continue
            y = int(m.group(1) or 0)
            if 1 <= y <= length: known[p] = start+y-1; new[p] = known[p], known[p], 'other king'
            elif y == 0 and p not in reign: new[p] = start, start+length-1, 'other king, year unknown'
    ref = [p for p in known if name[p]]; todo = [p for p in T if p not in known and name[p]]
    v = TfidfVectorizer(analyzer='char_wb', ngram_range=(2, 5), sublinear_tf=True, min_df=2); A = v.fit_transform([name[p] for p in ref])
    mention = lambda f: next((i for i, r in enumerate(MENTIONS) if re.search(r, f)), -1)
    y = np.array([known[p] for p in ref]); S = np.array([series[p] for p in ref]); who = np.array([mention(name[p]) for p in ref])
    def read(ps, B, test=False):
        out = {}
        for p, z in zip(ps, (B@A.T).toarray()):
            k = mention(name[p])
            if test: z[S == series[p]] = 0
            if k >= 0: z[(who != k) & (who != -1)] = 0
            if p in reign: z[(y < reign[p][0]) | (y > reign[p][1])] = 0
            votes, top = C.defaultdict(float), C.defaultdict(float)
            for j in np.argsort(-z)[:12]:
                if z[j] > 0: votes[y[j]] += z[j]**4; top[y[j]] = max(top[y[j]], z[j])
            if not votes: continue
            b = max(votes, key=votes.get); agree = sum(n for h, n in votes.items() if abs(h-b) <= 1)/sum(votes.values())
            if top[b] >= SIMILAR and agree >= AGREE and len(re.sub(r'[x.\s]', '', name[p])) >= LETTERS: out[p] = int(b)
        return out
    check = {p: b for p, b in read(ref, A, test=True).items() if p in dated}; e = [abs(b-dated[p]) for p, b in check.items()]
    print(f'check on dated tablets, own publication left out: {len(e)} read, {np.mean(np.array(e) == 0):.1%} exact, {np.mean(np.array(e) <= 1):.1%} within a year')
    new.update({p: (b, b, 'year name read') for p, b in read(todo, v.transform([name[p] for p in todo])).items()})
    rows = [dict(cdli='P'+p, publication=K[p]['primary_publication'], cdli_date=K[p]['dates_referenced'], first_bce=-a, last_bce=-b, source=s, year_name=name[p]) for p, (a, b, s) in new.items()]
    O.save('new_dates.csv', sorted(rows, key=lambda r: (r['source'], r['cdli']))); print(C.Counter(r['source'] for r in rows))
if __name__ == '__main__': main()
