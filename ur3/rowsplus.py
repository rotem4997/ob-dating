"""Extra training material: texts whose catalogue gives only a king, or two years. How many are there in the unlocked volumes?"""
from net import *; import re,collections as C
if __name__=="__main__": D=pickle.load(open("docs.pkl","rb")); m=pickle.load(open('meta.pkl','rb'))
START={'Ur-Namma':2112,'Šulgi':2094,'Amar-Suen':2046,'Šū-Suen':2037,'Ibbi-Suen':2028}; LEN={'Ur-Namma':18,'Šulgi':48,'Amar-Suen':9,'Šū-Suen':9,'Ibbi-Suen':25}
def span(raw):
    v=[]
    for k,a in re.findall(r'(Ur-Namma|Šulgi|Amar-Suen|Šū-Suen|Ibbi-Suen)\.(\d\d|--|\?\?)',raw):
        if a.isdigit() and 0<int(a)<=LEN[k]: v.append((-(START[k]-int(a)+1),)*2)
        elif k!='Ur-Namma': v.append((-START[k],-(START[k]-LEN[k]+1)))
    return (min(a for a,b in v),max(b for a,b in v)) if v else None
if __name__!="__main__": D={}
n=C.Counter(); ex=[]
for p,d in D.items():
    if d['lock'] or d['y'] is not None: continue
    s=span(d['raw']); 
    if s is None: n['none']+=1; continue
    w=s[1]-s[0]; n['0' if w==0 else '1-2' if w<=2 else '3-9' if w<=9 else '>9']+=1; ex.append((d['raw'],s))
if __name__=="__main__": print(n)
