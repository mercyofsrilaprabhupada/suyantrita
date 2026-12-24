import sys,json,os,time,subprocess,hin as H,numpy as np
def sound(u):
    subprocess.run(['curl','-sL','--retry','4','--max-time','1200','-o','s.mp3',u]);return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','s.mp3','-ac','1','-ar','16000','-f','s16le','-'],capture_output=True).stdout,np.int16).astype(np.float32)/32768
H.sound=sound;n=sys.argv[1];os.makedirs('out',exist_ok=True)
if n in('31','72'):
    import whole;r=whole.one(int(n));json.dump(r,open(f'out/{n}.json','w'))
else:
    wh=H.WhisperModel('large-v3-turbo',device='cpu',compute_type='int8',cpu_threads=4);k,u=H.L[n];x=sound(u[0]);t0=time.time()
    seg,_=wh.transcribe(x,language='hi',beam_size=1,word_timestamps=True,condition_on_previous_text=False,vad_filter=True,vad_parameters={'min_silence_duration_ms':600});h=[(w.word.strip(),round(w.start,2)) for s in seg for w in s.words]
    W=[w for l in H.lines(int(n)) for w in l[1:].split()];a=[(H.key(w),t) for w,t in h];R=[(H.key(w),i) for i,w in enumerate(W)];C=H.match([q for q in a if q[0]],[q for q in R if q[0]]);json.dump({'n':len(W),'d':len(x)/16000,'H':h,'m':[(round(a,1),i) for a,i in C]},open(f'out/{n}.json','w'),ensure_ascii=False);print(n,len(W),len(h),len(C),round(time.time()-t0))
