# Adds the newest kirtans of the approved channels to the list. Only titles and addresses; lectures and anything doubtful stay out.
import json,re,sys,unicodedata
P=lambda t:unicodedata.normalize('NFD',t).encode('ascii','ignore').decode().lower()
# channels that hold only kirtans, and channels where the title must say that it is one
ONLY={'charmcitykirtans':'Charm City Kirtans','forest-fire-kirtans':'Forest Fire Kirtans','windycitykirtans':'Windy City Kirtans','cityofangelskirtans':'City of Angels Kirtans','ramanretikirtan':'New Raman Reti Kirtans','kirtan-canberra':'Kirtan Canberra','concretejunglekirtan':'Concrete Jungle Kirtan','themayapuris':'The Mayapuris','jahnavi_harrison':'Jahnavi Harrison','gokirtan':'GoKirtan'}
MIXED={'iskconbangalore':'ISKCON Bangalore','fan-the-spark':'Fan The Spark','srila-prabhupada-vani':'Srila Prabhupada Vani','iskcondesiretree':'ISKCON Desire Tree','premasindhu':"Kalachandji's",'harekrishnaradio':'Hare Krishna Radio'}
YES=re.compile(r'kirtan|kirtana|bhajan|sankirtan|harinam|hare krishna|hare krsna|maha.?mantra|arati|aarti|astakam|ashtakam|damodarast|gaura chande|radha madhava|jaya radha|narasimha|nrsimha|govindam|gurvast|six gosvami|tulasi|samsara|prayers')
TALK=re.compile(r'\b(sb|bg|cc|noi|nod)\.? ?\d|\bverse\b|\bclass\b|\bcourse\b|lecture|seminar|katha\b|\btalk\b|chapter|purport|q ?& ?a|podcast|interview|exploration|youth jam|samhita|spoken|audiobook|discourse')
BAD=re.compile(r'\bremix|\bdj\b|\btrap\b|\bedm\b|\brap\b|bollywood|\bfilm|\bmovie|py+a+r|\bishq|\bromantic|\bsex|\bparty\b|\bclub\b|\blove song|\bdance mix|hip.?hop')
L=json.load(open(sys.argv[1]));F=json.load(open(sys.argv[2]));have={t[1] for t in L['tracks']};names=[x[0] for x in L['lists']];S=[(i,[w for w in P(s).split() if w not in('prabhu','swami','das','bhakti')]) for i,s in enumerate(L['singers'])];new=[];out=[]
for u,v in F.items():
    if '/' in u or u not in {**ONLY,**MIXED}: continue
    for x in v:
        if len(x)<4: continue
        t,a,d=' '.join(x[1].split()),x[2].replace('https://soundcloud.com/','').split('?')[0],x[3];p=P(t)
        if not t or a in have or a.count('/')!=1 or d<90000: continue
        if BAD.search(p) or TALK.search(p) or (u in MIXED and not YES.search(p)): out.append((u,t));continue
        n={**ONLY,**MIXED}[u];i=next((k for k,z in enumerate(names) if z==n),None)
        if i is None: L['lists'].append([n,'Newest kirtans of this channel','']);names.append(n);i=len(names)-1
        w=re.split(r'[^a-z]+',p);g=[k for k,q in S if q and all(z in w for z in q)];L['tracks'].append([t[:110],a,i,g]);have.add(a);new.append((n,t))
# the chosen first list stays; after it the newest come first, and the very old ones go when the list is long
B=L['b'];o=L['tracks'];k=len(new);L['tracks']=(o[:B]+o[len(o)-k:]+o[B:len(o)-k])[:1000]
if k: L['v']+=1
if not any(len(x)>=4 for v in F.values() for x in v): sys.exit('Nothing was found, the list stays as it is')
json.dump(L,open(sys.argv[3],'w'),ensure_ascii=False,separators=(',',':'));print(len(new),'new,',len(out),'left out');[print('+',*x) for x in new];[print('-',*x) for x in out]
