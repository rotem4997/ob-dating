"""Applies the joined model to the locked volumes. Their years are blank here."""
from stack3 import *; import sys,pickle; sys.argv=['x']
import pipe_lock as q; from pipe_lock import *; from join import zed
J=pickle.load(open('joined.pkl','rb')); extend(); te0,(R,cnt,lg)=pickle.load(open('p_rows_lock2.pkl','rb')); N=[pickle.load(open(f'p_net_lock2_{s}.pkl','rb')) for s in J['seeds']]; assert all((a==te0).all() for a,_ in N); nn=np.mean([p for _,p in N],0); g0=np.exp(lg-lg.max()); g0/=g0.sum(); A=np.concatenate([R.astype(float),(np.log(nn+1e-5)-np.log(g0))[:,None]],1); Z=zed(cnt,J['mu'],J['sd'],q.city[te0]); n=len(te0)//2; Zt=prep(q.Xc,split('lock2')[2]).tocsr(); out=[]
for part in (slice(0,n),slice(n,2*n)):
    te=te0[part]; P1=apply(A[part],Z[part],J['w1']); B=np.stack([shift(P1,q.vol[te],J['g']),spread(P1,Zt[te],J['g'],3),spread(P1,Zt[te],J['g'],8)],1); out.append(apply(np.concatenate([A[part],B],1),Z[part],J['w2']))
assert (te0[:n]==LOCKED).all(); pickle.dump(dict(te=LOCKED,P=out[0],noplace=out[1]),open('lock_final.pkl','wb')); print('saved',out[0].shape,'typical estimate',np.median(med(out[0])))
