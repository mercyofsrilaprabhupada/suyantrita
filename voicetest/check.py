import glob,json,os,librosa,numpy as np
from faster_whisper import WhisperModel
w=WhisperModel('small.en',compute_type='int8')
try:
    import torch
    from speechbrain.inference.classifiers import EncoderClassifier
    c=EncoderClassifier.from_hparams(source='Jzuluaga/accent-id-commonaccent_ecapa',savedir='/tmp/acc')
except Exception as e: c=None; print('accent check failed',repr(e)[:300])
for f in sorted(glob.glob('out/*.wav')+['voice1.mp3']):
    y,sr=librosa.load(f,sr=16000); f0=librosa.pyin(y,fmin=50,fmax=350,sr=sr)[0]; f0=f0[~np.isnan(f0)]
    j='out/'+os.path.basename(f).rsplit('.',1)[0]+'.json'; d=json.load(open(j)) if os.path.exists(j) else {}
    acc=[]
    if c:
        for s in range(16*sr,len(y)-10*sr,10*sr):
            o,_,_,l=c.classify_batch(torch.tensor(y[s:s+10*sr])[None]); acc.append(l[0])
    d.update(pitch_hz=float(np.median(f0)),pitch_sd=float(np.std(12*np.log2(f0/np.median(f0)))),accent=acc,heard=' '.join(s.text.strip() for s in w.transcribe(y)[0])); json.dump(d,open(j,'w'),indent=1,ensure_ascii=False); print(d)
