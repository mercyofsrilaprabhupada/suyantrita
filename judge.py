"""Sorts the pastimes: is it really a pastime, and which qualities and feelings does it show. The words themselves are never changed, only letters are written."""
import json,re,sys,zipfile,subprocess,time,urllib.request,os
from concurrent.futures import ThreadPoolExecutor
SYS="""You sort passages from biographies and memories of Śrīla Prabhupāda (also called Swamiji, the Swami, Abhay, A. C. Bhaktivedanta Swami), a saintly teacher. A student chooses a quality or a feeling, and the app shows him a passage that clearly fits. Read the passage and answer in one line:
kind=? qualities=? feelings=?

KIND
A = something that happened with Śrīla Prabhupāda on some occasion: he does, says or answers something, and it makes sense by itself
B = how he usually lived or behaved, told with real details, or his own words told on an occasion with a clear lesson
C = not a pastime: thanks and acknowledgements, words of an author or editor about the book, lists, business and management, the author's own life or thoughts or general praise in which he hardly acts, history or places without him, or something that cannot be understood by itself

QUALITIES that Śrīla Prabhupāda himself shows in this passage by what he does or says. Give only those that are clearly shown, the strongest first, at most 3. If none is clear, write -
A Merciful: gives mercy to someone who does not deserve it, forgives a mistake
B Makes no one an enemy: does not quarrel or take offence, wishes well even to those who oppose or insult him
C Truthful: speaks the plain truth without flattery or compromise
D Equal to everyone: treats rich and poor, high and low, friend and stranger the same
E Faultless: his acts and character are spotless, he does each thing perfectly
F Magnanimous: gives generously, gives away gifts, food, money, time or Kṛṣṇa to others
G Mild: gentle, soft and tender in speech or behaviour
H Clean: cleanliness, washing, bathing, teaching others to clean
I Simple, without possessions: lives simply, few belongings, poverty accepted gladly, renounced
J Works for everyone's good: labours for the welfare of all people, wants to help or save the world
K Peaceful: stays calm and undisturbed in noise, danger, trouble or loss
L Surrendered to Kṛṣṇa: depends on Kṛṣṇa, prays, trusts His arrangement
M Desireless: wants nothing for himself, no name, comfort or reward
N Not eager for worldly things: not attracted by wealth, sights, luxury or material success
O Steady: fixed, keeps his duties and habits every day, does not stop in spite of difficulty, age or illness
P Self-controlled: master of senses, anger, sleep, tongue and mind
Q Eats only what is needed: eats little or simply, moderation in food
R Alert and aware: notices small details, knows what is going on, careful
S Respectful to all: gives honour and respect to others, thanks them, courteous
T Humble, without pride: takes no credit, calls himself a servant, gives credit to his spiritual master
U Grave: serious, deep, sober, stern when needed
V Compassionate: feels others' suffering, cares for a sick, sad or lost person, sheds tears for them
W Friendly: warm, affectionate, jokes and laughs with people, makes them feel at home
X Poetic: poetry, songs, singing, beautiful comparisons, a play on words
Y Expert: skilful, shows how to do something, cooks, plays, builds, solves, answers cleverly
Z Speaks when needed: silence, few words, a glance or nod instead of words

FEELINGS of the student for whom this passage would clearly help. At most 2, the best first. If none is clear, write -
a I feel demotivated: he encourages someone, or goes on after failure
b I feel alone: he comforts, his presence, love in separation, someone who feels left out is welcomed
c I am worried or afraid: fear or worry is taken away, protection, courage
d I am angry or hurt by someone: tolerance, forgiving, a quarrel is settled
e I feel lazy or tired: his energy, rising early, working hard in spite of age
f I have doubts: a question or doubt is answered, faith becomes strong
g I feel proud: pride is corrected, or real humility
h My mind wanders: attentive chanting or hearing, control of the mind
i I want to smile: a funny moment, a joke, laughter
j Gratitude: he thanks someone or teaches to be thankful, someone is deeply thankful to him
k I want to serve: how to serve, preach, distribute books or offer something with devotion
l Extraordinary: something miraculous, mystic or astonishing, he knows what nobody told him

Example of an answer: kind=A qualities=G,V feelings=b"""
GR=r'''root ::= "kind=" [ABC] " qualities=" q " feelings=" f
q ::= "-" | [A-Z] | [A-Z] "," [A-Z] | [A-Z] "," [A-Z] "," [A-Z]
f ::= "-" | [a-l] | [a-l] "," [a-l]'''
def post(path,d,port=8080):
    r=urllib.request.Request(f'http://127.0.0.1:{port}{path}',json.dumps(d).encode(),{'Content-Type':'application/json'}); return json.load(urllib.request.urlopen(r,timeout=900))
def ask(title,text):
    w=text.split(); text=' '.join(w[:420]); r=post('/v1/chat/completions',{'messages':[{'role':'system','content':SYS},{'role':'user','content':f'Book: {title}\nPassage:\n{text}'}],'temperature':0,'max_tokens':40,'grammar':GR,'cache_prompt':True,'chat_template_kwargs':{'enable_thinking':False,'reasoning_effort':'low'}}); return r['choices'][0]['message']['content']
def serve(model):
    p=subprocess.Popen(['./llama/llama-server','-m',model,'-c','12288','-t','4','--port','8080','--jinja','-np','1','-fa','on']+(['--reasoning-budget','0']),stdout=open('srv.log','w'),stderr=subprocess.STDOUT)
    for _ in range(300):
        try: urllib.request.urlopen('http://127.0.0.1:8080/health',timeout=2); return p
        except Exception: time.sleep(2)
        if p.poll() is not None: break
    print(open('srv.log').read()[-3000:]); sys.exit(1)
def pieces():
    M=json.loads(open('more.js').read().split('window.MORE=')[1].rstrip(';\n')); T=json.load(open('titles.json')); P=[]
    for b,s in M['b'].items():
        z=zipfile.ZipFile(f'{b}.zip'); o=0
        for h in s.split(';'):
            c,l=h.split(':'); L=z.read(c+'.txt').decode().split('\n')
            for q in l.split('|'):
                p=q.split(','); a,n=int(p[0]),int(p[1]); P.append((f'{b}.{o}',T.get(b,b),'\n'.join(x[1:] for x in L[a:a+n] if x and x[0]!='#'))); o+=1
    return P
if __name__=='__main__':
    mode,model,name=sys.argv[1:4]
    if mode=='pilot': F=json.load(open('hand.json')); W=[(f[0],f[1],f[2]) for f in F]
    else:
        i,n=map(int,sys.argv[4].split('/')); W=pieces()[i::n]
    serve(model); t0=time.time(); lim=float(os.environ.get('LIM','20000')); out=open(f'out-{name}.txt','w')
    for k,(i,t,x) in enumerate(W):
        if time.time()-t0>lim: break
        try: a=ask(t,x)
        except Exception as e: a='ERR '+str(e)[:80]
        out.write(f'{i}\t{a}\n'); out.flush()
        if k%50==0: print(k,round(time.time()-t0),i,a,flush=True)
    print('done',k+1,'of',len(W),round(time.time()-t0),'s')
