"""Joins rows, networks and the transformer. Learns the weights on development folds, then applies them to 'lock' or other sets."""
from stack3 import *; import pipe; from pipe import split,Xc,vol,city,y
def load(i,seeds,tfs=()):
    te,(R,cnt,lg)=pickle.load(open(f'p_rows_{i}.pkl','rb')); N=[pickle.load(open(f'p_net_{i}_{s}.pkl','rb')) for s in seeds]; assert all((a==te).all() for a,_ in N); nn=np.mean([p for _,p in N],0); ex=[]
    for s in tfs: a,p=pickle.load(open(f'p_tf_{i}_{s}.pkl','rb')); assert (a==te).all(); ex.append(p)
    g=np.exp(lg-lg.max()); g/=g.sum(); cols=[R.astype(float),(np.log(nn+1e-5)-np.log(g))[:,None]]+([(np.log(np.mean(ex,0)+1e-5)-np.log(g))[:,None]] if ex else []); return te,np.concatenate(cols,1),cnt,nn,(np.mean(ex,0) if ex else None)
W0=[1,.05]+[.05]*4+[.1,.3,.35,.35]
BIG=['Umma','Puzriš-Dagan','Girsu']
def zed(c,mu,sd,places): return np.c_[np.ones(len(c)),(c-mu)/sd,np.array([[z==b for b in BIG] for z in places],float)]
def second(P,te,free,g):
    """rows of the second pass, from the texts to be dated among themselves"""
    Z=prep(Xc,free).tocsr()[te]; return np.stack([shift(P,vol[te],g),spread(P,Z,g,3),spread(P,Z,g,8)],1)
def job(a): i,cols,A,Z,y0,f=a; t=f!=i; w=fitw(A[t][:,cols],Z[t],y0[t],np.r_[W0,[.1]*9][cols] if A.shape[1]>10 else np.array(W0)[cols]); return i,apply(A[~t][:,cols],Z[~t],w)
def level(P,yt,want=.8):
    """chance level whose central range holds the true year `want` of the time"""
    c=P.cumsum(1); best=None
    for a in np.arange(.3,.99,.01):
        lo,hi=ends(P,a); v=np.mean((lo<=yt)&(yt<=hi)); 
        if best is None or abs(v-want)<abs(best[1]-want): best=(a,v)
    return best
def ends(P,a): c=P.cumsum(1); return Y[(c<(1-a)/2).sum(1).clip(0,len(Y)-1)],Y[(c<(1+a)/2).sum(1).clip(0,len(Y)-1)]
if __name__=='__main__':
    seeds=eval(sys.argv[1]); tfs=eval(sys.argv[2]); L=[load(i,seeds,tfs) for i in range(5)]; te=np.concatenate([l[0] for l in L]); f=np.concatenate([[i]*len(l[0]) for i,l in enumerate(L)]); A=np.concatenate([l[1] for l in L]); cnt=np.concatenate([l[2] for l in L]); mu,sd=cnt.mean(0),cnt.std(0); Z=zed(cnt,mu,sd,city[te]); yt=y[te]; y0=yt-Y[0]; g=np.bincount(y0,minlength=len(Y))@L15; g/=g.sum(); k=A.shape[1]
    nn=np.concatenate([l[3] for l in L]); print('nets',score(yt,med(nn)),round(logp(nn,yt),3))
    if tfs: t=np.concatenate([l[4] for l in L]); print('transformer',score(yt,med(t)),round(logp(t,yt),3)); print('mean of both',score(yt,med(nn+t)),round(logp((nn+t)/2,yt),3))
    with Pool(4) as pool:
        def cv(A,cols):
            P=np.zeros((len(te),len(Y)))
            for i,p in pool.imap_unordered(job,[(i,cols,A,Z,y0,f) for i in range(5)]): P[f==i]=p
            return P
        P1=cv(A,list(range(k))); print('first pass',score(yt,med(P1)),round(logp(P1,yt),3),flush=True); B=np.concatenate([second(P1[f==i],te[f==i],split(i)[2],g) for i in range(5)]); A2=np.concatenate([A,B],1)
        for name,c in(('+volume',[k]),('+near',[k+1,k+2]),('+both',[k,k+1,k+2])): P2=cv(A2,list(range(k))+c); print('second pass',name,score(yt,med(P2)),round(logp(P2,yt),3),flush=True)
    a,v=level(P2,yt); lo,hi=ends(P2,a); print('80% level',round(a,2),'holds',round(v,3),'median width',np.median(hi-lo),'| 95% level',[round(x,3) for x in level(P2,yt,.95)])
    w1=fitw(A,Z,y0,np.array(W0)[:k]); w2=fitw(A2,Z,y0,np.r_[W0[:k],.1,.1,.1]); pickle.dump(dict(te=te,f=f,P1=P1,P2=P2,w1=w1,w2=w2,mu=mu,sd=sd,g=g,a80=a,a95=level(P2,yt,.95)[0],seeds=seeds,tfs=tfs),open('joined.pkl','wb'))
    for z,n in C.Counter(city[te]).most_common(9): q=city[te]==z; print(z or '?',score(yt[q],med(P2)[q]))
