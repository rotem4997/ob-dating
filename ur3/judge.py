"""Verdict on the locked test. Reads the years of the locked volumes, so it runs once, after everything else is fixed. With 'dev' it rehearses on development."""
import sys,pickle,re,collections as C,numpy as np
from pipe import *; from join import *; TRUE=pickle.load(open('meta.pkl','rb'))['y']
def counts_near(te,others):
    """largest cosine between plain counts (words, neighbouring pairs, whole lines) and any text of `others`"""
    keep=np.array([not re.match(r'^(n|M|D|MD|A):',x) and '>' not in x for x in m['voc']]); Q=X[:,np.where(keep)[0]].copy(); Q.data=np.round(np.exp(Q.data-1)); n=np.sqrt(np.asarray(Q.multiply(Q).sum(1)).ravel()); n[n==0]=1; Q=(sp.diags(1/n)@Q).tocsr(); A=Q[others].T.tocsc(); return np.concatenate([(Q[te[a:a+400]]@A).max(1).toarray().ravel() for a in range(0,len(te),400)])
def king(i): return bool(re.search(r'(szul-gi|amar-\{d\}suen|szu-\{d\}suen|i-bi2-\{d\}suen)( |/)+(nita |lugal |dingir |lugal$)','/'.join(l[2:] if l.startswith('S ') else l for l in D[ps[i]]['lines'])))
def boot(d,v,n=2000):
    """95% interval of a mean, resampling volumes"""
    rng=np.random.default_rng(0); u,g=np.unique(v,return_inverse=True); s=np.bincount(g,d); c=np.bincount(g); b=rng.integers(0,len(u),(n,len(u))); return np.quantile(s[b].sum(1)/c[b].sum(1),[.025,.975]).round(2)
def ratio(a,b,v,n=2000):
    rng=np.random.default_rng(0); u,g=np.unique(v,return_inverse=True); sa,sb=np.bincount(g,a),np.bincount(g,b); q=rng.integers(0,len(u),(n,len(u))); return np.quantile(sa[q].sum(1)/sb[q].sum(1),[.025,.975]).round(3)
def verdict(te,P,base,J,dup,noplace=None):
    yt=TRUE[te]; v=vol[te]; ours=med(P); lo,hi=ends(P,J['a80']); l2,h2=ends(P,J['a95'])
    for name,k in(('MAIN (near repeats left out)',~dup),('near repeats only',dup),('everything',np.ones(len(te),bool))):
        if k.sum()<30: continue
        e=abs(ours-yt)[k]; print('\n##',name,k.sum(),'texts,',len(set(v[k])),'volumes'); print('ours          ',score(yt[k],ours[k]),'within 1',np.mean(e<=1).round(3),'within 10',np.mean(e<=10).round(3),'log',round(logp(P[k],yt[k]),3))
        if noplace is not None: print('ours, no place',score(yt[k],med(noplace)[k]))
        print('80% range holds',np.mean((lo<=yt)&(yt<=hi),where=k).round(3),'median width',np.median((hi-lo)[k]),'| 95% range holds',np.mean((l2<=yt)&(yt<=h2),where=k).round(3),'median width',np.median((h2-l2)[k]))
        for b in('place','ordinary','plain','theirs','theirs+place'):
            r=base[b]; ok=k&~np.isnan(r); a,z=abs(ours-yt)[ok],abs(r-yt)[ok]; print(f'{b:13s}',score(yt[ok],r[ok]),'| ours on the same',score(yt[ok],ours[ok]),'| ratio',round(a.mean()/z.mean(),3),ratio(a,z,v[ok]),'gain',round((z-a).mean(),2),boot(z-a,v[ok]))
        kg=np.array([king(i) for i in te]); print('seal names a king',(kg&k).sum(),score(yt[kg&k],ours[kg&k])); print('no king          ',score(yt[~kg&k],ours[~kg&k])); c=city[te]
        for z,n in C.Counter(c[k]).most_common(9): q=k&(c==z); print('  ',z or 'place unknown',score(yt[q],ours[q]),'| typical year of the place',score(yt[q],base['place'][q]))
        ch=np.array([P[j,abs(Y-ours[j])<=2].sum() for j in range(len(te))])
        for a,b in((.9,1.01),(.8,.9),(.6,.8),(.4,.6),(0,.4)): q=k&(ch>=a)&(ch<b); print('  chance within 2 years',a,'-',min(b,1),score(yt[q],ours[q])) if q.sum()>5 else None
def bases(i):
    c=pickle.load(open(f'c_{i}.pkl','rb')); return c['place'][0],{'place':c['place'][1].astype(float),'ordinary':med(c['ordinary'][1][0]).astype(float),'plain':med(c['ordinary'][1][1]).astype(float),'theirs':c['theirs'][1],'theirs+place':c['theirs+place'][1]}
if __name__=='__main__':
    J=pickle.load(open('joined.pkl','rb'))
    if sys.argv[1]=='dev':
        B=[bases(i) for i in range(5)]; te=np.concatenate([b[0] for b in B]); assert (te==J['te']).all(); base={k:np.concatenate([b[1][k] for b in B]) for k in B[0][1]}; dup=np.concatenate([counts_near(b[0],split(i)[2]) for i,b in enumerate(B)])>=.95; verdict(te,J['P2'],base,J,dup)
    if sys.argv[1]=='lock':
        te,base=bases('lock'); Q=pickle.load(open('lock_final.pkl','rb')); assert (te==Q['te']).all(); verdict(te,Q['P'],base,J,counts_near(te,split('lock')[2])>=.95,Q['noplace'])
