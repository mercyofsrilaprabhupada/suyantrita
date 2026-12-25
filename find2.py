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
TR='''You see a passage from a biography of Śrīla Prabhupāda, sentence by sentence, with numbers. One pastime out of it will be shown alone on a phone. Often the first sentences still belong to the scene before it, or the last sentences already begin the next scene.
Find the pastime around the sentences marked with >.
- from = the sentence with which this occasion begins, so that a reader who sees nothing else understands who it is, where or when, and what it is about. Do not begin with a sentence that hangs on something said before (He turned again, But this, Then they, Yes).
- to = the sentence with which it is over: the answer is given, the talk or the happening has come to its end. Do not end with a question that is answered later, and do not take sentences that already begin something else.
- Keep everything between. Between 35 and 450 words.
- full = y if a reader who sees only these sentences understands the whole of it, and it has a beginning and an end. full = n if the beginning or the end is missing in this passage, a talk is cut off, or nothing really happens and nothing is taught.
- good = a strict mark for a student who reads only this one passage today. 5: a clear and memorable happening with Śrīla Prabhupāda, or an answer of his that one keeps for life. 4: a good small happening or lesson, interesting by itself. 3: ordinary, a description, a journey, news about the movement, others in the middle. 2 or 1: dull or hard to understand alone.
Answer in one line, for example: from=3 to=17 full=y good=3'''
GT='root ::= "from=" [0-9]+ " to=" [0-9]+ " full=" [yn] " good=" [1-5]'
SE=re.compile(r'(?<=[.!?…])(?<!\bMr\.)(?<!\bDr\.)(?<!\bMrs\.)(?<!\bSt\.)(?<!\b[A-Z]\.)[”"’\')\]]*\s+(?=[“"‘\'(\[]*[A-ZŚṚĀĪŪṬḌṆ0-9])')
def sents(t):
    o=[];a=0
    for m in SE.finditer(t): o.append((W(t[:a]),t[a:m.end()].strip())); a=m.end()
    if t[a:].strip(): o.append((W(t[:a]),t[a:].strip()))
    return o
def trim(title,P,a,e):
    """P: paragraphs (line, text, who). Returns (line, word, line, word after the last, text) or None."""
    S=[]   # (paragraph, first word, words, text, inside)
    def put(i,only=None):
        q=[(i,w,W(x),x,a<=i<=e) for w,x in sents(P[i][1])]
        if only=='end':
            k=len(q);n=0
            while k and n<110: k-=1;n+=q[k][2]
            q=q[k:]
        if only=='start':
            k=0;n=0
            while k<len(q) and n<110: n+=q[k][2];k+=1
            q=q[:k]
        S.extend(q)
    if a>0 and P[a-1][0] is not None: put(a-1,'end')
    for i in range(a,e+1): put(i)
    if e+1<len(P) and P[e+1][0] is not None: put(e+1,'start')
    u=f'BOOK: {title}\n'; last=-1
    for n,(i,w,k,x,ins) in enumerate(S): u+=('\n' if i!=last else '')+(f'({P[i][2]}) ' if i!=last and P[i][2] else '')+('>' if ins else ' ')+f'[{n+1}] {x}\n'; last=i
    r=post('/v1/chat/completions',{'messages':[{'role':'system','content':TR},{'role':'user','content':u}],'temperature':0,'max_tokens':30,'grammar':GT,'cache_prompt':True,'chat_template_kwargs':{'enable_thinking':False}})['choices'][0]['message']['content']
    m=re.match(r'from=(\d+) to=(\d+) full=([yn]) good=(\d)',r)
    if not m or m[3]=='n' or m[4]<'4': return None
    f,t=int(m[1])-1,int(m[2])-1
    if not(0<=f<=t<len(S)): return None
    A,B=S[f],S[t]; by={}
    for q in S[f:t+1]: by.setdefault(q[0],[]).append(q[3])
    return P[A[0]][0],A[1],P[B[0]][0],B[1]+B[2],m[4],'\n'.join(' '.join(v) for v in by.values())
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
def chapter(b,c,z,ch,runs,out,late=lambda:False,start=0):
    L=z.read(f'{c}.txt').decode().split('\n'); P=[]
    for a,e in runs:
        if e<start: continue
        a=max(a,start)
        if P: P.append((None,'== (a part is left out here)',''))
        who=''
        for i in range(a,e+1):
            l=L[i]
            if l[:1]=='k': who=l[1:]
            elif l[:1]=='h': P.append((None,'== '+l[1:],''))
            elif l[:1] in ('p','r') and l[1:].strip(): P.append((i,l[1:],who)); who=''
    i=0; T0=T.get(b,b)
    while i<len(P):
        if late():
            k=i
            while k<len(P) and P[k][0] is None: k+=1
            return P[k][0] if k<len(P) else None
        j=i;n=0
        while j<len(P) and (n<1300 or j==i): n+=W(P[j][1]); j+=1
        R=ask(T0,ch,P[i:j]); nx=j
        if R and j<len(P) and i+R[-1][1]>=j-2 and R[-1][0]>0: nx=i+R[-1][0]; R=R[:-1]
        end=(-1,0)
        for a,e in R:
            if W(' '.join(P[k][1] for k in range(i+a,i+e+1)))<35: continue
            q=trim(T0,P,i+a,i+e)
            if not q: continue
            f,fw,g,gw,gd,x=q; w=W(x)
            if (f,fw)<end or w<30 or w>520: continue
            out.write(f'{b}\t{c}\t{f}\t{fw}\t{g}\t{gw}\t{w}\t{judge.ask(T0,x)} good={gd}\n'); end=(g,gw)
        out.flush(); i=max(nx,i+1)
    return None
if __name__=='__main__':
    k=int(sys.argv[1]); A=json.load(open('work.json'))[k]; lim=float(os.environ.get('LIM','19300')); serve('m.gguf'); t0=time.time(); o=open(f'out-f{k}.txt','w'); w=0; late=lambda:time.time()-t0>lim
    for x in A:
        b,c,m,runs=x[:4]; st=x[4] if len(x)>4 else 0
        if late(): o.write(f'#LEFT\t{b}\t{c}\t{st}\n'); continue
        z=zipfile.ZipFile(f'{b}.zip'); ch=json.loads(z.read('i.json'))['ch'][c-1][0]
        try:
            r=chapter(b,c,z,ch,runs,o,late,st); o.write(f'#LEFT\t{b}\t{c}\t{r}\n' if r is not None else f'#DONE\t{b}\t{c}\n')
        except Exception as e: o.write(f'#ERR\t{b}\t{c}\t{type(e).__name__} {str(e)[:100]}\n')
        o.flush(); w+=m; print(b,c,ch[:40],m,'words',w,round(time.time()-t0),flush=True)
