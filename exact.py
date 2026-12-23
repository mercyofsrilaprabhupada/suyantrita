"""exact.py OUT LEC5 ... : the exact place of every word, from the rough places of the first run (rough.json) and, for weak talks, from a second listening.
CHECK=1 also keeps an independent listening, to measure the error."""
import sys,json,time,re,os,subprocess
import times as T,align as A,points as P,numpy as np
from faster_whisper import WhisperModel
CHECK=os.environ.get('CHECK');R=json.load(open('rough.json'));M=None
def small():
    global M
    if M is None: M=WhisperModel('small.en',device='cpu',compute_type='int8',cpu_threads=4)
    return M
def silent(b,c):
    """words that stand in the text and are not spoken: the names of the speakers and remarks in brackets"""
    s=set();n=0
    for l in T.ZZ[b].read(f'{c}.txt').decode().split('\n'):
        if l[:1] not in('p','v') or len(l)<=3: continue
        w=l[1:].split();k=next((i for i,x in enumerate(w[:6]) if x.endswith(':')),None) if b=='CONV' or re.match(r'\S+( \S+){0,3}:',l[1:]) else None
        if k is not None and w[0][:1].isupper(): s|=set(range(n,n+k+1))
        o=False
        for i,x in enumerate(w):
            if re.match(r'[\[(]',x): o=True
            if o: s.add(n+i)
            if re.search(r'[\])][.,;:?!]?$',x): o=False
        n+=len(w)
    return s
def both(E,anch,W,sk):
    """twice: the sure words of the first pass lead the second one"""
    f=A.fine(E,anch,W,T.norm,skip=sk);c=P.chain(f);best=(len(c),f,c)
    for _ in range(2):
        s=[(t,i) for t,i in c if f[i][1]>.45]
        if len(s)<8: break
        f=A.fine(E,s,W,T.norm,skip=sk);c=P.chain(f)
        if len(c)<=best[0]: break
        best=(len(c),f,c)
    return best
def one(id):
    b,c=re.match(r'([A-Z]+)(\d+)',id).groups();c=int(c);o=R[id];W=T.text(b,c);t0=time.time();x=T.sound(o['u'])
    if len(x)<60*16000: x=T.sound(o['u'])
    d=len(x)/16000;t1=time.time()
    if d<60: return {'bad':'no sound'}
    pr=subprocess.run(['ffprobe','-v','error','-show_entries','format=duration,bit_rate','-of','csv=p=0',o['u']],capture_output=True,text=True).stdout.strip()
    E=A.emit(x);t2=time.time();sk=silent(b,c);p=o['p'];ro=list(zip(p[::2],p[1::2]));res=both(E,ro,W,sk) if len(ro)>5 else (0,{},[]);r={'u':o['u'],'d':round(d,1),'n':len(W),'pr':pr,'s0':o['s'],'k0':res[0]};t3=time.time();C=[]
    if CHECK or o['s']<30 or res[0]<.35*len(W):
        H=T.hear(x,small());C=T.match(H,W);C=[(float(a),int(i)) for a,i in C];r['s1']=round(len(set(i for a,i in C))/len(W)*100)
        if len(C)>20 and (o['s']<30 or res[0]<.35*len(W) or CHECK):
            q=both(E,C,W,sk);r['k1']=q[0]
            if CHECK: r['fine2']={k:(round(v[0],2),round(v[1],2)) for k,v in q[1].items()}
            if q[0]>res[0]*1.03 and not (CHECK and o['s']>=30): res=q;ro=C
    t4=time.time();pts=P.points(res[1],W,ro,c=res[2]) if res[0]>40 else [];r['s']=round(100*res[0]/len(W)) if pts else 0
    r['p']=[v for q in pts for v in q];r['sec']=[round(v) for v in(t1-t0,t2-t1,t3-t2,t4-t3)]
    if CHECK: r['small']=[(round(a,2),i) for a,i in C];r['fine']={k:(round(v[0],2),round(v[1],2)) for k,v in res[1].items()}
    return r
if __name__=='__main__':
    out=sys.argv[1];os.makedirs(out,exist_ok=True);end=time.time()+float(os.environ.get('LIMIT','330'))*60;left=[]
    for id in sys.argv[2:]:
        if time.time()>end: left.append(id);continue
        try: r=one(id)
        except Exception as e: r={'bad':repr(e)[:200]}
        json.dump(r,open(f'{out}/{id}.json','w'),separators=(',',':'));print(id,{k:v for k,v in r.items() if k not in('p','fine','fine2','small','u')},flush=True)
    if left: print('LEFT',*left,flush=True)
