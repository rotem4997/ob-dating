"""Network over the features of a text with two heads: (1) a year classifier, (2) a memory of dated texts, trained with the text's own volume masked."""
import sys,time,pickle,numpy as np,scipy.sparse as sp,torch,torch.nn as nn,torch.nn.functional as F
from feat import Y,GAP
torch.set_num_threads(1)
def lap(h): S=np.exp(-GAP/h); return S/S.sum(1,keepdims=True)
def flat(X,r):
    """rows r of a CSR matrix as (indices, offsets, weights)"""
    a,b=X.indptr[r],X.indptr[r+1]; n=b-a; i=np.repeat(a-np.r_[0,n.cumsum()[:-1]],n)+np.arange(n.sum()); return X.indices[i],np.r_[0,n.cumsum()[:-1]],X.data[i]
class Net(nn.Module):
    def __init__(s,n,d=256,h=512,k=128,drop=.5,init=None):
        super().__init__(); s.e=nn.EmbeddingBag(n,d,mode='sum',sparse=True); nn.init.normal_(s.e.weight,0,.05)
        if init is not None: s.e.weight.data[:,:init.shape[1]]=torch.from_numpy(init)
        s.n=nn.LayerNorm(d); s.l=nn.Linear(d,h); s.o=nn.Linear(h,len(Y)); s.q=nn.Linear(h,k); s.d=nn.Dropout(drop); s.t=nn.Parameter(torch.tensor(2.3)); s.g=nn.Parameter(torch.tensor(.5))
    def forward(s,i,o,w): h=torch.relu(s.l(s.d(s.n(s.e(i,o,per_sample_weights=w))))); return s.o(s.d(h)),F.normalize(s.q(h),dim=1)
def prep(X,tr):
    """tf-idf from the training texts; features seen in fewer than two of them are dropped"""
    df=np.asarray((X[tr]>0).sum(0)).ravel(); idf=np.where(df>=2,np.log((len(tr)+1)/(df+1))+1,0).astype(np.float32); Z=X.multiply(idf[None]).tocsr().astype(np.float32); Z.eliminate_zeros(); n=np.sqrt(np.asarray(Z.multiply(Z).sum(1)).ravel()); n[n==0]=1; return sp.diags(1/n).astype(np.float32)@Z
def fit(X,y,vol,tr,te,seed=0,ep=10,fd=.3,sm=1.5,bs=256,lr=4e-3,ret=True,verbose=False,**kw):
    """probabilities for the texts te, from the texts tr (indices)"""
    torch.manual_seed(seed); rng=np.random.default_rng(seed); Z=prep(X,tr).tocsr(); Z.sort_indices(); net=Net(X.shape[1],**kw); S=torch.from_numpy(lap(sm).astype(np.float32)); yt=torch.from_numpy(y[tr]-Y[0]); T=S[yt]; _,v=np.unique(vol[tr],return_inverse=True); v=torch.from_numpy(v); one=F.one_hot(yt,len(Y)).float()
    sparse=torch.optim.SparseAdam([net.e.weight],lr=lr); dense=torch.optim.AdamW([p for n,p in net.named_parameters() if n!='e.weight'],lr=lr/2,weight_decay=.02); N=len(tr); steps=ep*(N//bs)+1; sch=[torch.optim.lr_scheduler.OneCycleLR(o,m,total_steps=steps,pct_start=.2) for o,m in((sparse,lr),(dense,lr/2))]
    def run(r): i,o,w=flat(Z,r); return torch.from_numpy(i.astype(np.int64)),torch.from_numpy(o.astype(np.int64)),torch.from_numpy(w.copy())
    def bank():
        net.eval()
        with torch.no_grad(): M=torch.cat([net(*run(tr[a:a+2000]))[1] for a in range(0,N,2000)])
        net.train(); return M
    def recall(q,M,mask=None):
        a=q@M.T*torch.exp(net.t)
        if mask is not None: a=a.masked_fill(mask,-1e9)
        return torch.softmax(a,1)@one@S
    M=None
    for e in range(ep):
        net.train(); o=rng.permutation(N)
        if ret and e==1: M=bank()
        for a in range(0,(N//bs)*bs,bs):
            b=o[a:a+bs]; i,f,w=run(tr[b]); w=w*(torch.rand(len(w))>fd)/(1-fd); L,q=net(i,f,w); b=torch.from_numpy(b); t=T[b]; loss=-(t*torch.log_softmax(L,1)).sum(1).mean()
            if M is not None: p=recall(q,M,v[b][:,None]==v[None]); lp=torch.log(p+1e-4); loss=.5*loss-.5*(t*lp).sum(1).mean()-(t*torch.log_softmax(L+net.g*lp,1)).sum(1).mean()
            sparse.zero_grad(); dense.zero_grad(); loss.backward(); sparse.step(); dense.step(); [s.step() for s in sch]
            if M is not None: M[b]=q.detach()
    net.eval()
    with torch.no_grad():
        M=bank() if ret else None; net.eval(); out=[]
        for a in range(0,len(te),1000):
            L,q=net(*run(te[a:a+1000])); p1=torch.softmax(L,1)
            if ret: p2=recall(q,M); p3=torch.softmax(L+net.g*torch.log(p2+1e-4),1); out.append(torch.stack([p1,p2,p3],1))
            else: out.append(p1[:,None])
    return torch.cat(out).numpy()
med=lambda P:Y[(P.cumsum(1)<.5).sum(1).clip(0,len(Y)-1)]
def score(y,m): e=abs(y-m); return f'n {len(e)} median {np.median(e):.0f} mean {e.mean():.3f} <=2 {np.mean(e<=2):.3f} <=5 {np.mean(e<=5):.3f}'
def logp(P,y): return np.log(P[np.arange(len(y)),y-Y[0]]+1e-6).mean()
def data():
    m=pickle.load(open('meta.pkl','rb')); return sp.load_npz('X.npz'),m
def with_city(X,city):
    """adds the place as a feature"""
    c=sorted(set(city)-{''}); ix={x:i for i,x in enumerate(c)}; r=[i for i,x in enumerate(city) if x]; return sp.hstack([X,sp.csr_matrix((np.ones(len(r),np.float32),(r,[ix[city[i]] for i in r])),(X.shape[0],len(c)))]).tocsr()
