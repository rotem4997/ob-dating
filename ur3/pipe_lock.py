"""One pipeline for development folds and for the locked test. Stages: rows, nets, tf; each is saved. The locked years are only read by judge.py."""
import os,sys,pickle,time,re,collections as C,numpy as np
from net import *; from multiprocessing import Pool; from sklearn.utils.extmath import randomized_svd
import rows3; from rowsplus import span
X,m=data(); vol,fo,lock,city,ps=m['vol'],m['fold'],m['lock'],m['city'],m['ps']; Xc=with_city(X,city); D=pickle.load(open('docs.pkl','rb'))
y=m['y'].copy(); exact=(y<0); LOCKED=np.where(exact&lock)[0]; dev=np.where(exact&~lock)[0]
extra=[]                                  # more training texts: two dates in one year, or in neighbouring years (then the later one)
for i,p in enumerate(ps):
    if lock[i] or exact[i]: continue
    s=span(D[p]['raw'])
    if s and s[1]-s[0]<=2 and Y[0]<=s[1]<=Y[-1]: extra.append(i); y[i]=s[1]
extra=np.array(extra); y[LOCKED]=0        # the years of the locked test are blanked here
def extend():
    """the locked texts once more, without their place, so that one run answers both questions"""
    global Xc,vol,city,ps,y,n0
    n0=X.shape[0]; twin=X[LOCKED]; blank=sp.hstack([twin,sp.csr_matrix((len(LOCKED),Xc.shape[1]-X.shape[1]),dtype=np.float32)]).tocsr(); Xc=sp.vstack([Xc,blank]).tocsr(); vol=np.r_[vol,vol[LOCKED]]; city=np.r_[city,np.full(len(LOCKED),'')]; ps=ps+[ps[i] for i in LOCKED]; y=np.r_[y,np.zeros(len(LOCKED),int)]
    rows3.Xc=Xc; rows3.X=sp.vstack([X,twin]).tocsr(); rows3.city=city; rows3.N=rows3.N+[rows3.N[i] for i in LOCKED]; rows3.y=y
def split(i):
    """(training texts, texts to date, texts whose wording may be used without a date)"""
    if i=='lock': return np.r_[dev,extra],LOCKED,np.where(~lock)[0]
    if i=='lock2': return np.r_[dev,extra],np.r_[LOCKED,n0+np.arange(len(LOCKED))],np.where(~lock)[0]
    return np.r_[dev[fo[dev]!=i],extra[fo[extra]!=i]],dev[fo[dev]==i],np.where(~lock&(fo!=i))[0]
def lsa(free,k,seed): Z=prep(Xc,free)[free]; U,S,V=randomized_svd(Z,k,n_iter=3,random_state=seed); W=(V.T*S).astype(np.float32); return W/W.std()*.05
MIX=[dict(fd=.4,ep=12,sm=1.5),dict(fd=.5,ep=14,sm=1.2,d=320),dict(fd=.3,ep=10,sm=2.,h=768),dict(fd=.5,ep=12,sm=1.5,drop=.6),dict(fd=.6,ep=16,sm=1.5,drop=.6),dict(fd=.5,ep=16,sm=1.5,drop=.7,h=768),dict(fd=.4,ep=12,sm=1.5,drop=.6,d=384,h=768),dict(fd=.5,ep=14,sm=1.8,drop=.65)]
def net_job(a): i,s=a; tr,te,free=split(i); kw=MIX[s%len(MIX)]; return i,s,te,fit(Xc,y,vol,tr,te,seed=s,ret=False,init=lsa(free,(128,192,160,128)[s%4],s),**kw)[:,0]
def row_job(i): rows3.y=y; tr,te,free=split(i); return i,te,rows3.rows(tr,te)
if __name__=='__main__':
    what=sys.argv[1]; folds=eval(sys.argv[2]); extend() if 'lock2' in folds else None; print('extra training texts',len(extra),flush=True)
    if what=='rows':
        with Pool(int(sys.argv[3])) as pool:
            for i,te,r in pool.imap_unordered(row_job,folds): pickle.dump((te,r),open(f'p_rows_{i}.pkl','wb')); print('rows',i,flush=True)
    if what=='nets':
        with Pool(int(sys.argv[3])) as pool:
            for i,s,te,P in pool.imap_unordered(net_job,[(i,s) for s in eval(sys.argv[4]) for i in folds if not os.path.exists(f'p_net_{i}_{s}.pkl')]): pickle.dump((te,P),open(f'p_net_{i}_{s}.pkl','wb')); print('net',i,s,score(y[te],med(P)) if not str(i).startswith('lock') else 'done',flush=True)
