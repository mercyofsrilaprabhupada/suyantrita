import json,time,urllib.request,urllib.parse,math,re,unicodedata,sys
def km(a,b,c,d):
    p=math.pi/180;h=math.sin((c-a)*p/2)**2+math.cos(a*p)*math.cos(c*p)*math.sin((d-b)*p/2)**2;return 12742*math.asin(math.sqrt(h))
bare=lambda s:unicodedata.normalize('NFD',s.replace('ṛ','ri').replace('ś','sh').replace('Ś','Sh').replace('ṣ','sh').replace('Ṣ','Sh').replace('Ṛ','Ri')).encode('ascii','ignore').decode()
H={'User-Agent':'trips-check/1.0 (one-time data check)'}
def nom(q,box=None):
    u='https://nominatim.openstreetmap.org/search?'+urllib.parse.urlencode({'q':q,'format':'jsonv2','limit':5,'countrycodes':'in,bd,np',**({'viewbox':box,'bounded':1} if box else {})})
    for _ in range(3):
        try: time.sleep(1.1); return [(float(r['lat']),float(r['lon']),r['display_name'][:110],r.get('type')) for r in json.load(urllib.request.urlopen(urllib.request.Request(u,headers=H),timeout=30))]
        except Exception as e: time.sleep(4)
    return []
G=json.load(open('geo.json'));i,n=map(int,sys.argv[1].split('/'));o=open(f'out-g{i}.txt','w')
for g in G[i::n]:
    id,nm,alt,town,talt,st,la,lo,cl,cn=g;R=[]
    names=[bare(re.sub(r'\(.*?\)','',nm)).strip()]+[bare(a) for a in alt[:2]]
    if id[:2]=='C:':
        for x in [bare(y) for y in re.split(r' and |,',nm)][:3]+names[1:]: R+=nom(f'{x}, {bare(st)}')
    else:
        box=f'{cn-.5},{cl+.5},{cn+.5},{cl-.5}'
        for x in names+[y.strip() for y in names[0].split(',')]: 
            if len(x)>3: R+=nom(x,box)
    # wikipedia too
    try:
        time.sleep(.3);u='https://en.wikipedia.org/w/api.php?'+urllib.parse.urlencode({'action':'query','generator':'search','gsrsearch':names[0]+' '+bare(town),'gsrlimit':3,'prop':'coordinates','format':'json'});d=json.load(urllib.request.urlopen(urllib.request.Request(u,headers=H),timeout=30))
        for p in d.get('query',{}).get('pages',{}).values():
            for c in p.get('coordinates') or []: R.append((c['lat'],c['lon'],'WP '+p['title'],''))
    except Exception: pass
    R=sorted([(round(km(la,lo,r[0],r[1]),1),)+tuple(r) for r in R]);o.write(json.dumps([id,nm,town,la,lo,R[:6]],ensure_ascii=False)+'\n');o.flush()
