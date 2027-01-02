from common import *
import torch
from qwen_tts import Qwen3TTSModel
torch.set_num_threads(4); torch.manual_seed(11)
m=Qwen3TTSModel.from_pretrained('Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign',device_map='cpu',dtype=torch.float32)
A="A mature man with a very deep, resonant bass voice. Authoritative, dignified and calm, like the narrator of a great scripture. Slow and clear pace, with real feeling: grave when speaking of death, warm and compassionate when consoling."
B="A man of about fifty with a deep, rich baritone voice and a neutral British accent. A masterful audiobook storyteller: warm, grave, expressive, unhurried, with natural pauses and heartfelt emphasis."
t=time.time()
w,sr=m.generate_voice_design(text=B and "Listen carefully, for this is a matter of life and death. The wise man is not disturbed by the changes of this world. He remains steady, he remains kind, and he remembers the eternal soul.",instruct=B,language='English',max_new_tokens=400)
save('ref',[(w[0],.1)],sr,time.time()-t,{})
t=time.time()
w,sr=m.generate_voice_design(text=VS+"\n\n"+TRS+"\n\n"+PS,instruct=A,language='English',max_new_tokens=2000)
save('qwen-design',[(w[0],.3)],sr,time.time()-t,{})
