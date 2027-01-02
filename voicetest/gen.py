from common import *
import sys
n=sys.argv[1]
TAIL=" Authoritative, dignified and calm, like the narrator of a great scripture. Slow and clear pace, with real feeling: grave when speaking of death, warm and compassionate when consoling."
D={'q1':("A mature Indian man with a very deep, resonant bass voice, speaking English with a clear, educated Indian accent."+TAIL,11),
   'q2':("A male Indian narrator of about forty-five from Delhi, with a very deep, heavy bass voice. He speaks English with a natural Hindi accent, rolled r and soft Indian t and d sounds."+TAIL,21),
   'q3':("An Indian man with a deep, powerful baritone voice, like the storyteller of an Indian epic on the radio. Indian English accent, refined and noble."+TAIL,31)}
if n in D:
    import torch
    from qwen_tts import Qwen3TTSModel
    torch.set_num_threads(4); torch.manual_seed(D[n][1])
    m=Qwen3TTSModel.from_pretrained('Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign',device_map='cpu',dtype=torch.float32)
    t=time.time(); w,sr=m.generate_voice_design(text=VS+"\n\n"+TRS+"\n\n"+PS,instruct=D[n][0],language='English',max_new_tokens=2000)
    save(n,[(w[0],.3)],sr,time.time()-t,{})
else:
    from kokoro import KPipeline
    H="देहिनोऽस्मिन्यथा देहे, कौमारं यौवनं जरा। तथा देहान्तरप्राप्तिर् धीरस्तत्र न मुह्यति॥"
    IPA={'Bhīṣma':'bˈiʃmə','Droṇa':'dɹˈOnə','Arjuna':'ˈɑɹʤunə'}
    def k(t):
        for a,b in IPA.items(): t=t.replace(a,f'[{a}](/{b}/)')
        return t
    h=KPipeline(lang_code='h'); e=KPipeline(lang_code='b')
    for v in ['hm_omega','hm_psi']:
        t=time.time(); parts=[]
        for p,x,sd,g in [(h,H,.8,.9),(e,k(TR),.84,1.),(e,k(P),.88,.5)]:
            for r in p(x,voice=v,speed=sd): parts.append((r.audio.numpy(),.25))
            parts.append(([0.],g))
        save(v,parts,24000,time.time()-t,{})
