"""Finds, for a lecture, when each word is spoken. The recording is only listened to while it runs; nothing of it is kept.
usage: times.py MODEL OUT LEC51 CONV133 ...   Result per lecture: {u: address, d: seconds, n: words in the text, s: sure words %, p: [seconds, word, ...]}"""
import sys,os,re,json,zipfile,unicodedata,urllib.request,urllib.parse,subprocess,time,collections,bisect
import numpy as np
from faster_whisper import WhisperModel
ZZ={b:zipfile.ZipFile(b+'.zip') for b in('LEC','CONV')};CC={b:json.loads(z.read('i.json'))['ch'] for b,z in ZZ.items()};MON={m:i+1 for i,m in enumerate('Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split())}
plain=lambda t:unicodedata.normalize('NFD',t).encode('ascii','ignore').decode().lower()
nums=lambda t:[int(x) for x in re.findall(r'\d+',t) if len(x)<5]
def get(u):
    for k in range(3):
        try: return urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Suyantrita (reading along with lectures)'}),timeout=40).read().decode('utf8','replace')
        except Exception as e: err=e;time.sleep(3+5*k)
    raise err
def fit(name,ref,place,b='LEC'):
    n=re.sub(r'^\d{6}\w* - ','',plain(name));s=0
    if n.startswith('letter') or 'clip' in n or 'nectar drop' in n: return -50
    if b=='LEC': s+=4 if n.startswith('lecture') or n.startswith('interview') else -6 if 'conversation' in n or 'walk' in n else 0
    else: s+=(-6 if n.startswith('lecture') else 0)+2*sum(1 for w in re.split(r'\W+',plain(ref)) if len(w)>3 and w in n)
    a,b=nums(ref),nums(n)
    if a:
        i=0
        while i<len(a) and i<len(b) and a[i]==b[i]: i+=1
        s+=6 if i==len(a) else 3 if i>=2 else 0 if not b else -3
    r=plain(ref);s+=2*(('gita' in r and ' bg' in n)+('bhagavatam' in r and ' sb' in n)+('caritamrta' in r and ' cc' in n))+sum(1 for w in re.split('[^a-z]+',r) if len(w)>4 and w in n)
    return s+(2 if any(len(w)>3 and w in n for w in re.split('[^a-z]+',plain(place))) else 0)
import datetime
def find(b,c,near=False):
    t=CC[b][c-1][0];m=re.match(r'(.*) · (.*?),? ?(\d+) (\w{3}) (\d{4})$',t)
    if not m or m[4] not in MON: return []
    ref,place,d,mo,y=m.groups();d0=datetime.date(int(y),MON[mo],int(d));out=[]
    for k in ((1,-1) if near else (0,)):
        day=(d0+datetime.timedelta(k)).strftime('%y%m%d');L=[x['title'] for x in json.loads(get('https://vanisource.org/w/api.php?action=query&list=allpages&apprefix=%s&aplimit=60&format=json'%day))['query']['allpages']]
        for f,x in sorted(((fit(x,ref,place,b),x) for x in L),key=lambda q:-q[0])[:6]:
            if f<(6 if near else 0): break
            h=get('https://vanisource.org/wiki/'+urllib.parse.quote(x.replace(' ','_')));u=[q for q in re.findall(r'https?://[^"\'<>|\s\\]+?\.mp3',h) if 'vani' in q];u=[q for q in u if '/full/' in q] or u
            if u and u[0].replace('http:','https:') not in out: out.append(u[0].replace('http:','https:'))
            time.sleep(.5)
    return out
def text(b,c):
    W=[]
    for l in ZZ[b].read(f'{c}.txt').decode().split('\n'):
        if l[:1] in('p','v') and len(l)>3: W+=l[1:].split()
    return W
norm=lambda w:re.sub(r'[^a-z0-9]','',plain(w))
def match(H,W):
    """H: [(word, second)] heard, W: words of the text. The longest rising chain of three words in a row that stand in both."""
    R=[(norm(w),i) for i,w in enumerate(W)];R=[x for x in R if x[0]];h=[(norm(w),t) for w,t in H];h=[x for x in h if x[0]];pos=collections.defaultdict(list)
    for j in range(len(R)-2): pos[(R[j][0],R[j+1][0],R[j+2][0])].append(j)
    P=[(a,j) for a in range(len(h)-2) for j in pos.get((h[a][0],h[a+1][0],h[a+2][0]),[]) if len(pos[(h[a][0],h[a+1][0],h[a+2][0])])<8]
    if len(P)<8: return []
    A=np.array([p[0] for p in P]);J=np.array([p[1] for p in P]);best=np.ones(len(P));pr=-np.ones(len(P),int)
    for i in range(1,len(P)):
        a=max(0,i-400);da=A[i]-A[a:i];dj=J[i]-J[a:i];g=best[a:i]+1-np.minimum(.95,np.abs(da-dj)/60);g[(da<=0)|(dj<=0)]=-1;k=int(np.argmax(g))
        if g[k]>best[i]: best[i]=g[k];pr[i]=a+k
    i=int(np.argmax(best));C=[]
    while i>=0: C.append((h[A[i]][1],R[J[i]][1]));i=pr[i]
    C=C[::-1];keep=[]
    for i,(t,j) in enumerate(C):
        nb=[q for q in C[max(0,i-6):i+7] if q!=(t,j)];ok=sum(1 for a,b in nb if (abs(b-j)<=4 and abs(a-t)<5) or ((a-t)*(b-j)>0 and .5<abs(b-j)/max(abs(a-t),.1)<5))
        if nb and ok>=len(nb)*.6: keep.append((t,j))
    return keep
def thin(C,step=4):
    out=[];C=np.array(C);
    for a in np.arange(0,C[-1,0]+step,step):
        m=(C[:,0]>=a)&(C[:,0]<a+step)
        if m.any():
            p=(round(float(np.median(C[m,0])),1),int(np.median(C[m,1])))
            if not out or (p[0]>out[-1][0] and p[1]>out[-1][1]): out.append(p)
    return out
def sound(u):
    raw=subprocess.run(['ffmpeg','-v','error','-reconnect','1','-reconnect_streamed','1','-i',u,'-ac','1','-ar','16000','-f','s16le','-'],capture_output=True).stdout;return np.frombuffer(raw,np.int16).astype(np.float32)/32768
def hear(x,model,at=0):
    seg,_=model.transcribe(x,language='en',beam_size=1,word_timestamps=True,condition_on_previous_text=False,vad_filter=True,vad_parameters={'min_silence_duration_ms':700},initial_prompt='Krishna, Arjuna, Bhagavad-gita, Srimad-Bhagavatam, Prabhupada.');return [(w.word,w.start+at) for s in seg for w in s.words]
def one(b,c,model):
    W=text(b,c);best=None;seen=set()
    for near in (False,True):
        L=[u for u in find(b,c,near) if u not in seen];seen|=set(L);X={}
        if len(L)>1 or near:
            # several recordings of that day: four minutes from the middle of each show which one belongs to this text
            q=[]
            for u in L:
                x=sound(u);d=len(x)/16000
                if d<60: continue
                a=int(max(0,d/2-120));C=match(hear(x[a*16000:(a+240)*16000],model,a),W);q.append((len(C),u));X={u:x} if not q or len(C)>=max(z[0] for z in q) else X
            L=[u for n,u in sorted(q,reverse=True)[:1] if n>=(12 if near else 0)]
        for u in L:
            a=time.time();x=X.get(u);x=sound(u) if x is None else x;d=len(x)/16000
            if d<60: continue
            H=hear(x,model);C=match(H,W)
            if len(C)<20: r={'u':u,'d':round(d),'n':len(W),'s':0,'p':[]}
            else:
                t=np.array([q[0] for q in C]);j=np.array([q[1] for q in C],float);e=[]
                for k in range(5):
                    z=np.arange(len(C))//4%5==k;e+=list(np.abs(np.interp(j[z],j[~z],t[~z])-t[z]))
                T=thin(C);r={'u':u,'d':round(d),'n':len(W),'s':round(len(set(q[1] for q in C))/len(W)*100),'p':[v for q in T for v in q],'e':[round(float(np.percentile(e,q)),1) for q in(50,95,100)],'gap':[round(float(np.diff(t).max())),round(float(t[0])),round(d-float(t[-1]))]}
            r['sec']=round(time.time()-a)
            if best is None or r['s']>best['s']: best=r
        if best and best['s']>=12: break
    return best or {'u':'','n':len(W),'s':0,'p':[]}
if __name__=='__main__':
    m,out=sys.argv[1:3];os.makedirs(out,exist_ok=True);model=WhisperModel(m,device='cpu',compute_type='int8',cpu_threads=int(os.environ.get('THREADS','4')))
    for id in sys.argv[3:]:
        b,c=re.match(r'([A-Z]+)(\d+)',id).groups();c=int(c)
        try: r=one(b,c,model)
        except Exception as e: r={'bad':repr(e)[:200]}
        json.dump(r,open(f'{out}/{id}.json','w'),separators=(',',':'));print(id,CC[b][c-1][0],'|',{k:v for k,v in r.items() if k!='p'},flush=True)
