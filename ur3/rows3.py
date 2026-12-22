"""Evidence rows for held-out volumes: place, people, linear classifier, near texts. Arguments: folds, or 'lock' for the locked test."""
from net import *; from m1 import softmax,proba; import re,collections as C; from multiprocessing import Pool
X,m=data(); y,vol,fo,lock,city,ps=m['y'],m['vol'],m['fold'],m['lock'],m['city'],m['ps']; Xc=with_city(X,city); dev=np.where((y<0)&~lock)[0]; D=pickle.load(open('docs.pkl','rb'))
STOP={'ba-zi','szu-ba-ti','ba-ti','i3-dab5','dub-sar','sze-ba','szu-gid2','nu-banda3','ba-ab-gar'}
def names(d):
    out=set()
    for l in d['lines']:
        for x in (l[2:] if l.startswith('S ') else l).split():
            if re.search(r'^\d|\.\.\.|^x$|^x-|-x$',x): continue
            x=re.sub(r'-(ta|sze3|ke4|ra|ka|ke4-ne)$','',x)
            if '-' in x or '{d}' in x: out.add(x)
    return sorted(out-STOP)
N=[names(D[p]) for p in ps]; L15=lap(1.5); LAP={1.5:lap(1.5),4:lap(4)}
def rows(tr,te,seed=0):
    yt=y[tr]-Y[0]; R=[]; glob=np.bincount(yt,minlength=len(Y))@L15+1; glob/=glob.sum(); pri={}
    for c in set(city[te]): v=np.bincount(yt[city[tr]==c],minlength=len(Y))@L15 if c else np.zeros(len(Y)); pri[c]=(v+20*glob)/(v.sum()+20)
    G=np.array([pri[c] for c in city[te]]); R.append(np.log(G)); Z=prep(Xc,tr).tocsr(); A,B=Z[tr],Z[te]
    W=softmax(A[:,np.asarray((A>0).sum(0)).ravel()>0],L15[yt],.3,60); P=proba(B[:,np.asarray((A>0).sum(0)).ravel()>0],W); R.append(np.log(P+1e-6)-np.log(glob))
    ix=C.defaultdict(list); ct=city[tr]
    for k,j in enumerate(tr):
        for x in N[j]: ix[x].append(k)
    for h,al in((1.5,1.),(4,.3)):
        O=np.zeros((len(te),len(Y))); O2=O.copy(); cache={}
        for n,j in enumerate(te):
            c=city[j]
            for x in N[j]:
                if x not in ix or len(ix[x])>3000: continue
                if (x,c) not in cache:
                    q=np.array(ix[x]); s=(ct[q]==c)&(c!=''); b=np.bincount(yt[q[s]],minlength=len(Y)); o=np.bincount(yt[q[~s]],minlength=len(Y)); cache[x,c]=(np.log((b@LAP[h]+al*pri[c])/(b.sum()+al)/pri[c]),np.log((o@LAP[h]+al*glob)/(o.sum()+al)/glob))
                u,w=cache[x,c]; O[n]+=u; O2[n]+=w
        R+= [O,O2]
    Q={3:np.zeros((len(te),len(Y))),8:np.zeros((len(te),len(Y)))}
    for s in range(0,len(te),500):
        M=(B[s:s+500]@A.T).toarray(); top=np.argpartition(-M,60,1)[:,:60]
        for pw in Q:
            w=np.take_along_axis(M,top,1)**pw; z=np.zeros((len(top),len(Y))); np.add.at(z,(np.repeat(np.arange(len(top)),60),yt[top].ravel()),w.ravel()); a0=.25**pw; Q[pw][s:s+500]=np.log((z@L15+a0*G[s:s+500])/(z.sum(1,keepdims=True)+a0)/G[s:s+500])
    R+= [Q[3],Q[8]]; cnt=np.array([[np.log1p(X.indptr[j+1]-X.indptr[j]),np.log1p(sum(x in ix for x in N[j])),city[j]!=''] for j in te]); return np.stack(R,1).astype(np.float32),cnt,np.log(glob)
def job(i): t=time.time(); te=dev[fo[dev]==i]; r=rows(dev[fo[dev]!=i],te); print('fold',i,round(time.time()-t),flush=True); return i,te,r
if __name__=='__main__':
    with Pool(3) as pool: R={i:(te,r) for i,te,r in pool.imap_unordered(job,[1,4,3,2,0])}
    pickle.dump(R,open('rows3.pkl','wb'))
