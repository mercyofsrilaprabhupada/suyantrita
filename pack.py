# makes the small file with the times of every talk from the branch times-data:  python3 pack.py FOLDER
import json,glob,re,sys,zipfile,hashlib,os,collections
D=sys.argv[1];z={};S=[];C=collections.Counter();bad=[]
for f in sorted(glob.glob(D+'/out/*.json')):
    d=json.load(open(f));i=os.path.basename(f)[:-5];b,c=re.match(r'([A-Z]+)(\d+)$',i).groups()
    if d.get('bad'): C['error']+=1;bad.append(i);continue
    if not d.get('u'): C['no recording found']+=1;continue
    s=d['s'];S.append(s);C['marked' if s>=12 else 'address only']+=1
    if s<30: bad.append(i)
    u=d['u'] if re.fullmatch(r"https://s3\.amazonaws\.com/vanipedia/[A-Za-z0-9_./%()&,'+-]+\.mp3",d['u']) else ''
    if not u: C['address not usual']+=1
    p=d['p'] if s>=12 else [];q=[];x=y=0
    for k in range(0,len(p),2):
        t=round(p[k]*10);q+=[t-x,p[k+1]-y];x,y=t,p[k+1]
    z[f"{(0 if b=='LEC' else 5000)+int(c)}.txt"]=json.dumps([d['d'],d['n'],s,u,q],separators=(',',':'))
EXTRA=zipfile.ZipFile('/home/claude/app/test/TM.zip')
for k in EXTRA.namelist(): z.setdefault(k,EXTRA.read(k).decode())
o=zipfile.ZipFile('TM.zip','w',zipfile.ZIP_DEFLATED,compresslevel=9)
for k,v in sorted(z.items()):
    e=zipfile.ZipInfo(k,(2026,1,1,0,0,0));e.compress_type=zipfile.ZIP_DEFLATED;o.writestr(e,v)
o.close();r=open('TM.zip','rb').read();S.sort();print(len(z),'talks',len(r),'bytes',dict(C));print('sure words: middle',S[len(S)//2] if S else 0,'below 30%:',sum(x<30 for x in S))
print(json.dumps({'id':'TM','z':len(r),'h':hashlib.sha256(r).hexdigest()}));json.dump(bad,open('weak.json','w'))
