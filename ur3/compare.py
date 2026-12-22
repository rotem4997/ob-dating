"""The methods we compare with, on the same split: typical year of the place, ordinary text classifier, ProsopyEstimation (code unchanged)."""
import sys,pickle,re,collections as C,numpy as np,pandas as pd
from pipe import *; import m1; from sklearn.feature_extraction.text import TfidfVectorizer
sys.path[:0]=['ProsopyEstimation/scripts']; from yellow_pages import YellowPages; from estimation import estimate_date
from rival import lexicon,persons
def place(tr,te):
    g=np.median(y[tr]); v={c:np.median(y[tr][city[tr]==c]) for c in set(city[te]) if c and (city[tr]==c).sum()>=5}; return np.array([v.get(c,g) for c in city[te]]).astype(int)
def ordinary(tr,te):
    K=lambda r:[m1.tok(D[ps[i]]) for i in r]; v=TfidfVectorizer(analyzer=lambda d:d,min_df=3,sublinear_tf=True,dtype=np.float32); A=v.fit_transform(K(tr)); B=v.transform(K(te)); return m1.proba(B,m1.softmax(A,lap(1.5)[y[tr]-Y[0]],.3)),m1.proba(B,m1.softmax(A,np.eye(len(Y))[y[tr]-Y[0]],1.))
def theirs(tr,te,mode,L):
    pp={i:sorted(persons(D[ps[i]],L)) for i in np.r_[tr,te]}; key=lambda i,x:x+('@'+city[i] if mode else ''); Z=pd.DataFrame([(ps[i],key(i,x),-y[i]) for i in tr for x in pp[i]],columns=['Tablet ID','PID','Split_Julian_dates']); Z['ind.Name']='x'; Z['Role']='x'; yp=YellowPages(Z); out=np.full(len(te),np.nan)
    for n,i in enumerate(te):
        r=estimate_date(pd.DataFrame({'PID':[key(i,x) for x in pp[i]]}),yp,max_active_years=17)
        if r[0] is not None: out[n]=-abs(r[0]+r[1])/2
    return out
def go(a):
    i,k=a; tr,te,free=split(i)
    if k=='place': r=place(tr,te)
    elif k=='ordinary': r=ordinary(tr,te)
    else: r=theirs(tr,te,k=='theirs+place',lexicon([D[ps[j]] for j in free]))
    return i,k,te,r
if __name__=='__main__':
    folds=eval(sys.argv[1]); R={}
    with Pool(int(sys.argv[2])) as pool:
        for i,k,te,r in pool.imap_unordered(go,[(i,k) for k in('ordinary','theirs','theirs+place','place') for i in folds]): R[i,k]=(te,r)
    for i in folds: pickle.dump({k:R[i,k] for k in('place','ordinary','theirs','theirs+place')},open(f'c_{i}.pkl','wb'))
    if 'lock' not in folds:
        yy=np.concatenate([y[R[i,'place'][0]] for i in folds])
        for k in('place','theirs','theirs+place'): v=np.concatenate([R[i,k][1] for i in folds]).astype(float); ok=~np.isnan(v); print(k,'dated',ok.sum(),'of',len(ok),score(yy[ok],v[ok]))
        for n in(0,1): P=np.concatenate([R[i,'ordinary'][1][n] for i in folds]); print('ordinary',('smoothed','plain')[n],score(yy,med(P)),round(logp(P,yy),3))
