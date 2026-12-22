"""ProsopyEstimation, code unchanged, on Ur III: a person is a name, or a name in one place."""
import sys,re,collections as C,numpy as np,pandas as pd; sys.path[:0]=['ProsopyEstimation/scripts']; from yellow_pages import YellowPages; from estimation import estimate_date
def lexicon(DD):
    c=C.Counter(); a=C.Counter()
    for d in DD:
        for l in d['lines']:
            s=l.startswith('S '); w=(l[2:] if s else l).split(); a.update(w)
            for i,x in enumerate(w):
                if i and w[i-1] in('ki','giri3','kiszib3','ugula','dumu','mu-kux(DU)') or (s and (len(w)==1)): c[re.sub(r'-(ta|ke4|ra)$','',x)]+=1
    bad={'dub-sar','ensi2','lugal','sukkal','sanga','ARAD2-zu','sukkal-mah','e2-gal','lugal-ta','ensi2-ka','dumu','lugal-ka','sipa','engar','nu-banda3','x','...','DUB.SAR'}
    return {x for x,n in c.items() if n>=2 and x not in bad and '-' in x and not re.search(r'\d+\(',x)}
def persons(d,L):
    out=set()
    for l in d['lines']:
        for x in (l[2:] if l.startswith('S ') else l).split():
            x=re.sub(r'-(ta|ke4|ra)$','',x)
            if x in L: out.add(x)
    return out
