"""Marks for the 12 feelings, 1 to 5, for each pastime. Only numbers are written, never words of the books. Step 1: all feelings together. Step 2: each 4 and 5 is looked at again alone. Also: does the text begin and end properly."""
import json,re,sys,zipfile,subprocess,time,urllib.request,os
F={'a':('I feel demotivated','Someone has failed, lost courage or stands before something too hard, and Śrīla Prabhupāda encourages him, or he himself goes on after failure and loss, or he teaches patience and trying again. The reader gets new courage. NOT: only delays, money problems, troubles of a building project, news about the movement, or people who are just happy.'),
'b':('I feel alone','A lonely, new, shy, forgotten or far away person is seen, welcomed, remembered or comforted by him, or he is alone himself and depends on Kṛṣṇa, or he explains that Kṛṣṇa or the spiritual master is always with us, or love in separation. The reader feels that he is not alone. NOT: only a crowd that greets him, a funny talk, a devotee who happens to be in the same room.'),
'c':('I am worried or afraid','Somebody is worried, afraid, in danger, ill or grieving, and he gives courage, protection, calm or a clear answer, or he himself stays without fear. The worry really gets smaller. NOT: someone who is afraid of being scolded, a police or travel story without comfort, a description of a journey.'),
'd':('I am angry or hurt by someone','A person is insulted, wronged, criticised or angry, and he tolerates, forgives, stays kind, settles the quarrel or teaches how to bear it. NOT: he himself scolds a disciple, an argument about philosophy, a misunderstanding about work.'),
'e':('I feel lazy or tired','His great energy, rising early, working through the night or in spite of old age and illness, or he corrects laziness, sleep or wasted time. The reader wants to get up and act. NOT: only a busy day, a journey, cleaning or a programme that is described.'),
'f':('I have doubts','A real doubt or a hard question about God, the soul, the scriptures, the spiritual master or this path is asked, and his answer is given in the text and is clear. NOT: a practical question, a visit, plans, a question without his answer.'),
'g':('I feel proud','Pride, wish for praise or false prestige is corrected, or he himself shows real humility, takes no credit, calls himself a servant. NOT: he is only displeased about bad work, dirt or cost.'),
'h':('My mind wanders','Chanting or hearing with attention, how to bring the mind back, how to control the mind and senses, being fully absorbed in one thing. NOT: a text in which chanting only happens.'),
'i':('I want to smile','A really funny moment, a joke of his, a charming scene with a child, laughter. A reader who does not know the persons smiles. NOT: a serious talk in which someone smiles once.'),
'j':('Gratitude','He thanks someone, remembers what others did for him, teaches to be thankful, or someone is deeply thankful to him and says why. NOT: only that somebody was happy or got something.'),
'k':('I want to serve','He shows or explains how to serve, cook, clean, preach, give books or offer something with love, or a small service is accepted with joy, so that the reader wants to do something too. NOT: business, management, plans, prices, travel news.'),
'l':('Extraordinary','Something that nobody can explain: he knows what nobody told him, a dream with a command, a prophecy that came true, a wonderful protection or healing. NOT: great success, big crowds, skill or wisdom.')}
K=list(F)
SYS='''You check passages from biographies and memories of Śrīla Prabhupāda (also called Swamiji, the Swami, Abhay, A. C. Bhaktivedanta Swami), a saintly teacher. In an app a student taps how he feels, and one passage is shown to him alone, without anything before or after it. Say for each of the 12 feelings how well this passage fits, with a mark:
5 = exactly this. The feeling or its remedy is the centre of the passage, and the student will feel that it was chosen for him.
4 = it fits well and clearly helps.
3 = it touches this only a little or beside something else.
2 = one has to search for a connection.
1 = no connection.
Be strict. Most passages get 1 or 2 for nearly every feeling. Many passages fit no feeling at all: then no mark is higher than 3. A 4 or 5 for more than two feelings is rare. Judge only what really stands in the passage, not what one could think about it.

THE FEELINGS
'''+'\n'.join(f'{k} {n}: {d}' for k,(n,d) in F.items())+'''

Then look at the borders of the passage, because it is shown alone:
begin = y if a reader who sees nothing else understands from the first lines who it is and what it is about; n if it starts in the middle of a scene or a talk (He turned again, But this, Then they), or with the end of another story.
end = y if the happening or talk has come to its end; n if it stops before the answer, before what happened, or if the last lines already begin another story.

Answer in exactly this form. In "about" say in at most 25 words what happens and what a student gets from it:
about: ...
a1 b1 c1 d1 e1 f1 g1 h1 i1 j1 k1 l1
begin=y end=y'''
GR='root ::= "about: " [^\\n]{10,220} "\\n" '+' " " '.join(f'"{k}" [1-5]' for k in K)+' "\\nbegin=" [yn] " end=" [yn]'
def S2(k): return f'''In an app a student taps how he feels, and one passage about Śrīla Prabhupāda (also called Swamiji, the Swami, Abhay) is shown to him alone. You are the last strict check before it goes to thousands of students. The student tapped: "{F[k][0]}".
What belongs there: {F[k][1]}
Read the passage as this student. First say in at most 25 words what he would think when he reads it. Then give a mark:
5 = it goes to the heart of this feeling, one of the best that could be shown
4 = it clearly fits, he understands why he got it
3 = partly, he has to think why he got it
2 = hardly
1 = not at all
If you hesitate between two marks, take the lower one.
Answer in exactly this form:
thinks: ...
mark=1'''
G2='root ::= "thinks: " [^\\n]{10,220} "\\nmark=" [1-5]'
def post(path,d,port=8080):
    r=urllib.request.Request(f'http://127.0.0.1:{port}{path}',json.dumps(d).encode(),{'Content-Type':'application/json'}); return json.load(urllib.request.urlopen(r,timeout=900))
