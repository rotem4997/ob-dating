"""Second and third test: tablets without a year in 2021 that have one exact year on CDLI today, and texts added since 2021.
Stages: base (the methods we compare with, taught on the same 2021 texts; no date of a new text is read), near (likeness to any 2021 text), score (opens the dates; runs once, after fresh_estimates.pkl is saved)."""
import sys,pickle,re,collections as C,numpy as np,scipy.sparse as sp,pandas as pd
from multiprocessing import Pool
import final; final.load(); m=final.m; y,vol,city,tr,te,free=final.y,final.vol,final.city,final.tr,final.te,final.free; docs=[dict(lines=l,city=c) for l,c in zip(m['lines'],m['city'])]; ps=m['ps']
from net import *; from judge import boot,ratio
def base_job(k):
    if k=='place': g=np.median(y[tr]); v={c:np.median(y[tr][city[tr]==c]) for c in set(city[te]) if c and (city[tr]==c).sum()>=5}; return k,np.array([v.get(c,g) for c in city[te]]).astype(int)
    if k=='ordinary':
        import m1; from sklearn.feature_extraction.text import TfidfVectorizer
        K=lambda r:[m1.tok(docs[i]) for i in r]; v=TfidfVectorizer(analyzer=lambda d:d,min_df=3,sublinear_tf=True,dtype=np.float32); A=v.fit_transform(K(tr)); B=v.transform(K(te)); return k,(m1.proba(B,m1.softmax(A,lap(1.5)[y[tr]-Y[0]],.3)),m1.proba(B,m1.softmax(A,np.eye(len(Y))[y[tr]-Y[0]],1.)))
    sys.path[:0]=['ProsopyEstimation/scripts']; from yellow_pages import YellowPages; from estimation import estimate_date; from rival import lexicon,persons
    L=lexicon([docs[j] for j in free]); mode=k=='theirs+place'; pp={i:sorted(persons(docs[i],L)) for i in np.r_[tr,te]}; key=lambda i,x:x+('@'+city[i] if mode else '')
    Z=pd.DataFrame([(ps[i],key(i,x),-y[i]) for i in tr for x in pp[i]],columns=['Tablet ID','PID','Split_Julian_dates']); Z['ind.Name']='x'; Z['Role']='x'; yp=YellowPages(Z); out=np.full(len(te),np.nan)
    for n,i in enumerate(te):
        r=estimate_date(pd.DataFrame({'PID':[key(i,x) for x in pp[i]]}),yp,max_active_years=17)
        if r[0] is not None: out[n]=-abs(r[0]+r[1])/2
    return k,out
def near():
    X=final.X; keep=np.array([not re.match(r'^(n|M|D|MD|A):',x) and '>' not in x for x in m['voc']]); Q=X[:,np.where(keep)[0]].copy(); Q.data=np.round(np.exp(Q.data-1)); n=np.sqrt(np.asarray(Q.multiply(Q).sum(1)).ravel()); n[n==0]=1; Q=(sp.diags(1/n)@Q).tocsr(); A=Q[free].T.tocsc(); return np.concatenate([(Q[te[a:a+400]]@A).max(1).toarray().ravel() for a in range(0,len(te),400)])
