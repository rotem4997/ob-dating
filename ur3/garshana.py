"""The published setting of Hearne et al. 2017 (FLAIRS): the Garshana archive, random split, share of tablets put in exactly the right year.
Their paper reports 45-55% for shared names and 78.8-84.2% for standard classifiers; the unit is not stated in the abstract, so shared names are counted here too, to see whether the numbers match."""
import sys,pickle,numpy as np,collections as C; from multiprocessing import Pool; from net import *; import final; final.load(); m=final.m; X,Xc,y,vol,city,free=final.X,final.Xc,final.y,final.vol,final.city,final.free
import rows3; from pipe import MIX; from sklearn.utils.extmath import randomized_svd
D=pickle.load(open('docs.pkl','rb')); ps=m['ps']; G=np.array([i for i in free if city[i]=='Garšana' and ps[i] in D and D[ps[i]]['y'] is not None and y[i]<0]); part=np.random.default_rng(1).permutation(len(G))%5
def nm(i): return set(rows3.names(dict(lines=m["lines"][i])))
def job(a):
    kind,k,s=a; te=G[part==k]; tr=np.setdiff1d(np.where(y<0)[0],te)
    if kind=='net': kw=MIX[s%len(MIX)]; Z=prep(Xc,free)[free]; U,S,V=randomized_svd(Z,(128,192,160,128)[s%4],n_iter=3,random_state=s); W=(V.T*S).astype(np.float32); return a,fit(Xc,y,vol,tr,te,seed=s,ret=False,init=W/W.std()*.05,**kw)[:,0]
    if kind=='rows': rows3.X=X; rows3.Xc=Xc; rows3.y=y; rows3.city=city; rows3.N=[rows3.names(dict(lines=l)) for l in m['lines']]; return a,rows3.rows(tr,te)
    g=G[part!=k]; 
    if kind=='count':
        N={i:nm(i) for i in np.r_[g,te]}; out=[]
        for i in te:
            c=[(len(N[i]&N[j]),y[j]) for j in g]; b=max(x for x,_ in c); out.append(C.Counter(v for x,v in c if x==b).most_common(1)[0][0])
        return a,np.array(out)
    if kind=='votes':
        N={i:nm(i) for i in np.r_[g,te]}; out=[]
        for i in te:
            c=C.Counter()
            for j in g: c[y[j]]+=len(N[i]&N[j])
            out.append(c.most_common(1)[0][0])
        return a,np.array(out)
    from sklearn.linear_model import LogisticRegression; from sklearn.svm import LinearSVC; from sklearn.ensemble import RandomForestClassifier; Z=prep(X,g).tocsr(); M=dict(logistic=LogisticRegression(C=30,max_iter=400),svm=LinearSVC(C=1),forest=RandomForestClassifier(400,random_state=0))[kind]; return a,M.fit(Z[g],y[g]).predict(Z[te])
if __name__=='__main__':
    import os; print(len(G),'dated Garshana texts'); R={}
    for np_,jobs in((3,[(k,i,0) for k in('count','votes','logistic','svm','forest') for i in range(5)]+[('net',i,s) for s in range(2) for i in range(5)]),(2,[('rows',i,0) for i in range(5)])):
        jobs=[j for j in jobs if not os.path.exists('g_%s_%d_%d.pkl'%j)]
        with Pool(np_,maxtasksperchild=1) as p:
            for a,r in p.imap_unordered(job,jobs): pickle.dump(r,open('g_%s_%d_%d.pkl'%a,'wb')); print(a,flush=True)
    for k in('count','votes','logistic','svm','forest','rows'):
        for i in range(5): R[k,i,0]=pickle.load(open('g_%s_%d_0.pkl'%(k,i),'rb'))
    for i in range(5):
        for s in range(2): R['net',i,s]=pickle.load(open('g_net_%d_%d.pkl'%(i,s),'rb'))
    for k in('count','votes','logistic','svm','forest'): e=np.concatenate([abs(R[k,i,0]-y[G[part==i]]) for i in range(5)]); print(k,'exact year',np.mean(e==0).round(3),'within 1',np.mean(e<=1).round(3),'mean',e.mean().round(2))
    from stack3 import *; from join import zed; J=pickle.load(open('joined.pkl','rb')); E=[];X0=[];E2=[]
    for i in range(5):
        te=G[part==i]; Rw,cnt,lg=R['rows',i,0]; nn=(R['net',i,0]+R['net',i,1])/2; g0=np.exp(lg-lg.max()); g0/=g0.sum(); A=np.concatenate([Rw.astype(float),(np.log(nn+1e-5)-np.log(g0))[:,None]],1); P=apply(A,zed(cnt,J['mu'],J['sd'],city[te]),J['w1']); yt=y[te]; E.append(abs(med(P)-yt)); X0.append(abs(Y[P.argmax(1)]-yt)); E2.append(abs(Y[nn.argmax(1)]-yt))
    for n,e in(('ours, middle estimate',E),('ours, likeliest year',X0),('networks alone, likeliest year',E2)): e=np.concatenate(e); print(n,'exact year',np.mean(e==0).round(3),'within 1',np.mean(e<=1).round(3),'mean',e.mean().round(2))
