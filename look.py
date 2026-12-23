# Asks SoundCloud's own embedded player what the approved channels hold: title, address, length. Nothing is downloaded.
import json,sys,time
from playwright.sync_api import sync_playwright
CH=sys.argv[1:];out={}
PAGE='''<!doctype html><iframe id=f allow=autoplay width=500 height=400 src="https://w.soundcloud.com/player/?url=https%3A%2F%2Fsoundcloud.com%2F{u}&auto_play=false&visual=false"></iframe><script>
const f=document.getElementById('f');window.R=0;window.S=null;window.C=null;const q=(m,v)=>f.contentWindow.postMessage(JSON.stringify(v===undefined?{method:m}:{method:m,value:v}),'https://w.soundcloud.com');window.q=q;
addEventListener('message',e=>{if(e.source!==f.contentWindow)return;let d;try{d=JSON.parse(e.data)}catch(x){return}if(d.method==='ready')R=1;if(d.method==='getSounds')S=d.value;if(d.method==='getCurrentSound')C=d.value});f.onload=()=>setTimeout(()=>q('addEventListener','ready'),800);</script>'''
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page()
    for u in CH:
        pg.route('https://localhost/*',lambda r,_q,u=u:r.fulfill(status=200,content_type='text/html',body=PAGE.replace('{u}',u.replace('/','%2F'))));L=[]
        try:
            pg.goto('https://localhost/x');pg.wait_for_function('R===1',timeout=25000);time.sleep(1.5);pg.evaluate("q('getSounds')");pg.wait_for_function('S!==null',timeout=15000);S=pg.evaluate("S.map(x=>[x.id,x.title||'',x.permalink_url||'',x.duration||0,(x.user||{}).username||''])");L=S
        except Exception as e: L=[str(e)[:80]]
        out[u]=L;print(u,len(L),sum(1 for x in L if len(x)>1 and x[1]),L[:2],flush=True);pg.unroute('https://localhost/*')
json.dump(out,open('found.json','w'),ensure_ascii=False)
