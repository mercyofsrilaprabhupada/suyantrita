import json,glob,sys,collections
G=json.load(open('gold.json'));A={};B={}
for f in glob.glob(sys.argv[1]+'/out-1-*.txt'):
    for l in open(f):
        p=l.rstrip('\n').split('\t')
        if l[0]=='=': B[p[0][1:],int(p[1]),p[2]]=(p[3],int(p[4]))
        elif l[0]=='!': print(l)
        elif l[0]!='#': A[p[0],int(p[1])]=(p[2],p[3])
T=collections.defaultdict(collections.Counter)
for b,o,k,g in G:
    if (b,o) in A: T[g][B.get((b,o,k),('-',0))[1]]+=1
for g in(2,1,0): print('mine',g,sorted(T[g].items(),reverse=True))
print(len(A),'borders',collections.Counter(v[1] for v in A.values()),'texts 4+',len({x[:2] for x,v in B.items() if v[1]>=4}),'pairs asked',len(B),'pairs 4+',sum(v[1]>=4 for v in B.values()),'5:',sum(v[1]==5 for v in B.values()))
print(collections.Counter(k for (b,o,k),v in B.items() if v[1]>=4))
it={(x['id'],x['o']):x for x in json.load(open('/home/claude/f2/items.json'))}
N=dict(zip('abcdefghijkl','low lonely afraid angry lazy doubt proud mind laugh thank serve wonder'.split()))
gd={(b,o,k):g for b,o,k,g in G}
for (b,o,k),v in sorted(B.items()):
    if v[1]>=4: print(f'[{N[k]} {v} mine={gd.get((b,o,k),"?")}] {b}.{o}',it[b,o]['x'].replace('\n',' / ')[:420])
