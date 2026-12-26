# looks at the beginning of each recording: length, name tag at the front, kind of mp3. Nothing is changed anywhere.
import urllib.request,json,concurrent.futures as F,time
B='https://s3.amazonaws.com/vanipedia/'
L=[l.split(' ',1) for l in open('direct.txt').read().strip().split('\n')]
url=lambda v:B+(v if '/' in v else f'full/19{v[:2]}/{v}')+'.mp3'
BR={2:[0,32,40,48,56,64,80,96,112,128,160,192,224,256,320],1:[0,8,16,24,32,40,48,56,64,80,96,112,128,144,160]};SR={3:[44100,48000,32000],2:[22050,24000,16000],0:[11025,12000,8000]}
def head(b,i):
    if i+4>len(b) or b[i]!=255 or b[i+1]&0xE0!=0xE0: return None
    v=(b[i+1]>>3)&3;ly=(b[i+1]>>1)&3;br=b[i+2]>>4;sr=(b[i+2]>>2)&3;pad=(b[i+2]>>1)&1
    if v==1 or ly!=1 or br in(0,15) or sr==3: return None
    k=BR[2 if v==3 else 1][br];s=SR[v][sr];n=(144000 if v==3 else 72000)*k//s+pad;return v,k,s,pad,n,(b[i+3]>>6)
def get(u,a,z):
    for t in range(4):
        try:
            r=urllib.request.urlopen(urllib.request.Request(u,headers={'Range':f'bytes={a}-{z}'}),timeout=40);d=r.read();return d,int(r.headers['Content-Range'].split('/')[1]),r.headers.get('ETag')
        except Exception as e: x=e;time.sleep(1+t*2)
    raise x
def one(p):
    k,v=p;u=url(v);o={'k':k}
    try:
        t=time.time();d,z,et=get(u,0,65535);o['ms']=round((time.time()-t)*1000);o['z']=z;o['et']=et;i=0
        if d[:3]==b'ID3': i=10+((d[6]&127)<<21|(d[7]&127)<<14|(d[8]&127)<<7|d[9]&127)+(10 if d[5]&16 else 0)
        o['id3']=i;b=d;base=0
        if i+4000>len(d): b,_,_=get(u,i,i+65535);base=i
        j=i-base
        while j<len(b)-4:
            h=head(b,j)
            if h and head(b,j+h[4]): break
            j+=1
        else: o['bad']='no frame';return o
        o['f0']=base+j;o['h']=h;x=b[j:j+200];o['tag']=next((t.decode() for t in(b'Xing',b'Info',b'VBRI') if t in x),'');rs=set();pads=0;n=0
        while j+4<len(b):
            q=head(b,j)
            if not q: break
            rs.add(q[1]);pads+=q[3];n+=1;j+=q[4]
        o['rates']=sorted(rs);o['pads']=pads;o['n']=n;o['end']=get(u,z-128,z-1)[0][:3]==b'TAG'
    except Exception as e: o['bad']=repr(e)[:200]
    return o
if __name__=='__main__':
    with F.ThreadPoolExecutor(32) as X: r=list(X.map(one,L))
    json.dump(r,open('s/probe.json','w'));print(len(r),'looked at',sum('bad' in x for x in r),'bad')
