# the first 10 seconds of every recording, byte for byte as they are in the original file, without the picture in front. Ten packs.
import json,zipfile,hashlib,concurrent.futures as F
from probe import url,get,head,L
P={x['k']:x for x in json.load(open('probe.json'))};SEC=10;N=10
num=lambda k:int(k[3:]) if k[:3]=='LEC' else 5000+int(k[4:]) if k[:4]=='CONV' else 8000+int(k[3:])
def one(p):
    k,v=p;x=P[k];a=x['f0'];n=x['h'][1]*125*SEC;d,z,et=get(url(v),a,a+n-1);bad=''
    if z!=x['z'] or et!=x['et']: bad='file changed'
    if len(d)!=n: bad='length'
    j=c=0
    while j+4<=len(d):
        h=head(d,j)
        if not h: bad='frame at %d'%j;break
        j+=h[4];c+=1
    return k,d,c,bad
if __name__=='__main__':
    with F.ThreadPoolExecutor(32) as X: r=list(X.map(one,L))
    b=[(k,e) for k,d,c,e in r if e];print(len(r),'cut',len(b),'bad',b[:10]);r=[x for x in r if not x[3]];o={};q=-(-len(r)//N)
    for i in range(N):
        I='ST'+'0123456789'[i];n=f's/{I}.zip'
        with zipfile.ZipFile(n,'w',zipfile.ZIP_STORED) as z:
            for k,d,c,e in r[i*q:(i+1)*q]: z.writestr(zipfile.ZipInfo(f'{num(k)}.bin',(2026,1,1,0,0,0)),d)
        b=open(n,'rb').read();o[I]={'z':len(b),'h':hashlib.sha256(b).hexdigest(),'from':r[i*q][0],'to':r[min(len(r),(i+1)*q)-1][0]};print(n,len(b),o[I])
    json.dump(o,open('s/st.json','w'))
