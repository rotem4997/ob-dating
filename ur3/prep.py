"""Ur III: year of each tablet from CDLI's catalogue, and its text without any line that could hold a date."""
import pickle,re,collections as C
START={'Ur-Namma':2112,'Šulgi':2094,'Amar-Suen':2046,'Šū-Suen':2037,'Ibbi-Suen':2028}; LEN={'Ur-Namma':18,'Šulgi':48,'Amar-Suen':9,'Šū-Suen':9,'Ibbi-Suen':25}
def year(s):
    s=(s or '').strip(); m=re.fullmatch(r'(Ur-Namma|Šulgi|Amar-Suen|Šū-Suen|Ibbi-Suen)\.(\d\d)\.[\d-]+\.[\d-]+\s*(\(us2 year\))?',s)
    if not m or m[2]=='00' or int(m[2])>LEN[m[1]]: return None
    return -(START[m[1]]-int(m[2])+1)
clean=lambda w:re.sub(r'[#!?\*<>\[\]]','',w).replace('_','')
# Words found (almost) only in year names. A line with one of them goes, even without the word for "year".
KI=r'(\{ki\})?(-[a-z0-9]+)*'
YN=re.compile(r'(?:^|[ -])(?:'+'|'.join([
    r'(ba|mu|in|i3)(-[a-z0-9]+)*-(hul|hun|hu-lu|a-hun|huna)(-[a-z0-9]+)*',r'hul',r'us2-sa(-a)?(-bi)?(-ta|-sze3)?',r'ba(-ab)?-du8',r'mu-du8',r'(mu|ba|i3|in)(-[a-z0-9]+)*-(du3|dim2|dim)(-a|-am3)?',
    r's[iu]-mu-ru-u[mn]'+KI,r'lu(5)?-lu-(bu|bi|um|bum2)(-um)?'+KI,r'ur-bi2(-i3)?-lum'+KI,r'ur-bi2-lum2'+KI,r'sza-asz-(szu2-)?ru(-um|-tum)?'+KI,r'sza-szu2-ru(-um)?'+KI,r'ki-masz'+KI,r'hu-u[rm]5?-ti'+KI,r'hu-mur-ti'+KI,r'ha-ar-szi'+KI,r'har-szi'+KI,r'hu-u[h]2?-nu-ri'+KI,r'hu-hu-nu-ri'+KI,r'bi2-tum-ra-bi2-um'+KI,r'ia3-ab-ru'+KI,
    r'za-ab-sza-li'+KI,r'si-ma-num2'+KI,r'si-ma-nu(-um)?'+KI,r'kara?2-har'+KI,r'mu-ri-iq\S*',r'ti-id-ni-im\S*',r'ti-i3-di3-ni-im\S*',r'ma2-dara3-abzu\S*',r'ma2-gur8-mah\S*',r'na-ru2-a-mah\S*',r'na-ru2-mah\S*',
    r'a-ra2 \S+( la2 \S+)?-kam-(asz|ma-asz)',r'masz2?-e(2)? \S*pa3\S*',r'masz2?-e2? i3-pa3',r'i3-pa3',r'lugal-e',r'en(-mah)?-gal-an-na\S*',r'en-u[nm]u6?-gal\S*',r'en-am-gal-an-na\S*',r'en-ubur-zi-an-na\S*',r'en-nir-zi-an-na\S*',r'en-nun-e\S*',r'en-am-zi-an-na\S*',r'gu-za \{d\}en-lil2\S*',r'puzur4(-isz)?-\{?d?\}?da-gan\S*',r'bad3 (ma-da|mar-tu|gal|nibru|uri5)\S*',
    r'dalla',r'mu-un-na-an-e3\S*',r'ki-ag2-ga2-ni',r'ma-da za-ab\S*',r'dumu-munus lugal',r'ensi2 an-sza-an\S*',r'ba-an-tuk\S*',r'nam-nin\S*',r'gi6-par4\S*',r'mi2-us2-sa2\S*',r'e2-a-na (i3|ba)\S*',r'ba-an-kux\(KWU\d+\)',r'mu-mi',r'zi lugal\S*',r'in-pa3\S*',r'tukul-kala-ga\S*',r'geszgidru\S*',r'simurrum\S*'])+r')(?= |$)')
MU=re.compile(r'^(mu|MU)(\(.*\))?$|^mu\{d\}|^mu-us2|^mu-x|^mu\.|^\{mu\}|^mu/')
VERB=re.compile(r'(hul|hun|hu-lu|du8|du3|dim2|i3-pa3|ba-an-tuk|-du3-a|lugal|-kam-asz|ba-hun-ga2)$')
MARK=re.compile(r"^(iti|u4|sza3|giri3|kiszib3|ki|szu|ugula|gaba-ri|zi-ga|ba-zi|i3-dab5|szunigin|gu2-an-sze3|dub-sar|dumu|ur-|lu2-|lugal-|a2|bala|sag-nig2-gur11|n|x|\.\.\.|[\d/]+\()")
def strip(lines):
    """(kept lines, removed lines). Seal lines start with 'S '."""
    out=[];gone=[];carry=0;seal=False
    for l in lines:
        if l[:1] in '#$>': continue
        if l[:1]=='@': seal=l.startswith('@seal'); carry=0; continue
        m=re.match(r"^\s*\d+'*[a-z]?\d*'*\.\s*(.*)",l)
        if not m: continue
        t=' '.join(clean(w) for w in re.sub(r'\(\$.*?\$\)','',m[1]).split()).strip(); w=t.split()
        if not w: continue
        date=any(MU.match(x) for x in w)
        if date:
            gone.append(t); reason=w[-1].endswith('-sze3') or w[-1].endswith('-sze') or 'in-pa3' in t
            carry=0 if reason or VERB.search(t) and len(w)>2 and not t.endswith('us2-sa') else 3; continue
        if YN.search(t) and not (seal and not carry and re.search(r'lugal|ARAD2|dumu',t)): gone.append(t); carry=0 if VERB.search(t) else max(0,carry-1); continue
        if carry and not MARK.match(t): gone.append(t); carry=0 if VERB.search(t) else carry-1; continue
        carry=0; out.append(('S ' if seal else '')+t)
    return out,gone
if __name__=='__main__':
    U,T=pickle.load(open('ur.pkl','rb')); D={};n=C.Counter()
    for p,x in T.items():
        r=U[p]; keep,gone=strip(x)
        if not keep: n['empty']+=1; continue
        D[p]=dict(y=year(r['dates_referenced']),raw=(r['dates_referenced'] or '').strip(),city=re.sub(r' \(.*','',r['provenience'] or ''),pub=r['primary_publication'] or '',mus=r['museum_no'] or '',genre=r['genre'],lines=keep,gone=gone)
    print(n,len(D)); y=C.Counter(d['y'] for d in D.values()); print('dated exact',len(D)-y[None])
    u=[d for d in D.values() if d['y'] is None]; print('no exact year',len(u),C.Counter(re.sub(r'\d+','N',d['raw']) for d in u).most_common(12)); print('of them no king in the catalogue and no removed line',sum(not d['gone'] and not re.search('[A-Za-z]',d['raw']) for d in u))
    print('lines kept',sum(len(d['lines']) for d in D.values()),'removed',sum(len(d['gone']) for d in D.values()))
    pickle.dump(D,open('docs.pkl','wb'))
