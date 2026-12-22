"""Which tablets of the undated list still show a year name, whole or in part? Lines were removed before the model saw the text."""
import pickle,json,re,csv,collections as C; from prep import strip,YN,MU
rows=list(csv.DictReader(open('undated_ur3.csv',encoding='utf-8-sig'))); want={r['cdli'][1:] for r in rows}; g={}
for l in open('ur.ndjson'):
    if l.strip():
        r=json.loads(l); p='%06d'%r['id']
        if p in want: g[p]=strip([x.rstrip('\r') for x in ((r.get('inscription') or {}).get('atf') or '').split('\n')])[1]
NOT=re.compile(r'-sze3?$|in-pa3|i3-pa3-da|lugal-bi|\d\(\w+\)-kam$|^mu lugal$|^mu \d|mu-bi|mu-sar')
YEARISH=re.compile(r'(ba|mu)(-[a-z0-9]+)*-(hul|hun|du3|dim2|du8)|us2-sa|\{d\}(szu|i-bi2|amar)-?\{?d?\}?-?suen|szul-gi|masz2-e|lugal-e|en \{d\}|en-|\{ki\} |bad3|ma2-|na-ru2|gu-za')
cl=C.Counter(); keep={}
for p,L in g.items():
    y=[l for l in L if (l.startswith('mu ') or ' mu ' in l) and not l.endswith('-sze3') and not re.search(r'in-pa3|pa3-da|lugal-bi',l)]
    s=[l for l in y if YEARISH.search(l)]; b=[l for l in y if l not in s]
    k='year name, whole or in part' if s else ('"mu" with a break' if any(re.search(r'\.\.\.|\bx\b',l) for l in b) else 'other mu line' if b else 'removed line without mu' if L else 'nothing removed'); cl[k]+=1; keep[p]=(k,s or b or L)
print(cl); ex=C.defaultdict(list)
for p,(k,s) in keep.items(): ex[k].append((p,s[:3]))
for k in ex:
    if k!='nothing removed': print('\n',k,ex[k][5:400:11])
pickle.dump(keep,open('traces.pkl','wb')); rel={r['cdli'][1:]:r['reliability'] for r in rows}; print(C.Counter((k,rel[p]) for p,(k,_) in keep.items()))
