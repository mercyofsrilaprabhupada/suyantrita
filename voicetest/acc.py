import glob,librosa,torch
from speechbrain.inference.classifiers import EncoderClassifier
c=EncoderClassifier.from_hparams(source='Jzuluaga/accent-id-commonaccent_ecapa',savedir='/tmp/acc')
L=c.hparams.label_encoder; i=L.encode_label('indian')
for f in sorted(glob.glob('voicetest/in/*.mp3')):
    y,sr=librosa.load(f,sr=16000); r=[]
    for s in range(0 if 'up_' in f else 16*sr,len(y)-10*sr,10*sr):
        o,_,_,l=c.classify_batch(torch.tensor(y[s:s+10*sr])[None]); r.append((l[0],int((o[0]>o[0][i]).sum())+1,round(float(o[0][i]),2)))
    print('RES',f,r)
# second
