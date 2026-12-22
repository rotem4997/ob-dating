"""List of Ur III tablets without one exact year in CDLI's catalogue, with the estimate, its range and how likely it is to be right. Tablets, tags, bullae and envelopes only; seals, bricks, literary and school texts are left out."""
import pickle,json,re,csv,collections as C,numpy as np; from net import *; from join import ends
E=pickle.load(open('fresh_estimates.pkl','rb')); at={p:i for i,p in enumerate(E['ps'])}; P=E['P']; J=pickle.load(open('joined.pkl','rb')); F=pickle.load(open('fresh.pkl','rb')); S=pickle.load(open('fresh_scored.pkl','rb')); yn={o[0] for o in pickle.load(open('yearname.pkl','rb'))}|set(pickle.load(open('yntable.pkl','rb'))); tr=pickle.load(open('traces.pkl','rb')) if __import__('os').path.exists('traces.pkl') else {}; ours=med(P); lo,hi=ends(P,J['a80']); l2,h2=ends(P,J['a95']); ch=np.array([P[j,abs(Y-ours[j])<=2].sum() for j in range(len(P))])
OK={'tablet','tablet & envelope','tag','bulla','envelope','sealing'}; KIND={'Administrative','Letter','Legal','Receipt','Business / Contracts','Account'}; rows=[]; n=C.Counter()
KING=[('Šulgi',2094,2047),('Amar-Suen',2046,2038),('Šū-Suen',2037,2029),('Ibbi-Suen',2028,2004)]
def reign(y): return next((k+' '+str(a-y+1) for k,a,b in KING if a>=y>=b),'')
for l in open('ur.ndjson'):
    if not l.strip(): continue
    r=json.loads(l); p='%06d'%r['id']
    if p not in F: continue
    i=at[p]
    if S['true'][i]<0: n['exact year on CDLI now']+=1; continue
    t=(r.get('artifact_type') or {}).get('artifact_type') if isinstance(r.get('artifact_type'),dict) else r.get('artifact_type'); g={(x.get('genre') or {}).get('genre','') for x in r.get('genres') or []}
    if t not in OK: n['not a tablet: '+str(t)]+=1; continue
    if not g&KIND or r.get('is_school_text'): n['other genre']+=1; continue
    if p in yn: n['year name readable']+=1; continue
    d=(r.get('dates_referenced') or '').strip(); k=re.match(r'(Ur-Namma|Šulgi|Amar-Suen|Šū-Suen|Ibbi-Suen)',d)
    pub=next((x for x in r.get('publications') or [] if x.get('publication_type')=='primary'),{}) or {}; name=((pub.get('publication') or {}).get('designation') or '')+' '+str(pub.get('exact_reference') or '')
    w=sum(len(x.split()) for x in F[p]['lines']); rows.append(dict(cdli='P'+p,publication=name.strip() or r.get('designation') or '',museum_no=r.get('museum_no') or '',place=F[p]['city'],catalogue_date=d if k else '',estimate_bce=-ours[i],estimate_as_year=reign(-ours[i]),earliest_80=-lo[i],latest_80=-hi[i],earliest_95=-l2[i],latest_95=-h2[i],chance_within_2_years=round(float(ch[i]),2),reliability='A' if ch[i]>=.8 else 'B' if ch[i]>=.6 else 'C' if ch[i]>=.4 else 'D',words=w,year_name_traces={'year name, whole or in part':'yes','"mu" with a break':'maybe'}.get(tr.get(p,('',))[0],'')))
print('left out',n.most_common(12)); print('listed',len(rows),'with a king or partial date in the catalogue',sum(r['catalogue_date']!='' for r in rows)); print(C.Counter(r['reliability'] for r in rows)); print(C.Counter(r['place'] for r in rows).most_common(12)); print('80% range at most 5 years',sum(r['earliest_80']-r['latest_80']<=5 for r in rows),'at most 10',sum(r['earliest_80']-r['latest_80']<=10 for r in rows)); print('traces',C.Counter((r['reliability'],r['year_name_traces']) for r in rows)); print('fewer than 5 words',sum(r['words']<5 for r in rows))
rows.sort(key=lambda r:-r['chance_within_2_years']); o=csv.DictWriter(open('undated_ur3.csv','w',newline='',encoding='utf-8-sig'),rows[0]); o.writeheader(); o.writerows(rows)
for r in rows[:12]: print(list(r.values()))
