import urllib.request,urllib.parse,time,os,json
os.makedirs('out',exist_ok=True);R={}
def g(u):
    for i in range(4):
        try: return urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'SuyantritaApp/1.8 (free educational app)'}),timeout=60).read()
        except Exception as e: err=str(e);time.sleep(4*(i+1))
    return ('ERR '+err).encode()
for n,t in enumerate(open('pages.txt',encoding='utf8').read().strip().split('\n')):
    q=urllib.parse.quote(t.replace(' ','_'))
    a=g('https://vanisource.org/w/index.php?action=raw&title='+q);open(f'out/{n:03}.txt','wb').write(('TITLE '+t+'\n').encode()+a);R[t]=len(a);time.sleep(.5)
json.dump(R,open('out/index.json','w'),ensure_ascii=False,indent=0);print(R)
