"""whole.py OUT n ...: the whole text laid on the whole recording at once. Speech that is not in the text is taken by a free sign that may stand after every sentence."""
import sys,json,os,re,time,numpy as np,torch
import hin as H
from numba import njit
STAY,NEXT,SKIP=0,1,2
@njit(cache=False,nogil=True)
def walk(E,tok,star,sp,band):
    """E frames x signs (log), tok the text as signs (star = free sign). Best way with blanks between; two bits a cell for the way back"""
    T,V=E.shape;L=len(tok);S=2*L+1;W=min(S,int(S*band)+400);W+=(4-W%4)%4;ba=np.zeros((T,W//4),np.uint8);off=np.zeros(T,np.int64);INF=-1e18
    p=np.full(S+2,INF);q=np.full(S+2,INF);p[0]=E[0,0];p[1]=sp if tok[0]==star else E[0,tok[0]]
    for t in range(1,T):
        c=int(t/T*S)-W//2;lo=max(0,min(S-W,c));off[t]=lo;hi=min(S,lo+W);q[max(0,lo-3):lo]=INF
        for s in range(lo,hi):
            a=p[s];b=0
            if s>0 and p[s-1]>a: a=p[s-1];b=1
            if s%2==1 and s>1 and p[s-2]>a and tok[s//2]!=tok[s//2-1]: a=p[s-2];b=2
            if s%2==0: e=E[t,0]
            else:
                k=tok[s//2];e=sp if k==star else E[t,k]
            q[s]=a+e;j=s-lo;ba[t,j//4]|=b<<(2*(j%4))
        q[hi:]=INF;p,q=q,p
    s=S-1 if p[S-1]>=p[S-2] else S-2;way=np.zeros(T,np.int64)
    for t in range(T-1,-1,-1):
        way[t]=s
        if t: j=s-off[t];s-=(ba[t,j//4]>>(2*(j%4)))&3
    return way
def one(n,snd=None):
    t0=time.time();k,u=H.L[str(n)];u=H.L[str(snd)][1] if snd else u;x=H.sound(u[0]);E=H.emit(x);W=[w for l in H.lines(n) for w in l[1:].split()];S,_=H.sents(n);st={a for a,_ in S};tok=[H.STAR];own=[-1]
    for i,w in enumerate(W):
        if i in st and i: tok.append(H.STAR);own.append(-1)
        for c in H.rom(w):
            if H.ID.get(c,0)>0: tok.append(H.ID[c]);own.append(i)
    tok.append(H.STAR);own.append(-1);tok=np.array(tok);own=np.array(own);r={'n':len(W),'k':k,'u':u[0],'d':round(len(x)/16000,1),'T':len(E),'L':len(tok),'emit':round(time.time()-t0)}
    m=[(t,i) for t,i in json.load(open(f'heard/{n}.json')).get('m',[])] if os.path.exists(f'heard/{n}.json') and not snd else []
    for sp in [float(v) for v in os.environ.get('STARS','-0.6').split(',')]:
        t1=time.time();way=walk(E.astype(np.float32),tok,H.STAR,sp,.5);F={}
        for t,s in enumerate(way):
            if s%2 and own[s//2]>=0:
                o=int(own[s//2]);F.setdefault(o,[t,0.,0]);F[o][1]+=float(np.exp(E[t,tok[s//2]]));F[o][2]+=1
        F={o:(v[0]*H.HOP,v[1]/v[2]) for o,v in F.items()};c=np.array([F[o][1] for o in sorted(F)]);d=np.array([F[i][0]-t for t,i in m if i in F]);a=abs(d)
        free=sum(1 for s in way if s%2 and own[s//2]<0)*H.HOP;r[str(sp)]={'chance':round(float(c.mean()),3),'free':round(free),'sec':round(time.time()-t1)}|({'med':round(float(np.median(a)),2),'p90':round(float(np.percentile(a,90)),2),'over2':round(float((a>2).mean()),3)} if len(a) else {})
        r['F%s'%sp]=[(o,round(F[o][0],2),round(F[o][1],2)) for o in sorted(F)]
    r['t']=round(time.time()-t0);return r
if __name__=='__main__':
    out=sys.argv[1];os.makedirs(out,exist_ok=True)
    for n in sys.argv[2:]:
        try: r=one(*[int(v) for v in n.split('x')])
        except Exception as e:
            import traceback;traceback.print_exc();r={'bad':repr(e)[:200]}
        json.dump(r,open(f'{out}/{n}.json','w'),separators=(',',':'));print(n,{k:v for k,v in r.items() if k[0]!='F' and k!='u'},flush=True)
