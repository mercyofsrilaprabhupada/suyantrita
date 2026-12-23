"""From the exact place of every word to the few points that the app needs. The page draws straight lines between them."""
import re,bisect
def chain(F):
    """the words whose place is sure, in rising order"""
    k=sorted(F);n=len(k);sm=[0.0]
    for i in k: sm.append(sm[-1]+F[i][1])
    ok=[]
    for j,i in enumerate(k):
        a=max(0,j-5);b=min(n,j+6)
        if (sm[b]-sm[a])/(b-a)>=.1: ok.append((F[i][0],i))
    # the longest rising chain, so that one wrong word cannot throw the others out
    tail=[];ix=[];pr=[-1]*len(ok)
    for j,(t,i) in enumerate(ok):
        p=bisect.bisect_left(tail,t+1e-4)
        if p==len(tail): tail.append(t);ix.append(j)
        else: tail[p]=t;ix[p]=j
        pr[j]=ix[p-1] if p else -1
    c=[];j=ix[-1] if ix else -1
    while j>=0: c.append(ok[j]);j=pr[j]
    c=c[::-1]
    return c
def points(F,W,rough=(),tol=.3,c=None):
    """F {word:(second,chance)}, W the words. -> [(second,word)]; sentence starts stay exact, a pause belongs to the sentence before it"""
    c=list(c if c is not None else chain(F))
    # where nothing sure was found, the rough places that were known before fill the hole
    if len(c)>1:
        h=[]
        for (t0,i0),(t1,i1) in zip([(0,-1)]+c,c+[(1e9,10**9)]):
            if i1-i0>25: h+=[(t,i) for t,i in rough if i0+4<i<i1-4 and t0+1<t<t1-1]
        c=sorted(c+h);d=[c[0]]
        for p in c[1:]:
            if p[0]>d[-1][0] and p[1]>d[-1][1]: d.append(p)
        c=d
    if len(c)<2: return []
    start=lambda i:i>0 and re.search(r'[.?!]["”’)\]]*$',W[i-1]) is not None
    must={0,len(c)-1}
    for j,(t,i) in enumerate(c):
        if start(i): must.add(j);must.add(max(0,j-1))
        elif j and t-c[j-1][0]>1.2 and i-c[j-1][1]<=2: must.add(j);must.add(j-1)
    m=sorted(must);out=[]
    def cut(a,b):
        if b-a<2: return
        (t0,i0),(t1,i1)=c[a],c[b];w=max(range(a+1,b),key=lambda j:abs(c[j][0]-t0-(t1-t0)*(c[j][1]-i0)/(i1-i0)))
        if abs(c[w][0]-t0-(t1-t0)*(c[w][1]-i0)/(i1-i0))>tol: cut(a,w);out.append(w);cut(w,b)
    for a,b in zip(m,m[1:]): out.append(a);cut(a,b)
    out.append(m[-1]);return [(round(c[j][0]-.05,1),c[j][1]) for j in sorted(set(out))]
