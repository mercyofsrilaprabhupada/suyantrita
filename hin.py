"""hin.py OUT n ... : when is each word of a Hindi lecture spoken?  A: his own words (forced alignment)   B: a Hindi text of the meaning (sentence by sentence, by sense)"""
import sys,json,re,os,time,zipfile,subprocess,collections,numpy as np,torch,torchaudio,unicodedata
import torchaudio.functional as F,points as P
from faster_whisper import WhisperModel
import uroman as ur
torch.set_num_threads(4);Z=zipfile.ZipFile('HIN.zip');L=json.load(open('hin.json'));U=ur.Uroman();HOP=320/16000
def lines(n): return [l for l in Z.read(f'{n}.txt').decode().split('\n') if l[:1] in('p','v') and len(l)>3]
def sound(u): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-reconnect','1','-reconnect_streamed','1','-i',u,'-ac','1','-ar','16000','-f','s16le','-'],capture_output=True).stdout,np.int16).astype(np.float32)/32768
RC={}
def rom(w):
    if w not in RC: RC[w]=re.sub(r"[^a-z']",'',str(U.romanize_string(w,lcode='hin')).lower())
    return RC[w]
def key(w):
    """loose spelling, so that small differences of writing do not matter"""
    r=rom(w).replace("'",'');r=re.sub('sh|ch','s',r);r=re.sub('ph','f',r);r=re.sub('[vb]','w',r);r=re.sub('h','',r);r=re.sub('z','j',r);r=re.sub('[aeiouy]+','a',r[:1])+re.sub('[aeiouy]+','',r[1:]);r=re.sub(r'(.)\1+',r'\1',r);return re.sub('[mn](?=.)','',r) or r
# ---- A ----
BU=torchaudio.pipelines.MMS_FA;MO=None;LAB=BU.get_labels(star=None);ID={c:i for i,c in enumerate(LAB)};STAR=len(LAB)
def emit(x):
    global MO
    if MO is None: MO=torch.ao.quantization.quantize_dynamic(BU.get_model(with_star=False).eval(),{torch.nn.Linear},dtype=torch.qint8)
    out=[];C=30*16000;K=16000
    with torch.inference_mode():
        for a in range(0,len(x),C):
            l=max(0,a-K);r=min(len(x),a+C+K);w=torch.from_numpy(x[l:r].copy())[None]
            if w.shape[1]<800: continue
            w=(w-w.mean())/(w.std()+1e-6);e=MO(w)[0][0];e=torch.log_softmax(e,-1);p=(a-l)//320;n=min(C,len(x)-a)//320;out.append(e[p:p+n])
    return torch.cat(out).numpy()
def fine(E,anch,W,step=22.0,pad=2.0):
    T=len(E);end=T*HOP;Q=[anch[0]]
    for q in anch[1:]:
        if q[0]-Q[-1][0]>=step and q[1]>Q[-1][1]: Q.append(q)
    out={};rate=np.median([(b[1]-a[1])/max(1,b[0]-a[0]) for a,b in zip(Q,Q[1:])]) if len(Q)>1 else 2
    if Q[0][1]>0 and Q[0][0]>1: Q=[(max(0,Q[0][0]-Q[0][1]/max(rate,.5)*1.3-3),0)]+Q
    if Q[-1][1]<len(W)-1: Q.append((min(end,Q[-1][0]+(len(W)-1-Q[-1][1])/max(rate,.5)*1.3+3),len(W)-1))
    for (ta,a),(tb,b) in zip(Q,Q[1:]):
        if b-a<2 or tb-ta>200: continue
        lo=max(0,int((ta-pad)/HOP));hi=min(T,int((tb+pad)/HOP));a0=max(0,a-3);b0=min(len(W)-1,b+3);seq=[STAR];own=[-1]
        for i in range(a0,b0+1):
            k=[ID[c] for c in rom(W[i]) if c in ID and ID[c]>0]
            seq+=k;own+=[i]*len(k)
        seq.append(STAR);own.append(-1);e=E[lo:hi]
        if len(e)<len(seq)+5+sum(x==y for x,y in zip(seq,seq[1:])): continue
        em=torch.from_numpy(np.concatenate([e,np.full((len(e),1),-0.4,np.float32)],1))[None]
        try: al,sc=F.forced_align(em,torch.tensor([seq],dtype=torch.int32),blank=0)
        except Exception as x: continue
        sp=F.merge_tokens(al[0],sc[0].exp())
        if len(sp)!=len(seq): continue
        g={}
        for s,o in zip(sp,own):
            if o>=0: g.setdefault(o,[]).append(s)
        for o,l in g.items():
            if not a<=o<=b: continue
            c=sum(s.score*len(s) for s in l)/sum(len(s) for s in l);t=(lo+l[0].start)*HOP
            if o not in out or c>out[o][1]: out[o]=(t,float(c))
    return out
