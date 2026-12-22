import pickle,re,hashlib,sys,time,numpy as np,collections as C,scipy.sparse as sp
from multiprocessing import Pool
from scipy.optimize import minimize
from sklearn.feature_extraction.text import TfidfVectorizer
Y=np.arange(-2075,-2005); GAP=abs(Y[:,None]-Y[None])
def tok(d,place=True):
    out=[]
    for l in d['lines']:
        s=l.startswith('S '); w=[re.sub(r'^\d.*|^\d*\(.*\)$','#',x) for x in (l[2:] if s else l).split()]; w=[x for x in w if x not in('x','...')]; r=[]
        for x in w:
            if not(x=='#' and r and r[-1]=='#'): r.append(x)
        pre='S:' if s else ''; out+=[pre+x for x in r if x!='#']; out+=[pre+a+'_'+b for a,b in zip(r,r[1:])]; 
        if len(r)>2: out.append(pre+'_'.join(r))
    if place and d['city'] not in('','uncertain'): out.append('@'+d['city'])
    return out
def softmax(Xs,T,l2=1.,it=80):
    n,k=Xs.shape[1],T.shape[1]; Xc=Xs.T.tocsr(); N=Xs.shape[0]
    def f(w):
        W=w.reshape(n+1,k); L=Xs@W[:-1]+W[-1]; m=L.max(1,keepdims=True); P=np.exp(L-m); Z=P.sum(1,keepdims=True); P/=Z
        loss=-(T*(L-m-np.log(Z))).sum()+.5*l2*(W[:-1]**2).sum(); R=P-T; G=np.vstack([Xc@R+l2*W[:-1],R.sum(0)]); return loss/N,G.ravel()/N
    r=minimize(f,np.zeros((n+1)*k),jac=True,method='L-BFGS-B',options=dict(maxiter=it,maxcor=6)); return r.x.reshape(n+1,k)
def proba(Xs,W): L=Xs@W[:-1]+W[-1]; P=np.exp(L-L.max(1,keepdims=True)); return P/P.sum(1,keepdims=True)
fold=lambda d:int(hashlib.sha256(('f'+d['vol']).encode()).hexdigest()[:8],16)%5
def load(lock=False):
    D=pickle.load(open('docs.pkl','rb')); return {p:d for p,d in D.items() if d['y'] is not None and Y[0]<=d['y']<=Y[-1] and (lock or not d['lock'])}
med=lambda P:Y[(P.cumsum(1)<.5).sum(1).clip(0,len(Y)-1)]
def score(y,m): e=abs(y-m); return f'n {len(e)} median {np.median(e):.0f} mean {e.mean():.2f} <=2 {np.mean(e<=2):.3f} <=5 {np.mean(e<=5):.3f}'
def one(a):
    i,h,l2,md=a; tr=f!=i; v=TfidfVectorizer(analyzer=lambda d:d,min_df=md,sublinear_tf=True,dtype=np.float32); A=v.fit_transform([K[j] for j in np.where(tr)[0]]); B=v.transform([K[j] for j in np.where(~tr)[0]])
    if h: S=np.exp(-GAP/h); S/=S.sum(1,keepdims=True)
    else: S=np.eye(len(Y))
    W=softmax(A,S[y[tr]-Y[0]],l2); return i,proba(B,W)
if __name__=='__main__':
    D=load(); ps=sorted(D); f=np.array([fold(D[p]) for p in ps]); y=np.array([D[p]['y'] for p in ps]); K=[tok(D[p]) for p in ps]; city=np.array([D[p]['city'] for p in ps]); print(len(ps),np.bincount(f),flush=True)
    base=np.zeros(len(ps),int)
    for i in range(5):
        g=int(np.median(y[f!=i]))
        for c in set(city[f==i]): v=y[(f!=i)&(city==c)]; base[(f==i)&(city==c)]=int(np.median(v)) if len(v)>=5 else g
    print('place only',score(y,base)); cfg=[(0,1.,5),(1.5,.3,3)]
    for h,l2,md in cfg:
        t=time.time(); P=np.zeros((len(ps),len(Y)))
        with Pool(4) as pool:
            for i,q in pool.imap(one,[(i,h,l2,md) for i in range(5)]): P[f==i]=q
        print((h,l2,md),score(y,med(P)),'log',np.log(P[np.arange(len(y)),y-Y[0]]+1e-9).mean().round(3),round(time.time()-t),flush=True); np.save(f'm1_{h}_{l2}.npy',P)
    m=med(P)
    for c,n in C.Counter(city).most_common(7): print(c,score(y[city==c],m[city==c]),'place',score(y[city==c],base[city==c]))
