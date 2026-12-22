"""Features of every text: words, neighbouring words, whole lines, neighbouring lines, names without case endings, day of the month, amounts."""
import pickle,re,hashlib,collections as C,numpy as np,scipy.sparse as sp
Y=np.arange(-2075,-2005); GAP=abs(Y[:,None]-Y[None])
NUM=re.compile(r'^[\dn/]+(\(.*\))?(-[a-z0-9]+)*$|^\d.*'); END=re.compile(r'-(ta|ke4|ra|sze3|ka|kam|me|ta-am3|ka-sze3|ka-ta)$')
VAL={'disz':1,'disz@t':1,'asz':1,'u':10,'gesz2':60}
def day(w):
    """Day in 'u4 1(u) 3(disz)-kam', or None"""
    n=0;sign=1
    for x in w:
        if x=='la2': sign=-1; continue
        m=re.match(r'^(\d+)\((disz|disz@t|u|asz)\)(-kam)?',x)
        if not m: break
        n+=sign*int(m[1])*VAL[m[2]]
        if m[3]: break
    return n if 1<=n<=30 else None
def tok(d):
    out=[];prev=None;month=None
    for l in d['lines']:
        s=l.startswith('S '); raw=(l[2:] if s else l).split(); pre='S:' if s else ''
        if raw[0]=='iti' and len(raw)>1: month=raw[1]; out.append('M:'+month)
        if raw[0]=='u4' and len(raw)>1:
            k=day(raw[1:])
            if k: out.append(f'D:{k}'); 
            if k and month: out.append(f'MD:{month}:{k}')
        if 'iti' in raw[:1] and 'u4' in raw: 
            k=day(raw[raw.index('u4')+1:])
            if k: out+= [f'D:{k}',f'MD:{month}:{k}']
        r=[]
        for i,x in enumerate(raw):
            if x in('x','...'): continue
            if NUM.match(x):
                if not(r and r[-1]=='#'): r.append('#')
                continue
            r.append(x)
            y=END.sub('',x)
            if y!=x or s: out.append('n:'+y)
        if not r or r==['#']: prev=None; continue
        out+=[pre+x for x in r if x!='#']; out+=[pre+a+'_'+b for a,b in zip(r,r[1:])]; whole=pre+'_'.join(r)
        if len(r)>2: out.append(whole)
        if len(raw)<=6 and any(NUM.match(x) for x in raw): out.append('A:'+'_'.join(raw))
        if prev: out.append(prev+'>'+whole)
        prev=whole
    return out
fold=lambda vol:int(hashlib.sha256(('f'+vol).encode()).hexdigest()[:8],16)%5
if __name__=='__main__':
    D=pickle.load(open('docs.pkl','rb')); ps=sorted(D); K=[tok(D[p]) for p in ps]; lock=np.array([D[p]['lock'] for p in ps]); print('texts',len(ps),'features per text',np.mean([len(k) for k in K]))
    df=C.Counter()
    for k,b in zip(K,lock):
        if not b: df.update(set(k))
    voc=sorted(x for x,n in df.items() if n>=2); ix={x:i for i,x in enumerate(voc)}; print('features',len(voc)); I=[];J=[];V=[]
    for r,k in enumerate(K):
        for x,n in C.Counter(k).items():
            if x in ix: I.append(r); J.append(ix[x]); V.append(1+np.log(n))
    X=sp.csr_matrix((np.array(V,np.float32),(I,J)),(len(ps),len(voc))); y=np.array([D[p]['y'] if D[p]['y'] is not None and Y[0]<=D[p]['y']<=Y[-1] else 0 for p in ps]); city=np.array([D[p]['city'] if D[p]['city']!='uncertain' else '' for p in ps]); vol=np.array([D[p]['vol'] for p in ps])
    sp.save_npz('X.npz',X); pickle.dump(dict(ps=ps,y=y,city=city,vol=vol,lock=lock,fold=np.array([fold(v) for v in vol]),voc=voc),open('meta.pkl','wb')); print(X.shape,X.nnz,C.Counter(x.split(':')[0] if re.match('^(M|D|MD|A|n|S):',x) else ('line pair' if '>' in x else 'word') for x in voc))
