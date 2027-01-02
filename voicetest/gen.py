import torch,soundfile as sf,os
from chatterbox.vc import ChatterboxVC
from faster_whisper import WhisperModel
import librosa,numpy as np
torch.set_num_threads(4); torch.manual_seed(3); os.makedirs('out',exist_ok=True)
m=ChatterboxVC.from_pretrained('cpu'); w=WhisperModel('small.en',compute_type='int8'); R=24000
V={k:sf.read(k+'.wav')[0] for k in('v1','v2')}
def heard(f): return ' '.join(s.text for s in w.transcribe(librosa.load(f,sr=16000)[0],initial_prompt=None)[0])
def voiced(a):
    y=np.abs(a); f=480; e=np.array([y[i:i+f].max() for i in range(0,len(y),f)]); q=0
    for i in range(int(4*R/f),len(e)):
        q=q+1 if e[i]<.012 else 0
        if q*f/R>=.75: return a[:int((i-q)*f+.2*R)]
    return a
for s in('omega','psi'):
    a=voiced(sf.read(f's_{s}.wav')[0]); sf.write(f's_{s}c.wav',a,R); print('RES src',s,round(len(a)/R,1),heard(f's_{s}c.wav'))
    for k,b,e in(('v1',12.9,24.7),('v2',14.1,23.9)):
        sf.write('ref.wav',V[k][int(b*R):int(e*R)],R)
        o=m.generate(f's_{s}c.wav',target_voice_path='ref.wav').numpy().reshape(-1); f=f'out/{k}_{s}.wav'; sf.write(f,o,m.sr); print('RES',f,round(len(o)/m.sr,1),heard(f))
