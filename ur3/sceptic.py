"""After the verdict: does the locked result depend on look-alikes, on leftover year-name lines, or on long texts? Nothing is tuned here."""
import pickle,re,collections as C,numpy as np; from judge import *; from sklearn.feature_extraction.text import TfidfVectorizer; from sklearn.linear_model import LogisticRegression
te,base=bases('lock'); Q=pickle.load(open('lock_final.pkl','rb')); P=Q['P']; yt=TRUE[te]; ours=med(P); q=counts_near(te,split('lock')[2]); v=vol[te]
def show(n,k):
    r=base['theirs']; ok=k&~np.isnan(r); print(f'{n:44s}',score(yt[k],ours[k]),'| ordinary',abs(base['ordinary']-yt)[k].mean().round(2),'| names (theirs)',abs(r-yt)[ok].mean().round(2),'ours same',abs(ours-yt)[ok].mean().round(2))
for a,b in((0,.3),(.3,.5),(.5,.7),(.7,.8),(.8,.95),(.95,1.1)): show(f'likeness to nearest known text {a}-{b}',(q>=a)&(q<b))
show('likeness below .8',q<.8); show('likeness below .5',q<.5)
gone=C.Counter(re.sub(r'^mu ','',l) for d in D.values() if not d['lock'] for l in d['gone'] if l.startswith('mu ') and not l.endswith('-sze3')); keep=C.Counter(l for d in D.values() if not d['lock'] for l in d['lines'] if not l.startswith('S ')); rng=np.random.default_rng(0); kl=list(keep); G=list(gone); s=[kl[i] for i in rng.choice(len(kl),60000,replace=False)]
tv=TfidfVectorizer(token_pattern=r'\S+',ngram_range=(1,2),min_df=2,lowercase=False,sublinear_tf=True); X1=tv.fit_transform(G+s); m1_=LogisticRegression(C=5,max_iter=300,class_weight='balanced').fit(X1,[1]*len(G)+[0]*len(s))
L=[(n,l) for n,i in enumerate(te) for l in D[ps[i]]['lines'] if not l.startswith('S ')]; pr=m1_.predict_proba(tv.transform([l for _,l in L]))[:,1]; worst=np.zeros(len(te)); np.maximum.at(worst,[n for n,_ in L],pr); main=q<.95
show('no line above .5 (looks like a year name)',main&(worst<.5)); show('no line above .3',main&(worst<.3)); show('some line above .9',main&(worst>.9))
print('suspicious lines in texts where we are confident and exactly right:'); ch=np.array([P[j,abs(Y-ours[j])<=2].sum() for j in range(len(te))]); c=C.Counter(l for (n,l),p in zip(L,pr) if p>.8 and ch[n]>.6 and main[n]); print(c.most_common(70))
nl=np.array([len(D[ps[i]]['lines']) for i in te])
for a,b in((1,4),(4,8),(8,15),(15,40),(40,9999)): show(f'lines {a}-{b-1}',main&(nl>=a)&(nl<b))
u=C.Counter(v[main]); big=u.most_common(8); print('largest volumes',[(z,n,abs(ours-yt)[main&(v==z)].mean().round(2)) for z,n in big]); show('without the 8 largest volumes',main&~np.isin(v,[z for z,_ in big]))
pv=np.array([abs(ours-yt)[main&(v==z)].mean() for z in u]); po=np.array([abs(base['ordinary']-yt)[main&(v==z)].mean() for z in u]); n5=np.array([u[z] for z in u])>=5; print('volumes with 5 or more texts',n5.sum(),'ours better than ordinary in',(pv<po)[n5].sum(),'equal',(pv==po)[n5].sum())
