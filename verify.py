import json,sys,os,time
from judge import serve,post
SYS="""You check a retelling against its source book, sentence by sentence. The readers are devotees, and nothing wrong may be told about the Lord and His devotees. The sentences of the retelling are numbered. For each number write one line: the number and one letter.
S = the source says this (other words, a shorter form or an obvious conclusion are fine)
X = the source says something different: another person, place, number, time, order, relation or outcome, or the words are given to a wrong speaker. After X write in a few words what the source says
Q = the sentence puts words or thoughts into somebody's mouth that the source does not have, not even in meaning
N = the source given here does not speak about this
Do not use your own knowledge. The source may be shortened, so use X only when it really disagrees. Write nothing else."""
def ask(x):
    n=len(x['s']); g='root ::= '+' "\\n" '.join(f'"{k+1} " v' for k in range(n))+'\nv ::= "S" | "N" | "Q" | "X " [^\\n]{3,160}'
    u=f"SOURCE\n{x['src']}\n\nRETELLING: {x['w']}\n"+'\n'.join(f'{k+1}. {s}' for k,s in enumerate(x['s']))
    r=post('/v1/chat/completions',{'messages':[{'role':'system','content':SYS},{'role':'user','content':u}],'temperature':0,'max_tokens':6*n+500,'grammar':g,'chat_template_kwargs':{'enable_thinking':False}}); return r['choices'][0]['message']['content']
if __name__=='__main__':
    i,n=map(int,sys.argv[1].split('/')); W=json.load(open('ask.json')); W.sort(key=lambda x:-len(x['src'])); W=W[i::n]; import judge,subprocess
    serve('m.gguf'); t0=time.time(); o=open(f'out-v{i}.txt','w')
    for k,x in enumerate(W):
        if time.time()-t0>19000: break
        try: a=ask(x)
        except Exception as e: a='ERR '+str(e)[:200]
        o.write(json.dumps([x['i'],a],ensure_ascii=False)+'\n'); o.flush()
        if k%10==0: print(k,round(time.time()-t0),x['i'],a[:300].replace('\n',' / '),flush=True)
    print('done',k+1,'of',len(W),round(time.time()-t0))
