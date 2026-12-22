"""Joins the evidence rows and the networks; a second pass lets hidden texts inform each other through their own estimates (no dates used)."""
from net import *; from scipy.optimize import minimize; from multiprocessing import Pool; import collections as C
L10,L15=lap(1.),lap(1.5)
def fitw(X,Z,y0,w0,l2=1e-3,it=60,T=None):
    T=L15[y0] if T is None else T; k=X.shape[1]; q=Z.shape[1]; s=np.zeros((q,k)); s[0]=w0
    def g(w):
        w=w.reshape(q,k); V=Z@w; L=np.einsum('nk,nky->ny',V,X); m=L.max(1,keepdims=True); P=np.exp(L-m); z=P.sum(1,keepdims=True); P/=z; loss=-(T*(L-m-np.log(z))).sum(1).mean(); G=Z.T@np.einsum('nky,ny->nk',X,(P-T)/len(X)); d=w-s; return loss+l2*(d**2).sum(),(G+2*l2*d).ravel()
    return minimize(g,s.ravel(),jac=True,method='L-BFGS-B',options=dict(maxiter=it)).x.reshape(q,k)
def apply(X,Z,w): L=np.einsum('nk,nky->ny',Z@w,X); P=np.exp(L-L.max(1,keepdims=True)); return P/P.sum(1,keepdims=True)
def shift(P,grp,g,a=20,t=.5,it=15):
    """prior of each volume, estimated from its own texts' estimates"""
    out=np.zeros_like(P)
    for z in set(grp):
        k=np.where(grp==z)[0]; pi=g.copy()
        if len(k)>1:
            for _ in range(it): q=P[k]*(pi/g)**t; q/=q.sum(1,keepdims=True); pi=(q.sum(0)@L10+a*g)/(len(k)+a)
        out[k]=np.log(pi/g)
    return out
def spread(P,S,g,pw,n=40,a0=.25):
    """near hidden texts, each with its own estimate"""
    out=np.zeros_like(P)
    for s in range(0,len(P),500):
        M=(S[s:s+500]@S.T).toarray(); M[np.arange(len(M)),s+np.arange(len(M))]=0; k=min(n,M.shape[1]-1); top=np.argpartition(-M,k,1)[:,:k]; w=np.take_along_axis(M,top,1)**pw; q=np.einsum('nk,nky->ny',w,P[top]); a=a0**pw; out[s:s+500]=np.log((q@L10+a*g)/(w.sum(1,keepdims=True)+a)/g)
    return out
