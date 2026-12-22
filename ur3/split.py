import pickle,re,hashlib,collections as C
D=pickle.load(open('docs.pkl','rb'))
def vol(d):
    s=re.sub(r'\s*(&|\+).*','',d['pub']).replace('?','').strip(); 
    if not s or s.startswith('unpublished') or s.startswith('CDLI Seals'): return 'M:'+re.sub(r'[\d,].*','',d['mus']).strip()
    if ',' in s: return s.split(',')[0].strip()
    return re.sub(r'\s+\S*$','',s) or s
for p,d in D.items(): d['vol']=vol(d); d['lock']=int(hashlib.sha256(('ur3-lock:'+d['vol']).encode()).hexdigest()[:8],16)%100<20
S=C.Counter(d['vol'] for d in D.values() if d['y']); print(len(S),S.most_common(25)); L=C.Counter(d['vol'] for d in D.values() if d['y'] and d['lock']); print('lock',len(L),sum(L.values()),L.most_common(12))
pickle.dump(D,open('docs.pkl','wb'))
# residual leaks: words that occur in the removed lines, how often they remain, development only
dev=[d for d in D.values() if d['y'] and not d['lock']]; g=C.Counter(w for d in dev for l in d['gone'] for w in set(l.split())); k=C.Counter(w for d in dev for l in d['lines'] for w in set(l.split()))
print([(w,n,k[w]) for w,n in g.most_common(160)])
import random; random.seed(1); q=random.sample(dev,12)
for d in q: print(d['y'],d['raw'],d['city'],d['lines'],'|||',d['gone'])
