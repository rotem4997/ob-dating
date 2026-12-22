"""Fourth check: tablets CDLI lists without a year whose own year name can still be read. The model never saw these lines, and its estimates were saved before.
A line counts only if, in texts with one exact catalogue year (2021), the same line occurs at least 5 times and at least 97% of them share one year."""
import pickle,re,collections as C,numpy as np,json
from prep import strip,year; D=pickle.load(open('docs.pkl','rb')); F=pickle.load(open('fresh.pkl','rb')); E=pickle.load(open('fresh_estimates.pkl','rb')); at={p:i for i,p in enumerate(E['ps'])}
simple=lambda l:re.sub(r'\s+',' ',re.sub(r'[\[\]#!?_]','',l)).strip()
M=C.defaultdict(C.Counter)
for p,d in D.items():
    if d['y'] is not None:
        g=[simple(l) for l in d['gone'] if l.startswith('mu ')]
        if len(g)==1: M[g[0]][d['y']]+=1
R={}
for l,c in M.items():
    n=sum(c.values()); y,k=c.most_common(1)[0]
    if n>=5 and k/n>=.97 and not l.endswith('-sze3') and len(l.split())>=3 and not re.search(r'\.\.\.|\bx\b',l): R[l]=y
print('year names that fix one year',len(R),list(R.items())[:12])
# how good is this reader? held-out check by halves of the dated texts
ps=sorted(p for p in D if D[p]['y'] is not None); rng=np.random.default_rng(0); h=rng.random(len(ps))<.5; M2=C.defaultdict(C.Counter)
for p,b in zip(ps,h):
    if b:
        g=[simple(l) for l in D[p]['gone'] if l.startswith('mu ')]
        if len(g)==1: M2[g[0]][D[p]['y']]+=1
R2={l:c.most_common(1)[0][0] for l,c in M2.items() if sum(c.values())>=5 and c.most_common(1)[0][1]/sum(c.values())>=.97 and not l.endswith('-sze3') and len(l.split())>=3 and not re.search(r'\.\.\.|\bx\b',l)}
ok=n=0
for p,b in zip(ps,h):
    if not b:
        g=[simple(l) for l in D[p]['gone'] if l.startswith('mu ')]
        if len(g)==1 and g[0] in R2: n+=1; ok+=R2[g[0]]==D[p]['y']
print('reader on the other half of dated texts: read',n,'of',(~h).sum(),'right',round(ok/n,4))
S={}
for l in open('ur.ndjson'):
    if l.strip():
        r=json.loads(l); p='%06d'%r['id']
        if p in F and F[p]['nmu']>0: S[p]=((r.get('inscription') or {}).get('atf') or '',r.get('dates_referenced') or '',r.get('genres'))
out=[]; amb=C.Counter()
for p,(a,d,g) in S.items():
    gone=strip([x.rstrip('\r') for x in a.split('\n')])[1]; ys={R[simple(l)] for l in gone if simple(l) in R}
    if year(d) is None and len(ys)==1: out.append((p,F[p]['kind'],d,ys.pop(),[l for l in gone if simple(l) in R][0]))
    elif len(ys)>1: amb['several years']+=1
print('no exact year in the catalogue today, year name readable:',len(out),C.Counter(o[1] for o in out),dict(amb)); print(C.Counter(re.sub(r'\d+','N',o[2]) for o in out).most_common(12)); print(out[:25]); pickle.dump(out,open('yearname.pkl','wb'))
