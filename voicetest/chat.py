from common import *
import torch
from chatterbox.tts import ChatterboxTTS
torch.set_num_threads(4); torch.manual_seed(5)
m=ChatterboxTTS.from_pretrained('cpu'); m.prepare_conditionals('out/ref.wav',exaggeration=.6)
t=time.time(); parts=[]
for txt,g in [(VS,.9),(TRS,1.0),(PS,.4)]:
    s=sents(txt) if txt!=VS else [txt]
    for x in s: parts.append((m.generate(x,exaggeration=.6,cfg_weight=.35).numpy(),.3))
    parts.append(([0.],g))
save('chatterbox',parts,m.sr,time.time()-t,{})
