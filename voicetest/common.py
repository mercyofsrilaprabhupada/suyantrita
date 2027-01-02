# Text of the app's Gita 2.13, word for word. SPOKEN is only a pronunciation help for the voice.
import re,time,json,sys
VERSE="dehino 'smin yathā dehe kaumāraṁ yauvanaṁ jarā tathā dehāntara-prāptir dhīras tatra na muhyati"
TR="As the embodied soul continually passes, in this body, from boyhood to youth to old age, the soul similarly passes into another body at death. The self-realized soul is not bewildered by such a change."
P="Since every living entity is an individual soul, each is changing his body every moment, manifesting sometimes as a child, sometimes as a youth, and sometimes as an old man. Yet the same spirit soul is there and does not undergo any change. This individual soul finally changes the body at death and transmigrates to another body; and since it is sure to have another body in the next birth—either material or spiritual—there was no cause for lamentation by Arjuna on account of death, neither for Bhīṣma nor for Droṇa, for whom he was so much concerned. Rather, he should rejoice for their changing bodies from old to new ones, thereby rejuvenating their energy. Such changes of body account for varieties of enjoyment or suffering, according to one's work in life. So Bhīṣma and Droṇa, being noble souls, were surely going to have either spiritual bodies in the next life, or at least life in heavenly bodies for superior enjoyment of material existence. So, in either case, there was no cause of lamentation."
VS="Day-hee-no smin, yuh-thaa day-hay. Kow-maa-rum, yow-vuh-num, juh-raa. Tuh-thaa day-haan-tuh-ruh praap-tir. Dhee-russ tuh-truh, nuh moo-hyuh-tee."
def sp(t): return t.replace('Bhīṣma','Bheeshma').replace('Droṇa','Drohna').replace('Arjuna','Arjoona').replace('—',', ')
TRS,PS=sp(TR),sp(P)
def sents(t): return [s for s in re.split(r'(?<=[.;]) +',t) if s]
def save(name,parts,sr,t,extra):
    import numpy as np,soundfile as sf,os
    os.makedirs('out',exist_ok=True)
    a=np.concatenate([np.concatenate([np.asarray(x,dtype='float32').reshape(-1),np.zeros(int(sr*g),'float32')]) for x,g in parts])
    sf.write(f'out/{name}.wav',a,sr)
    d=dict(name=name,audio_s=len(a)/sr,make_s=t,min_per_min=t/(len(a)/sr),**extra); print(d); json.dump(d,open(f'out/{name}.json','w'))
