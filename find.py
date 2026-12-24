"""Reads a biography from beginning to end and says where each pastime begins and ends. Only paragraph numbers and letters are written, never words."""
import json,sys,os,zipfile,time,re
from judge import serve,post
Q=open('qual.txt').read(); T=json.load(open('titles.json'))
SYS="""You find the pastimes of Śrīla Prabhupāda (also called Swamiji, the Swami, Abhay, Bhaktivedanta Swami, His Divine Grace) in his biographies. An app for students of 16 and older shows them one by one on the phone. The paragraphs of the text are numbered.

A PASTIME is something that happened with him: he does, says or answers something on an occasion. Or it is a clear picture, with real details, of how he lived and behaved. It must be understood by a reader who sees only these paragraphs.
- Begin with the paragraph in which the occasion begins, with who, where or when if the text tells it. End with the paragraph in which it is over. Never cut a talk or a happening in the middle, and do not add paragraphs that belong to something else.
- Between 40 and about 420 words. A long scene with several happenings is several pastimes, one after the other, if each can be understood by itself.
- Find ALL of them, also the short and quiet ones. Usually there are many in a text like this.

DO NOT take: thanks and acknowledgements, words about the book, lists, letters without a story, travel plans, money and management matters, the author's own life or thoughts in which Śrīla Prabhupāda does hardly anything, history without him, long explanations of philosophy without an occasion, arguments among devotees, and passages whose main matter is sex, drugs, crime, suicide or the details of illness and body functions. One such word in passing does not matter.

For each pastime write one line: first and last paragraph number, then the qualities, then the feelings, for example:
12-14 T,V b
If there is none, write: none

"""+Q
GR='''root ::= "none" | line ("\\n" line)*
line ::= [0-9]+ "-" [0-9]+ " " q " " f
q ::= "-" | [A-Z] | [A-Z] "," [A-Z] | [A-Z] "," [A-Z] "," [A-Z]
f ::= "-" | [a-l] | [a-l] "," [a-l]'''
W=lambda s:len(s.split())
def ask(title,ch,P):
    n=len(P); u=f'BOOK: {title}\nCHAPTER: {ch}\n'+'\n'.join((f'({k}) ' if k else '')+f'[{i+1}] {t}' for i,(l,t,k) in enumerate(P))
    r=post('/v1/chat/completions',{'messages':[{'role':'system','content':SYS},{'role':'user','content':u}],'temperature':0,'max_tokens':900,'grammar':GR,'cache_prompt':True,'chat_template_kwargs':{'enable_thinking':False}})['choices'][0]['message']['content']; o=[]
    for l in r.split('\n'):
        m=re.match(r'(\d+)-(\d+) (\S+) (\S+)$',l)
        if m and 1<=int(m[1])<=int(m[2])<=n: o.append((int(m[1])-1,int(m[2])-1,m[3],m[4]))
    return sorted(o)
def chapter(b,c,z,ch,out):
    L=z.read(f'{c}.txt').decode().split('\n'); P=[];who=''
    for i,l in enumerate(L):
        if l[:1]=='k': who=l[1:]; continue
        if l[:1]=='h': P.append((i,'== '+l[1:],'')); continue
        if l[:1] in 'pr' and l[1:].strip(): P.append((i,l[1:],who)); who=''
    i=0
    while i<len(P):
        j=i;n=0
        while j<len(P) and (n<1300 or j==i): n+=W(P[j][1]); j+=1
        R=ask(T.get(b,b),ch,P[i:j]); nx=j
        if R and j<len(P) and i+R[-1][1]>=j-2 and R[-1][0]>0: nx=i+R[-1][0]; R=R[:-1]
        for a,e,q,f in R: out.write(f'{b}\t{c}\t{P[i+a][0]}\t{P[i+e][0]}\t{sum(W(x[1]) for x in P[i+a:i+e+1])}\t{q}\t{f}\n')
        out.flush(); i=nx
if __name__=='__main__':
    k,n=map(int,sys.argv[1].split('/')); A=json.load(open('work.json')); A=A[k::n]; serve('m.gguf'); t0=time.time(); o=open(f'out-f{k}.txt','w'); w=0
    for b,c,m in A:
        z=zipfile.ZipFile(f'{b}.zip'); ch=json.loads(z.read('i.json'))['ch'][c-1][0]
        if time.time()-t0>19500: o.write(f'#LEFT\t{b}\t{c}\n'); continue
        try: chapter(b,c,z,ch,o)
        except Exception as e: o.write(f'#ERR\t{b}\t{c}\t{str(e)[:100]}\n')
        o.write(f'#DONE\t{b}\t{c}\n'); o.flush(); w+=m; print(b,c,ch[:40],m,'words',w,round(time.time()-t0),flush=True)
