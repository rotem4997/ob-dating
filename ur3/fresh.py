"""Texts on CDLI today that the 2021 dump lacks, and texts without any year in 2021. Dates are put aside in a separate file, unread."""
import json,pickle,re,collections as C; from prep import strip,year
old=pickle.load(open('docs.pkl','rb')); U,T=pickle.load(open('ur.pkl','rb')); new={};sealed={};n=C.Counter()
for l in open('ur.ndjson'):
    if not l.strip(): continue
    r=json.loads(l); p='%06d'%r['id']; atf=(r.get('inscription') or {}).get('atf') or ''
    if not atf: n['no text']+=1; continue
    keep,gone=strip([x.rstrip('\r') for x in atf.split('\n')]); 
    if not keep: n['nothing left']+=1; continue
    pub=next((x for x in r.get('publications') or [] if x.get('publication_type')=='primary'),None); vol=((pub or {}).get('publication') or {}).get('designation') or 'M:'+re.sub(r'[\d,].*','',r.get('museum_no') or '').strip()
    prov=(r.get('provenience') or {}); city=re.sub(r' \(.*','',prov.get('provenience','') if isinstance(prov,dict) else str(prov))
    kind='text added since 2021' if p not in T else ('no year in 2021' if p in old and old[p]['y'] is None and not re.search('[A-Za-z]',old[p]['raw']) else 'known')
    n[kind]+=1
    if kind!='known': new[p]=dict(kind=kind,vol=vol,city=city if city!='uncertain' else '',lines=keep,nmu=len(gone),in_catalogue=p in U); sealed[p]=r.get('dates_referenced')
pickle.dump(new,open('fresh.pkl','wb')); pickle.dump(sealed,open('fresh_dates_UNREAD.pkl','wb')); print(n); print('places',C.Counter(d['city'] for d in new.values() if d['kind']!='no year in 2021').most_common(8)); print('volumes of added texts',C.Counter(d['vol'] for d in new.values() if d['kind']!='no year in 2021').most_common(12))
print('with a removed line',C.Counter((d['kind'],d['nmu']>0) for d in new.values()))