def match(h,R,N=2):
    """h [(key,t)] heard, R [(key,i)] text: the longest rising chain of N words in a row that stand in both"""
    pos=collections.defaultdict(list)
    for j in range(len(R)-N+1): pos[tuple(x[0] for x in R[j:j+N])].append(j)
    PP=[(a,j) for a in range(len(h)-N+1) for j in pos.get(tuple(x[0] for x in h[a:a+N]),[]) if len(pos[tuple(x[0] for x in h[a:a+N])])<9 and sum(len(x[0]) for x in h[a:a+N])>=2*N]
    if len(PP)<8: return []
    PP.sort();A=np.array([p[0] for p in PP]);J=np.array([p[1] for p in PP]);best=np.ones(len(PP));pr=-np.ones(len(PP),int)
    for i in range(1,len(PP)):
        a=max(0,i-600);da=A[i]-A[a:i];dj=J[i]-J[a:i];g=best[a:i]+1-np.minimum(1.4,np.abs(da-dj)/40);g[(da<=0)|(dj<=0)]=-1;k=int(np.argmax(g))
        if g[k]>best[i]: best[i]=g[k];pr[i]=a+k
    i=int(np.argmax(best));C=[]
    while i>=0: C.append((h[A[i]][1],R[J[i]][1]));i=pr[i]
    C=C[::-1];keep=[]
    for i,(t,j) in enumerate(C):
        nb=[q for q in C[max(0,i-6):i+7] if q!=(t,j)];ok=sum(1 for a,b in nb if (abs(b-j)<=4 and abs(a-t)<5) or ((a-t)*(b-j)>0 and .4<abs(b-j)/max(abs(a-t),.1)<6))
        if nb and ok>=len(nb)*.6: keep.append((t,j))
    return keep
# ---- B ----
EM=None
def vec(S):
    global EM
    if EM is None:
        from sentence_transformers import SentenceTransformer
        EM=SentenceTransformer(os.environ.get('EMB','sentence-transformers/LaBSE'))
    return EM.encode(S,batch_size=32,normalize_embeddings=True,show_progress_bar=False)
def sents(n):
    """sentences of the text, with the number of their first word"""
    o=[];k=0
    for l in lines(n):
        w=l[1:].split();a=0
        for i,x in enumerate(w):
            if (re.search(r'[।.?!]["”’)\]]*$',x) and i-a>=2) or i==len(w)-1: o.append((k+a,' '.join(w[a:i+1])));a=i+1
        k+=len(w)
    return o,k
def chunks(H):
    """what was heard, in pieces of 4 to 12 seconds, cut at pauses"""
    o=[];c=[]
    for i,(w,t,e) in enumerate(H):
        c.append((w,t,e));nx=H[i+1][1] if i+1<len(H) else 1e9;d=e-c[0][1]
        if (d>4 and (nx-e>.45 or re.search(r'[।.?!]$',w))) or d>12 or nx-e>2.5: o.append((c[0][1],e,' '.join(x[0].strip() for x in c)));c=[]
    if c: o.append((c[0][1],c[-1][2],' '.join(x[0].strip() for x in c)))
    return o
