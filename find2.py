"""Reads the parts of the biographies from which nothing is shown yet and says where each pastime begins and ends; each one is then judged by itself (judge.py). Only numbers and letters are written, never words."""
import json,sys,os,zipfile,time,re
import judge
from judge import serve,post
T=json.load(open('titles.json')); HAVE=json.load(open('have.json'))
SYS=open('find.py').read().split('SYS="""')[1].split('"""+Q')[0].split('For each pastime write one line')[0]+"""A line that begins with == is a heading, or says that a part of the book is left out there. A pastime never goes across such a line.

For each pastime write one line with the first and the last paragraph number, in rising order, each pastime once, for example:
12-14
If there is none, write: none"""
GR='root ::= "none" | r ("\\n" r)*\nr ::= [0-9]+ "-" [0-9]+'
W=lambda s:len(s.split())
def ask(title,ch,P):
    n=len(P); u=f'BOOK: {title}\nCHAPTER: {ch}\n'+'\n'.join((f'({k}) ' if k else '')+(t if l is None else f'[{i+1}] {t}') for i,(l,t,k) in enumerate(P))
    r=post('/v1/chat/completions',{'messages':[{'role':'system','content':SYS},{'role':'user','content':u}],'temperature':0,'max_tokens':260,'grammar':GR,'cache_prompt':True,'chat_template_kwargs':{'enable_thinking':False}})['choices'][0]['message']['content']; o=[];last=-1
    for l in r.split('\n'):
        m=re.match(r'(\d+)-(\d+)$',l)
        if not m: continue
        a,e=int(m[1])-1,int(m[2])-1
        if not(0<=a<=e<n) or a<=last: continue
        # never across a heading
        while a<=e and P[a][0] is None: a+=1
        k=next((i for i in range(a,e+1) if P[i][0] is None),None)
        if k is not None: e=k-1
        if a<=e: o.append((a,e)); last=e
    return o
def chapter(b,c,z,ch,runs,out):
    L=z.read(f'{c}.txt').decode().split('\n'); P=[]
    for a,e in runs:
        if P: P.append((None,'== (a part is left out here)',''))
        who=''
        for i in range(a,e+1):
            l=L[i]
            if l[:1]=='k': who=l[1:]
            elif l[:1]=='h': P.append((None,'== '+l[1:],''))
            elif l[:1] in ('p','r') and l[1:].strip(): P.append((i,l[1:],who)); who=''
    i=0
    while i<len(P):
        j=i;n=0
        while j<len(P) and (n<1300 or j==i): n+=W(P[j][1]); j+=1
        R=ask(T.get(b,b),ch,P[i:j]); nx=j
        if R and j<len(P) and i+R[-1][1]>=j-2 and R[-1][0]>0: nx=i+R[-1][0]; R=R[:-1]
        for a,e in R:
            f,g=P[i+a][0],P[i+e][0]; x=[P[k][1] for k in range(i+a,i+e+1)]; w=W(' '.join(x))
            if w<35 or w>480 or [f,g] in HAVE.get(f'{b}:{c}',[]): continue
            who=next((P[k][2] for k in range(i+a,i+e+1) if P[k][2]),''); out.write(f'{b}\t{c}\t{f}\t{g}\t{w}\t{judge.ask(T.get(b,b),chr(10).join(x))}\n')
        out.flush(); i=max(nx,i+1)
if __name__=='__main__':
    k=int(sys.argv[1]); A=json.load(open('work.json'))[k]; lim=float(os.environ.get('LIM','19000')); serve('m.gguf'); t0=time.time(); o=open(f'out-f{k}.txt','w'); w=0
    for b,c,m,runs in A:
        if time.time()-t0>lim: o.write(f'#LEFT\t{b}\t{c}\n'); continue
        z=zipfile.ZipFile(f'{b}.zip'); ch=json.loads(z.read('i.json'))['ch'][c-1][0]
        try: chapter(b,c,z,ch,runs,o); o.write(f'#DONE\t{b}\t{c}\n')
        except Exception as e: o.write(f'#ERR\t{b}\t{c}\t{str(e)[:100]}\n')
        o.flush(); w+=m; print(b,c,ch[:40],m,'words',w,round(time.time()-t0),flush=True)
