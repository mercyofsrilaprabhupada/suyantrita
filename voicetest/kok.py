from common import *
from kokoro import KPipeline
IPA={'Bhīṣma':'bˈiʃmə','Droṇa':'dɹˈOnə','Arjuna':'ˈɑɹʤunə'}
V="[dehino](/dehˈino/) [smin](/smɪn/) [yatha](/jəθˈɑ/) [dehe](/dˈehe/), [kaumaram](/kWmˈɑɹəm/) [yauvanam](/jˈWvənəm/) [jara](/ʤəɹˈɑ/). [tatha](/tətˈɑ/) [dehantara](/dehˈɑntəɹə/) [praptir](/pɹˈɑptɪɹ/), [dhiras](/dˈiɹəs/) [tatra](/tˈʌtɹə/) [na](/nə/) [muhyati](/mˈuhjəti/)."
V=V.replace('jəθ','jət')
def k(t):
    for a,b in IPA.items(): t=t.replace(a,f'[{a}](/{b}/)')
    return t
for v in ['bm_george','am_onyx','am_fenrir','bm_lewis']:
    p=KPipeline(lang_code=v[0]); t=time.time(); parts=[]
    for x,sd,g in [(V,.8,.9),(k(TR),.86,1.0),(k(P),.9,.5)]:
        for r in p(x,voice=v,speed=sd): parts.append((r.audio.numpy(),.25))
        parts.append(([0.],g))
    save('kokoro-'+v,parts,24000,time.time()-t,{})