def say(s,u,g,n): return post('/v1/chat/completions',{'messages':[{'role':'system','content':s},{'role':'user','content':u}],'temperature':0,'max_tokens':n,'grammar':g,'cache_prompt':True,'chat_template_kwargs':{'enable_thinking':False}})['choices'][0]['message']['content']
def serve(model):
    p=subprocess.Popen(['./llama/llama-server','-m',model,'-c','12288','-t','4','--port','8080','--jinja','-np','1','-fa','on','--reasoning-budget','0'],stdout=open('srv.log','w'),stderr=subprocess.STDOUT)
    for _ in range(300):
        try: urllib.request.urlopen('http://127.0.0.1:8080/health',timeout=2); return p
        except Exception: time.sleep(2)
        if p.poll() is not None: break
    print(open('srv.log').read()[-3000:]); sys.exit(1)
ZZ={}
def text(b,c,l,n,s,e):
    """The words of one pastime, the same as in the app: from word s of its first line to word e of its last line."""
    if (b,c) not in ZZ: ZZ[b,c]=zipfile.ZipFile(f'{b}.zip').read(f'{c}.txt').decode().split('\n')
    L=ZZ[b,c]; w=''
    for x in L[:l+1]:
        if x[:1]=='k': w=x[1:]
    q=[x[1:] for x in L[l:l+n] if x and x[0]!='#']
    if e and q: q[-1]=' '.join(q[-1].split()[:e])
    if s and q: q[0]=' '.join(q[0].split()[s:])
    return w,'\n'.join(q)
def user(b,w,t):
    a=t.split(' '); 
    if len(a)>700: t=' '.join(a[:450])+' … '+' '.join(a[-250:])
    return f'Book: {T.get(b,b)}\n'+(f'Told by: {w}\n' if w and w!='Prabhupāda' else '')+f'Passage:\n{t}'
T=json.load(open('titles.json'))
if __name__=='__main__':
    step,i=sys.argv[1],int(sys.argv[2]); W=json.load(open('work.json'))[i]; serve('m.gguf'); t0=time.time(); lim=float(os.environ.get('LIM','20000')); out=open(f'out-{step}-{i}.txt','w'); d=0
    for r in W:
        if time.time()-t0>lim: out.write('#LEFT '+json.dumps(r)+'\n'); continue
        b,o,c,l,n,s,e=r[:7]; w,t=text(b,c,l,n,s,e); u=user(b,w,t); d+=1
        try:
            if step=='1':
                a=say(SYS,u,GR,190); m=re.search(r'\n((?:[a-l][1-5] ?)+)\nbegin=(.) end=(.)',a); mk=re.sub('[^1-5]','',m[1]); out.write(f'{b}\t{o}\t{mk}\t{m[2]}{m[3]}\n')
                if step=='1' and m:
                    for k,v in zip(K,mk):
                        if v>='4': a2=say(S2(k),u,G2,130); out.write(f'={b}\t{o}\t{k}\t{v}\t{a2[-1]}\n')
        except Exception as x: out.write(f'!{b}\t{o}\t{str(x)[:80]}\n')
        out.flush()
        if d%20==0: print(d,round(time.time()-t0),flush=True)
    print('done',d,'of',len(W),round(time.time()-t0),'s')
