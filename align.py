"""Puts every word of the printed text at its place in the sound (forced alignment). Rough places are known already; this makes them exact."""
import re,time,numpy as np,torch,torchaudio
import torchaudio.functional as F
torch.set_num_threads(4)
B=torchaudio.pipelines.WAV2VEC2_ASR_BASE_960H;MODEL=B.get_model().eval();LAB=B.get_labels();ID={c:i for i,c in enumerate(LAB)};STAR=len(LAB);SEP=ID['|']
MODEL=torch.ao.quantization.quantize_dynamic(MODEL,{torch.nn.Linear},dtype=torch.qint8)
HOP=320/16000
def emit(x):
    """log chances for each 20 ms, for the whole recording"""
    out=[];C=30*16000;K=16000
    with torch.inference_mode():
        for a in range(0,len(x),C):
            l=max(0,a-K);r=min(len(x),a+C+K);w=torch.from_numpy(x[l:r].copy())[None]
            if w.shape[1]<800: continue
            w=(w-w.mean())/(w.std()+1e-6);e=torch.log_softmax(MODEL(w)[0][0],-1);p=(a-l)//320;n=min(C,len(x)-a)//320;out.append(e[p:p+n])
    return torch.cat(out).numpy()
def toks(w,norm):
    t=re.sub(r'[^A-Z]','',norm(w).upper());return [ID[c] for c in t]
def fine(E,anch,W,norm,step=22.0,pad=2.0,skip=()):
    """anch: rough places [(second, word)]. Returns {word: (second, chance)}"""
    T=len(E);end=T*HOP;P=[anch[0]]
    for q in anch[1:]:
        if q[0]-P[-1][0]>=step and q[1]>P[-1][1]: P.append(q)
    out={};rate=np.median([ (b[1]-a[1])/max(1,b[0]-a[0]) for a,b in zip(P,P[1:])]) if len(P)>1 else 2
    if P[0][1]>0 and P[0][0]>1: P=[(max(0,P[0][0]-P[0][1]/max(rate,.5)*1.3-3),0)]+P
    if P[-1][1]<len(W)-1: P.append((min(end,P[-1][0]+(len(W)-1-P[-1][1])/max(rate,.5)*1.3+3),len(W)-1))
    for (ta,a),(tb,b) in zip(P,P[1:]):
        if b-a<2 or tb-ta>150: continue
        lo=max(0,int((ta-pad)/HOP));hi=min(T,int((tb+pad)/HOP));a0=max(0,a-3);b0=min(len(W)-1,b+3);seq=[STAR];own=[-1]
        for i in range(a0,b0+1):
            k=[] if i in skip else toks(W[i],norm)
            if not k: continue
            seq+=[SEP]*(len(seq)>1)+k;own+=[-1]*(len(own)>1)+[i]*len(k)
        seq.append(STAR);own.append(-1);e=E[lo:hi]
        if len(e)<len(seq)+5+sum(x==y for x,y in zip(seq,seq[1:])): continue
        em=torch.from_numpy(np.concatenate([e,np.full((len(e),1),-0.4,np.float32)],1))[None]
        try: al,sc=F.forced_align(em,torch.tensor([seq],dtype=torch.int32),blank=0)
        except Exception: continue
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
