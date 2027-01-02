from common import *
import sys,os,numpy as np,soundfile as sf
os.makedirs('out',exist_ok=True); n=sys.argv[1]
v1=sf.read('v1.wav')[0]; v2=sf.read('v2.wav')[0]; R=24000
def std(t): return t.replace('Bhīṣma','Bhishma').replace('Droṇa','Drona').replace('—',', ')
if n=='verse':
    from kokoro import KPipeline
    p=KPipeline(lang_code='h')
    print('espeak:',[ (g,ps) for g,ps,_ in p("देहिनोऽस्मिन् यथा देहे कौमारं यौवनं जरा। तथा देहान्तरप्राप्तिर्धीरस्तत्र न मुह्यति॥",voice='hm_omega')])
    Q=["dˌehɪnˈo smɪn jˌətʰɑː dˈeheː,","kˌɔːmˈɑːɾəm jˈɔːʋənəm ʤəɾˈɑː.","tˌətʰɑː dˌehˈɑːntəɾə pɾˈɑːptɪɾ,","dʰˈiːɾəs tˈətɾə nə mˈʊhjətɪ."]
    out=[]
    for q,g in zip(Q,(.45,.8,.45,.2)):
        bad=[c for c in q if c not in p.model.vocab]; print(q,'not known:',bad)
        out+= [r.audio.numpy() for r in p.generate_from_tokens(tokens=q,voice='hm_omega',speed=.72)]+[np.zeros(int(R*g),'float32')]
    sf.write('verse.wav',np.concatenate(out),R)
elif n=='vc':
    import torch; torch.set_num_threads(4); torch.manual_seed(3)
    from chatterbox.vc import ChatterboxVC
    m=ChatterboxVC.from_pretrained('cpu')
    for k,a,b,e in [('v1',v1,12.9,24.7),('v2',v2,14.1,23.9)]:
        sf.write(f'{k}ref.wav',a[int(b*R):int(e*R)],R)
        w=m.generate('verse.wav',target_voice_path=f'{k}ref.wav').numpy().reshape(-1); sf.write(f'{k}verse.wav',w,m.sr)
    z=np.zeros(int(R*.9)); rms=lambda x:np.sqrt((x**2).mean())
    w=sf.read('v1verse.wav')[0]; e=v1[int(12.9*R):]; save('voice1-a',[(w*rms(e)/rms(w),.9),(e,.1)],R,1,{})
    from chatterbox.tts import ChatterboxTTS
    c=ChatterboxTTS.from_pretrained('cpu'); c.prepare_conditionals('v2ref.wav',exaggeration=.6); t=time.time()
    S=[(x,.3) for x in sents(std(TR))]; S[-1]=(S[-1][0],1.); S+=[(x,.35) for x in sents(std(P))]
    E=[(c.generate(x,exaggeration=.6,cfg_weight=.35).numpy().reshape(-1),g) for x,g in S]
    w=sf.read('v2verse.wav')[0]; w=w*rms(np.concatenate([x for x,_ in E]))/rms(w)
    save('voice2',[(w,.9)]+E,R,time.time()-t,{})
else:
    import torch; torch.set_num_threads(4); torch.manual_seed(9)
    from qwen_tts import Qwen3TTSModel
    sf.write('v1ref.wav',v1[int(12.9*R):int(24.7*R)],R)
    m=Qwen3TTSModel.from_pretrained('Qwen/Qwen3-TTS-12Hz-1.7B-Base',device_map='cpu',dtype=torch.float32)
    pr=m.create_voice_clone_prompt(ref_audio='v1ref.wav',ref_text=TR); t=time.time(); E=[(v1[int(12.9*R):int(24.7*R)],1.)]
    ps=sents(std(P)); ps=[' '.join(ps[i:i+2]) for i in range(0,len(ps),2)]
    for x in ps: w,sr=m.generate_voice_clone(text=x,language='English',voice_clone_prompt=pr,max_new_tokens=700); E.append((w[0],.45))
    w=sf.read('v1verse.wav')[0]; rms=lambda x:np.sqrt((x**2).mean()); w=w*rms(E[0][0])/rms(w)
    save('voice1-b',[(w,.9)]+E,R,time.time()-t,{})
