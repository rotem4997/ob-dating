import csv,re,sys,pickle,collections as C
csv.field_size_limit(10**9)
R=list(csv.DictReader(open('cdli_2021/cat.csv',encoding='utf-8',errors='replace',newline=''))); print(len(R),list(R[0]))
U={r['id_text'].zfill(6):r for r in R if (r['period'] or '').startswith('Ur III')}; print('Ur III',len(U)); print(C.Counter((r['genre'] or '') for r in U.values()).most_common(6)); print(C.Counter((r['provenience'] or '') for r in U.values()).most_common(14))
print(C.Counter(re.sub(r'\d+','N',r['dates_referenced'] or '') for r in U.values()).most_common(25))
T={};p=None
for l in open('cdli_2021/cdliatf_unblocked.atf',encoding='utf-8',errors='replace'):
    if l[0]=='&': p=l[2:8]; T.setdefault(p,[])
    elif p: T[p].append(l.rstrip('\r\n'))
print('texts',len(T),'Ur III with text',len(set(T)&set(U)))
pickle.dump((U,{p:T[p] for p in U if p in T}),open('ur.pkl','wb'))
print({k:v for k,v in U['101325'].items() if v} if '101325' in U else ''); q=[p for p in U if p in T][5000]; print(U[q]['dates_referenced'],U[q]['provenience'],*T[q],sep='\n')
