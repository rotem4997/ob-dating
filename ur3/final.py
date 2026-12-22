"""Final model: learns from every dated text of the 2021 dump, then dates the texts of fresh.pkl. Stages: build, rows, nets, join. No date of a fresh text is read here."""
import os,sys,pickle,re,collections as C,numpy as np,scipy.sparse as sp
from net import *; import feat; from rowsplus import span; from multiprocessing import Pool; from sklearn.utils.extmath import randomized_svd
def build():
    D=pickle.load(open('docs.pkl','rb')); F=pickle.load(open('fresh.pkl','rb')); old=sorted(D); fr=sorted(F); y=[]
    for p in old:
        v=D[p]['y']
        if v is None: s=span(D[p]['raw']); v=s[1] if s and s[1]-s[0]<=2 else None
        y.append(v if v is not None and Y[0]<=v<=Y[-1] else 0)
    drop={p for p in fr if p in D}          # texts without a year in 2021 appear once, as fresh
    use=[i for i,p in enumerate(old) if p not in drop]; docs=[D[old[i]] for i in use]+[F[p] for p in fr]; y=np.array([y[i] for i in use]+[0]*len(fr)); ps=[old[i] for i in use]+fr; K=[feat.tok(d) for d in docs]; n=len(use)
    df=C.Counter()
    for k in K[:n]: df.update(set(k))
    voc=sorted(x for x,c in df.items() if c>=2); ix={x:i for i,x in enumerate(voc)}; I=[];J=[];V=[]
    for r,k in enumerate(K):
        for x,c in C.Counter(k).items():
            if x in ix: I.append(r); J.append(ix[x]); V.append(1+np.log(c))
    X=sp.csr_matrix((np.array(V,np.float32),(I,J)),(len(K),len(voc))); city=np.array([(d['city'] if d['city']!='uncertain' else '') for d in docs]); vol=np.array([d['vol'] for d in docs]); sp.save_npz('F_X.npz',X); pickle.dump(dict(ps=ps,y=y,city=city,vol=vol,n=n,voc=voc,kind=['2021']*n+[F[p]['kind'] for p in fr],lines=[d['lines'] for d in docs]),open('F_meta.pkl','wb')); print(X.shape,'dated for training',(y<0).sum(),'to date',len(fr))
def load():
    global X,Xc,m,y,vol,city,tr,te,free
    X=sp.load_npz('F_X.npz'); m=pickle.load(open('F_meta.pkl','rb')); y,vol,city=m['y'],m['vol'],m['city']; Xc=with_city(X,city); tr=np.where(y<0)[0]; te=np.arange(m['n'],X.shape[0]); free=np.arange(m['n'])
def net_job(s):
    from pipe import MIX; kw=MIX[s%len(MIX)]; Z=prep(Xc,free)[free]; U,S,V=randomized_svd(Z,(128,192,160,128)[s%4],n_iter=3,random_state=s); W=(V.T*S).astype(np.float32); P=fit(Xc,y,vol,tr,te,seed=s,ret=False,init=W/W.std()*.05,**kw)[:,0]; pickle.dump((te,P),open(f'F_net_{s}.pkl','wb')); return s
if __name__=='__main__':
    if sys.argv[1]=='build': build(); sys.exit()
    load()
    if sys.argv[1]=='rows':
        import rows3; rows3.X=X; rows3.Xc=Xc; rows3.y=y; rows3.city=city; rows3.N=[rows3.names(dict(lines=l)) for l in m['lines']]; pickle.dump((te,rows3.rows(tr,te)),open('F_rows.pkl','wb')); print('rows saved')
    if sys.argv[1]=='nets':
        with Pool(4) as pool:
            for s in pool.imap_unordered(net_job,[s for s in range(8) if not os.path.exists(f'F_net_{s}.pkl')]): print('net',s,flush=True)
    if sys.argv[1]=='join':
        from stack3 import *; from join import zed; J=pickle.load(open('joined.pkl','rb')); _,(R,cnt,lg)=pickle.load(open('F_rows.pkl','rb')); nn=np.mean([pickle.load(open(f'F_net_{s}.pkl','rb'))[1] for s in J['seeds']],0); g0=np.exp(lg-lg.max()); g0/=g0.sum(); A=np.concatenate([R.astype(float),(np.log(nn+1e-5)-np.log(g0))[:,None]],1); Z=zed(cnt,J['mu'],J['sd'],city[te]); Zt=prep(Xc,free).tocsr()[te]; P1=apply(A,Z,J['w1']); B=np.stack([shift(P1,vol[te],J['g']),spread(P1,Zt,J['g'],3),spread(P1,Zt,J['g'],8)],1); P=apply(np.concatenate([A,B],1),Z,J['w2']); pickle.dump(dict(ps=[m['ps'][i] for i in te],kind=m['kind'][m['n']:],P=P),open('fresh_estimates.pkl','wb')); print('estimates',P.shape)