if __name__=='__main__':
    if sys.argv[1]=='base':
        with Pool(4) as p: R=dict(p.imap_unordered(base_job,['theirs','theirs+place','ordinary','place'])); 
        pickle.dump((te,R),open('fresh_base.pkl','wb')); print('dated by names',(~np.isnan(R['theirs'])).sum(),'of',len(te))
    if sys.argv[1]=='near': q=near(); pickle.dump((te,q),open('fresh_near.pkl','wb')); print('near repeats',(q>=.95).sum())
    if sys.argv[1]=='score':
        from prep import year; from judge import king; from join import ends
        E=pickle.load(open('fresh_estimates.pkl','rb')); P=E['P']; kind=np.array(E['kind']); _,R=pickle.load(open('fresh_base.pkl','rb')); _,q=pickle.load(open('fresh_near.pkl','rb')); J=pickle.load(open('joined.pkl','rb')); assert E['ps']==[ps[i] for i in te]
        S=pickle.load(open('fresh_dates_UNREAD.pkl','rb')); t=[year(S[p]) for p in E['ps']]; yt=np.array([v if v is not None and Y[0]<=v<=Y[-1] else 0 for v in t]); has=yt<0; print('new texts',len(yt),'with one exact year today',C.Counter(kind[has])); print('exact but outside the span of the model',sum(v is not None and not Y[0]<=v<=Y[-1] for v in t)); v=vol[te]; ours=med(P); lo,hi=ends(P,J['a80']); l2,h2=ends(P,J['a95']); dup=q>=.95; kg=np.array([bool(re.search(r'(szul-gi|amar-\{d\}suen|szu-\{d\}suen|i-bi2-\{d\}suen)( |/)+(nita |lugal |dingir |lugal$)','/'.join(l[2:] if l.startswith('S ') else l for l in docs[i]['lines']))) for i in te]); F=pickle.load(open('fresh.pkl','rb')); cut=np.array([F[p]['nmu']>0 for p in E['ps']])
        base={'place':R['place'].astype(float),'ordinary':med(R['ordinary'][0]).astype(float),'plain':med(R['ordinary'][1]).astype(float),'theirs':R['theirs'],'theirs+place':R['theirs+place']}; pickle.dump(dict(ps=E['ps'],kind=kind,true=yt,ours=ours,lo=lo,hi=hi,l2=l2,h2=h2,near=q,vol=v,city=city[te],king=kg,base=base),open('fresh_scored.pkl','wb'))
        for kd in('no year in 2021','text added since 2021'):
            for nm,k in((kd+', near repeats left out',has&(kind==kd)&~dup),(kd+', near repeats only',has&(kind==kd)&dup)):
                if k.sum()<20: print('\n##',nm,k.sum(),'texts: too few'); continue
                e=abs(ours-yt)[k]; print('\n##',nm,k.sum(),'texts,',len(set(v[k])),'volumes'); print('ours         ',score(yt[k],ours[k]),'within 1',np.mean(e<=1).round(3),'within 10',np.mean(e<=10).round(3),'log',round(logp(P[k],yt[k]),3)); print('80% range holds',np.mean((lo<=yt)&(yt<=hi),where=k).round(3),'median width',np.median((hi-lo)[k]),'| 95% range holds',np.mean((l2<=yt)&(yt<=h2),where=k).round(3),'median width',np.median((h2-l2)[k]))
                for b,r in base.items(): ok=k&~np.isnan(r); a,z=abs(ours-yt)[ok],abs(r-yt)[ok]; print(f'{b:13s}',score(yt[ok],r[ok]),'| ours on the same',score(yt[ok],ours[ok]),'| ratio',round(a.mean()/z.mean(),3),ratio(a,z,v[ok]),'gain',round((z-a).mean(),2),boot(z-a,v[ok]))
                for z,w in(('seal names a king',kg),('no king',~kg),('a date line was removed',cut),('no date line removed',~cut)): print(z,score(yt[k&w],ours[k&w])) if (k&w).sum()>5 else print(z,(k&w).sum())
                for z,n in C.Counter(city[te][k]).most_common(7): w=k&(city[te]==z); print('  ',z or 'place unknown',score(yt[w],ours[w]),'| place alone',score(yt[w],base['place'][w]))
                for z,n in C.Counter(v[k]).most_common(8): w=k&(v==z); print('  vol',z,score(yt[w],ours[w]))
                ch=np.array([P[j,abs(Y-ours[j])<=2].sum() for j in range(len(te))])
                for a,b in((.8,1.01),(.6,.8),(.4,.6),(0,.4)): w=k&(ch>=a)&(ch<b); print('  chance within 2 years',a,'-',min(b,1),score(yt[w],ours[w])) if w.sum()>5 else None
