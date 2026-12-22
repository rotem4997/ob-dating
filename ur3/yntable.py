"""Year names of Ur III that can mean only one year, written out by hand, with room for spelling. Checked against 47,000 dated texts, then read on tablets the catalogue leaves without a year.
Names that fit two years (Urbilum, Shashrum, Harshi, Simurrum without a king) are not used."""
import pickle,json,re,csv,collections as C,numpy as np; from prep import strip
K=r'(\{ki\})?'
T=[(r'si-mu-r[ru]-?(ru-)?um'+K+r'( u3)? lu-lu-(bu|bum2|bu-um)'+K+r'.*(1\(u\) la2 1\(disz(@t)?\)|9\(disz\))-kam',2051),(r'^mu (\S+ )*?ki-masz'+K+r'( u3)?( hu-(ur5|mur)-ti'+K+r')? (ba|mu)-hul',2049),(r'ha-ar-szi'+K+r'( u3)? ki-masz',2047),(r'en \{d\}nanna masz2?-e( in| ba)?-?( ?i3)?-?pa3(-da)?$',2052),
(r'^mu \{d\}amar-\{d\}suen lugal(-am3)?$',2046),(r'gu-za(-mah)? \{d\}en-lil2(-la2)? (ba|in|mu)-dim2|gu-za sza3 hul2-la',2044),(r'en-mah-gal-an-na',2043),(r'en-unu6-gal',2042),(r'sza-asz-(szu2-)?ru(-um)?'+K+r' a-ra2 2\(disz\)-kam',2041),(r'hu-(uh2|uh|uh3|hu)-nu-ri'+K+r'.*hul',2040),(r'en(-nun-\S+)? eridu'+K+r'(-ga)? (ba|mu)(-a)?-hun|en-nun-e-',2039),(r'kar-zi-da(-ka)? ?(ba|mu)?',2038),
(r'^mu \{d\}szu-\{d\}suen lugal$',2037),(r'ma2(-dara3)?(-abzu)? ?\{d\}en-ki(-ka|-ke4)?( ba| mu| in)?-?(ab-)?du8|ma2-dara3-abzu',2036),(r's[iz]*-ma-num2?(-um)?'+K+r'( ba| mu)-hul',2035),(r'^mu (\{d\}szu-\{d\}suen lugal(-e| uri5\{ki\}-ma(-ke4)?)? )?bad3 mar-tu.* (ba|mu)-du3',2034),(r'na-ru2-a(-| )mah|na-ru2-mah|^mu na-ru2-a (ba|mu)-du3',2032),(r'ma-da za-ab-sza-li'+K+r'.*hul',2031),(r'ma2-gur8(-| )mah',2030),(r'e2 \{d\}szara2(-ka)?( sza3)? ?(umma'+K+r'(-ka)?)? ?(ba|mu)-du3',2029),
(r'^mu \{d\}i-bi2-\{d\}suen lugal$',2028),(r'en \{d\}inanna( unu\{ki\}(-ga|-ka)?)? masz2?-e( i3|-i3)?-?pa3',2027),(r'\{d\}i-bi2-\{d\}suen lugal( uri5\{ki\}-ma(-ke4)?)? si-mu-ru-um'+K+r' (mu|ba)-hul',2026),(r'en-am-gal-an-na',2025),(r'tu-ki-in-|dumu-munus lugal ensi2 za-ab-sza-li',2024),(r'nibru\{ki\}( u3)? uri5\{ki\}(-ma)? bad3|^mu bad3-gal ba-du3',2023)]
T=[(re.compile(a),b) for a,b in T]
def read(L):
    """the year of a list of removed lines, or None. 'us2-sa' moves one year on, a second one two years."""
    ys=set()
    for n,l in enumerate(L):
        l=re.sub(r'\s+',' ',re.sub(r'[\[\]#!?_<>]','',l)).strip()
        k=l.find('mu ')
        if k<0 or l.endswith('-sze3') or l.endswith('-ta') or re.search(r'\d-kam-ta',l): continue
        l=l[k:]; nxt=re.sub(r'[\[\]#!?_<>]','',L[n+1]) if n+1<len(L) else ''; more=re.search(r'mu (ab-)?us2(-sa)?(-a)?(-a)?(-bi|-a-bi)?$',l) is not None and l.count('us2')>1 or re.match(r'^mu us2-sa(-a)?(-a)?-bi',nxt) is not None; u=re.match(r'^mu us2-sa(-a)? ',l); core='mu '+l[u.end():] if u else l
        core=re.sub(r'^mu mu ','mu ',core); core=re.sub(r' mu us2-sa.*$','',core)
        if re.search(r'^mu( \S+)? ?us2-sa-(a-)?bi',l): continue
        for r,y in T:
            if r.search(core): ys.add(y-(1 if u else 0)-(1 if more and u else 0)); break
        else:
            if re.search(r'hul|hun|du3|dim2|du8|pa3|lugal',core): ys.add(None)
    return ys.pop() if len(ys)==1 else None
if __name__=='__main__':
    D=pickle.load(open('docs.pkl','rb')); n=C.Counter(); bad=C.Counter(); per=C.defaultdict(C.Counter)
    for p,d in D.items():
        if d['y'] is None: continue
        r=read(d['gone']); 
        if r is None: n['not read']+=1; continue
        g=r==-d['y']; n['right' if g else 'wrong']+=1; per[r][g]+=1
        if not g: bad[(tuple(d['gone'])[:2],r,-d['y'])]+=1
    print('on dated texts',dict(n),'right',round(n['right']/(n['right']+n['wrong']),4)); print({y:(c[True],c[False]) for y,c in sorted(per.items(),reverse=True)}); print(bad.most_common(16))
    F=pickle.load(open('fresh.pkl','rb')); S=pickle.load(open('fresh_scored.pkl','rb')); true=dict(zip(S['ps'],S['true'])); G={}; date={}
    for l in open('ur.ndjson'):
        if l.strip():
            r=json.loads(l); p='%06d'%r['id']
            if p in F and true[p]==0: y=strip([x.rstrip('\r') for x in ((r.get('inscription') or {}).get('atf') or '').split('\n')])[1]; k=read(y); date[p]=r.get('dates_referenced') or ''; G[p]=(k,y) if k else None
    G={p:v for p,v in G.items() if v}; NO=lambda d:not re.search('[A-Za-z]',d); print('no exact year in the catalogue, readable',len(G),'and no king either',sum(NO(date[p]) for p in G),C.Counter(F[p]['kind'] for p in G if NO(date[p]))); pickle.dump({p:(v[0],v[1],date[p],F[p]['kind']) for p,v in G.items()},open('yntable.pkl','wb'))
    a=[(p,v[0],v[1][:2]) for p,v in G.items() if NO(date[p])]; print(a[::max(1,len(a)//45)])
