import sys,json,time,re,os,subprocess,importlib
import times as T,align as A,numpy as np
from faster_whisper import WhisperModel
M=WhisperModel('small.en',device='cpu',compute_type='int8',cpu_threads=4);os.makedirs('out',exist_ok=True);R=json.load(open('rough.json'))
for id in sys.argv[1:]:
    b,c=re.match(r'([A-Z]+)(\d+)',id).groups();W=T.text(b,int(c));o=R[id];t0=time.time();x=T.sound(o['u']);t1=time.time();p=subprocess.run(['ffprobe','-v','error','-show_entries','format=duration,bit_rate:stream=codec_name,sample_rate,duration','-of','json',o['u']],capture_output=True,text=True).stdout
    head=subprocess.run(f"curl -s -r 0-3000 '{o['u']}' | strings | grep -oE 'Xing|Info|VBRI|LAME[0-9.]*' | sort | uniq -c",shell=True,capture_output=True,text=True).stdout
    E=A.emit(x);t2=time.time();q=o['p'];f=A.fine(E,list(zip(q[::2],q[1::2])),W,T.norm);t3=time.time();H=T.hear(x,M);t4=time.time();C=T.match(H,W);g=A.fine(E,[(float(a),int(b)) for a,b in C],W,T.norm) if len(C)>20 else {}
    d={'d':len(x)/16000,'n':len(W),'sec':[round(v,1) for v in(t1-t0,t2-t1,t3-t2,t4-t3)],'probe':p,'head':head,'fine':{k:(round(v[0],2),round(v[1],2)) for k,v in f.items()},'fine2':{k:(round(v[0],2),round(v[1],2)) for k,v in g.items()},'small':[(round(float(a),2),int(b)) for a,b in C]};json.dump(d,open(f'out/{id}.json','w'));print(id,d['d'],d['sec'],len(W),len(f),len(g),len(C),flush=True)