def sense(C,S):
    """C pieces heard, S sentences -> the best walk through both. Every step takes 1-3 pieces with 1-3 sentences, or leaves something out"""
    def groups(X,V,m):  # the sense of 1..m neighbours together
        G={};tx=[]
        for i in range(len(X)):
            for k in range(1,m+1):
                if i+k<=len(X): G[(i,k)]=len(tx);tx.append(' '.join(X[i:i+k]))
        return G,vec(tx)
    c=[x[2] for x in C];s=[x[1] for x in S];gc,vc=groups(c,None,3);gs,vs=groups(s,None,3);M=vc@vs.T
    b=float(np.percentile(M[:, ::7],90));n,m=len(c),len(s);D=np.full((n+1,m+1),-1e9);D[0,0]=0;B={}
    st=[(1,1),(1,2),(2,1),(1,3),(3,1),(2,2),(2,3),(3,2)]
    for i in range(n+1):
        for j in range(m+1):
            if i==j==0: continue
            best=(-1e9,None)
            if abs(i/n-j/m)>.35: continue
            if i and D[i-1,j]-.02>best[0]: best=(D[i-1,j]-.02,(1,0))
            if j and D[i,j-1]-.02>best[0]: best=(D[i,j-1]-.02,(0,1))
            for a,q in st:
                if i>=a and j>=q and D[i-a,j-q]>-1e8:
                    v=D[i-a,j-q]+(M[gc[(i-a,a)],gs[(j-q,q)]]-b)*(a+q)/2
                    if v>best[0]: best=(v,(a,q))
            D[i,j]=best[0];B[(i,j)]=best[1]
    i,j=n,m;W=[]
    while i or j:
        a,q=B[(i,j)]
        if a and q: W.append((i-a,a,j-q,q,float(M[gc[(i-a,a)],gs[(j-q,q)]])))
        i-=a;j-=q
    return W[::-1],b
def one(n,wh):
    k,u=L[str(n)];t0=time.time();x=sound(u[0]);d=len(x)/16000
    if d<60: return {'bad':'no sound'}
    W=[w for l in lines(n) for w in l[1:].split()];r={'n':len(W),'k':k,'u':u[0],'d':round(d,1)}
    seg,_=wh.transcribe(x,language='hi',beam_size=1,word_timestamps=True,condition_on_previous_text=False,vad_filter=True,vad_parameters={'min_silence_duration_ms':600});H=[(w.word.strip(),round(w.start,2),round(w.end,2)) for s in seg for w in s.words];r['H']=H;r['t_hear']=round(time.time()-t0)
    h=[(key(w),t) for w,t,e in H];h=[q for q in h if q[0]];R=[(key(w),i) for i,w in enumerate(W)];R=[q for q in R if q[0]];C=match(h,R);r['m']=[(round(a,1),i) for a,i in C];r['s1']=round(100*len({i for a,i in C})/len(W))
    if len(C)>=12:
        E=emit(x);f=fine(E,C,W);c=P.chain(f);best=(len(c),f,c)
        for _ in range(2):
            s=[(t,i) for t,i in c if f[i][1]>.4]
            if len(s)<8: break
            f=fine(E,s,W);c=P.chain(f)
            if len(c)<=best[0]: break
            best=(len(c),f,c)
        r['sA']=round(100*best[0]/len(W));r['A']=[(round(t,2),i) for t,i in best[2]];r['pA']=P.points(best[1],W,C,c=best[2])
    r['t_A']=round(time.time()-t0)
    S,_n=sents(n);Q=chunks(H)
    if len(S)>5 and len(Q)>5:
        w,b=sense(Q,S);r['base']=round(b,3);r['B']=[(round(Q[i][0],1),round(Q[i+a-1][1],1),S[j][0],q,round(v,3)) for i,a,j,q,v in w]
    r['t']=round(time.time()-t0);return r
if __name__=='__main__':
    out=sys.argv[1];os.makedirs(out,exist_ok=True);wh=WhisperModel(os.environ.get('MODEL','large-v3-turbo'),device='cpu',compute_type='int8',cpu_threads=4)
    for n in sys.argv[2:]:
        try: r=one(int(n),wh)
        except Exception as e:
            import traceback;traceback.print_exc();r={'bad':repr(e)[:200]}
        json.dump(r,open(f'{out}/{n}.json','w'),ensure_ascii=False,separators=(',',':'));print(n,{k:v for k,v in r.items() if k not in('H','A','B','pA','m','u')},'B',len(r.get('B',[])),flush=True)
