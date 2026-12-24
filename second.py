import json,sys,time
import judge
from judge import SYS,post,serve,pieces,ask
D={'silent':'He speaks only when it is needed: his silence, very few words, a glance or nod instead of words is what this passage is about','fault':'His conduct is shown as spotless or perfect in every detail','mind':'It would help a student whose mind wanders: attentive chanting or hearing, or controlling the mind, is what this passage teaches','clean':'Cleanliness is an important part: he keeps himself or things clean, or teaches others to clean','eat':'He eats little or simply, or teaches moderation in food','desireless':'He wants nothing for himself: no name, comfort, money or reward','kind':'He is merciful: he forgives a mistake, or gives his mercy to someone who does not deserve it','thank':'It is about gratitude: he thanks someone, teaches to be thankful, or somebody is deeply thankful to him','meek':'He is not attracted by wealth, sights, luxury or success of this world','wonder':'Something extraordinary happens: miraculous, mystic or astonishing, or he knows something that nobody told him','poet':'He is poetic: he makes or quotes poetry or songs, sings, uses a beautiful comparison or a play on words','equal':'He treats rich and poor, high and low, friend and stranger the same'}
def yn(sys_,u):
    r=post('/v1/chat/completions',{'messages':[{'role':'system','content':sys_},{'role':'user','content':u}],'temperature':0,'max_tokens':4,'grammar':'root ::= "yes" | "no"','chat_template_kwargs':{'enable_thinking':False}}); return r['choices'][0]['message']['content']
i,n=map(int,sys.argv[1].split('/')); S=json.load(open('second.json')); T={a:(t,x) for a,t,x in pieces()}; H=dict(json.load(open('handall.json'))); tx=lambda k:' '.join((T[k][1] if k in T else H[k]).split()[:400])
W=([('u',k) for k in S['u']]+[('w',*x) for x in S['w']]+[('p',*x) for x in S['p']])[i::n]; serve('m.gguf'); t0=time.time(); o=open(f'out-b{i}.txt','w')
for k,x in enumerate(W):
    try:
        if x[0]=='u': a=ask(*T[x[1]])
        elif x[0]=='w': a=yn('You judge passages from the life of Śrīla Prabhupāda, a saintly teacher. Answer yes only if the statement clearly fits what happens in the passage, not only a single word in it. Otherwise answer no.',f'PASSAGE\n{tx(x[1])}\n\nSTATEMENT\n{D[x[2]]}.\nDoes it clearly fit?')
        else: a=yn('You compare two passages from different biographies of Śrīla Prabhupāda. Answer yes only if both tell the same event: the same occasion, with the same main happening or the same words spoken. Similar topics or similar habits are not enough: then answer no.',f'PASSAGE 1\n{tx(x[1])}\n\nPASSAGE 2\n{tx(x[2])}\n\nDo both tell the same event?')
    except Exception as e: a='ERR '+str(e)[:90]
    o.write(json.dumps([*x,a],ensure_ascii=False)+'\n'); o.flush()
print('done',len(W),round(time.time()-t0))
