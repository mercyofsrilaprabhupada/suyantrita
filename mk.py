"""mk.py pilot|all MACHINES : work.json = for each machine a list of [book, order, chapter, line, lines, first word, last word]"""
import json,sys,random,re
M=json.loads(open('/home/claude/app/www/more.js').read().split('window.MORE=')[1].rstrip(';\n'))['b'];A={}
for b,s in M.items():
    o=0
    for h in s.split(';'):
        c,l=h.split(':')
        for q in l.split('|'):
            p=q.split(',')
            if p[2][0]!='9': A[b,o]=[b,o,int(c),int(p[0]),int(p[1]),int(p[3]) if len(p)>3 and p[3] else 0,int(p[4]) if len(p)>4 and p[4] else 0]
            o+=1
print(len(A));N=int(sys.argv[2])
if sys.argv[1]=='pilot':
    G=json.load(open('gold.json'));L=[A[g[0],g[1]] for g in G]
else:
    L=list(A.values());random.seed(3);random.shuffle(L)
json.dump([L[i::N] for i in range(N)],open('work.json','w'));print([len(L[i::N]) for i in range(N)])
