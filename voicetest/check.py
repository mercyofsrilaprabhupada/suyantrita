import glob,json,librosa,numpy as np
from faster_whisper import WhisperModel
w=WhisperModel('small.en',compute_type='int8')
for f in sorted(glob.glob('out/*.mp3')):
    y,sr=librosa.load(f,sr=16000); f0=librosa.pyin(y,fmin=50,fmax=350,sr=sr)[0]; f0=f0[~np.isnan(f0)]
    txt=' '.join(s.text.strip() for s in w.transcribe(y,word_timestamps=False)[0])
    j=f[:-3]+'json'; d=json.load(open(j)); d.update(pitch_hz=float(np.median(f0)),pitch_sd_semitones=float(np.std(12*np.log2(f0/np.median(f0)))),heard=txt); json.dump(d,open(j,'w'),indent=1); print(d)
