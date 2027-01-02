from common import *
import sys,subprocess,os
n=sys.argv[1]; os.makedirs('out',exist_ok=True)
def deep(a,b): subprocess.run(['ffmpeg','-v','error','-y','-i',a,'-af','rubberband=pitch=0.79','-ar','24000',b],check=True)
if n in('omega','psi'):
    from kokoro import KPipeline
    import numpy as np, soundfile as sf
    H="देहिनोऽस्मिन्यथा देहे, कौमारं यौवनं जरा। तथा देहान्तरप्राप्तिर् धीरस्तत्र न मुह्यति॥"
    for name,lang,t,s in [('verse','h',H,.8),('ref','b',TR,.9)]:
        p=KPipeline(lang_code=lang); a=np.concatenate([r.audio.numpy() for r in p(t,voice='hm_'+n,speed=s)])
        sf.write(f'{name}0.wav',a,24000); deep(f'{name}0.wav',f'{name}.wav')
else:
    import torch,soundfile as sf
    torch.set_num_threads(4); torch.manual_seed(7); v=sf.read('verse.wav')[0]; t=time.time()
    parts=[(v,.9)]; S=[(x,.3) for x in sents(TRS)]; S[-1]=(S[-1][0],1.); S+=[(x,.35) for x in sents(PS)]
    if n.startswith('q'):
        from qwen_tts import Qwen3TTSModel
        m=Qwen3TTSModel.from_pretrained('Qwen/Qwen3-TTS-12Hz-1.7B-Base',device_map='cpu',dtype=torch.float32)
        pr=m.create_voice_clone_prompt(ref_audio='ref.wav',ref_text=TR)
        t=time.time()
        for x,g in S: w,sr=m.generate_voice_clone(text=x,language='English',voice_clone_prompt=pr,max_new_tokens=500); parts.append((w[0],g))
    else:
        from chatterbox.tts import ChatterboxTTS
        m=ChatterboxTTS.from_pretrained('cpu'); sr=m.sr; m.prepare_conditionals('ref.wav',exaggeration=.6); t=time.time()
        for x,g in S: parts.append((m.generate(x,exaggeration=.6,cfg_weight=.5).numpy(),g))
    assert sr==24000
    save(n,parts,sr,time.time()-t,{})
