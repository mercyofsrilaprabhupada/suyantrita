# Every two months another set of photographs. The sets stand on the branch "library" (sets/PIC-0.zip ...); the date alone says which one is due.
# Usage: rotate.py LISTEN.json LIBRARY_FOLDER [YYYY-MM]   Prints the number of the set when something has to change, otherwise nothing.
import sys,json,glob,hashlib,zipfile,datetime,shutil
f,lib=sys.argv[1:3];n=len(glob.glob(lib+'/sets/PIC-*.zip'));assert n>1
y,m=map(int,sys.argv[3].split('-')) if len(sys.argv)>3 and sys.argv[3] else (datetime.date.today().year,datetime.date.today().month)
k=max(0,(y*12+m-(2027*12+1))//2)%n                       # Jan 2027: 0, Mar: 1, May: 2, Jul: 3, Sep: 0 ...
p=f'{lib}/sets/PIC-{k}.zip';r=open(p,'rb').read();h=hashlib.sha256(r).hexdigest();z=zipfile.ZipFile(p)
assert z.testzip() is None and json.loads(z.read('i.json'))['n']==len(z.namelist())-1
t=open(f,encoding='utf-8').read();j=json.loads(t)
if j.get('pic',{}).get('h')!=h:
    j['pic']={'id':'PIC','z':len(r),'h':h};shutil.copy(p,lib+'/PIC.zip')
    open(f,'w',encoding='utf-8').write(json.dumps(j,ensure_ascii=False,separators=(',',':'))+('\n' if t.endswith('\n') else ''));print(k)
