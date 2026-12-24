import json,numpy as np
from sentence_transformers import SentenceTransformer
from judge import pieces
P=[(i,x) for i,t,x in pieces()]+[(a,b) for a,b in json.load(open('handall.json'))]
m=SentenceTransformer('BAAI/bge-base-en-v1.5');E=m.encode([' '.join(x.split()[:330]) for _,x in P],batch_size=32,normalize_embeddings=True);o=open('out-near.txt','w');print(E.shape,flush=True)
for a in range(0,len(P),512):
    S=E[a:a+512]@E.T
    for k in range(S.shape[0]):
        S[k,a+k]=0
        for j in np.argsort(-S[k])[:6]:
            if S[k,j]>=.8 : o.write(f'{P[a+k][0]}\t{P[j][0]}\t{S[k,j]:.3f}\n')
