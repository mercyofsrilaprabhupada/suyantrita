import re,sys,glob,json,subprocess,os,urllib.request,difflib,unicodedata
from faster_whisper import WhisperModel
def nm(s):
    s=unicodedata.normalize('NFD',s).replace('\u093c','').replace('\u0901','\u0902');return re.findall('[\u0900-\u0963]+',s)
fs=sys.argv[1:];M=WhisperModel('large-v3-turbo',device='cpu',compute_type='int8',cpu_threads=4);os.makedirs('out',exist_ok=True)
for f in fs:
    x=open(f'd/{f}.txt',encoding='utf8').read();u=re.search(r'https?:\S+?\.mp3',x)
    if not u: print(f,'no mp3');continue
    try:
        open('a.mp3','wb').write(urllib.request.urlopen(urllib.request.Request(u[0].replace('http:','https:'),headers={'User-Agent':'Mozilla/5.0'}),timeout=300).read())
        L=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0','a.mp3'],capture_output=True,text=True).stdout)
        T=nm(x);S=set(T);G={tuple(T[i:i+3]) for i in range(len(T)-2)};R=[]
        for p in (.2,.45,.7):
            subprocess.run(['ffmpeg','-v','error','-y','-ss',str(L*p),'-t','100','-i','a.mp3','-ac','1','-ar','16000','c.wav'])
            import numpy as np,wave;wv=wave.open('c.wav');au=np.frombuffer(wv.readframes(wv.getnframes()),np.int16).astype(np.float32)/32768;seg,_=M.transcribe(au,language='hi',beam_size=2,condition_on_previous_text=False,vad_filter=True);t=' '.join(s.text for s in seg);w=nm(t)
            g=[tuple(w[i:i+3]) for i in range(len(w)-2)];R.append([len(w),round(sum(k in S for k in w)/max(1,len(w)),2),round(sum(k in G for k in g)/max(1,len(g)),2),t[:400]])
        o=dict(f=f,L=L,n=len(T),R=R)
    except Exception as e: o=dict(f=f,err=str(e))
    json.dump(o,open(f'out/{f}.json','w'),ensure_ascii=False);print(f,json.dumps(o,ensure_ascii=False)[:300],flush=True)
