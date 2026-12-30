"""Align every light photo to one reference view. Usage: align.py OUTDIR"""
import cv2, numpy as np, glob, os, sys, json, itertools
from concurrent.futures import ThreadPoolExecutor
cv2.setNumThreads(1)
out=sys.argv[1]; os.makedirs(out,exist_ok=True)
W,H=1600,1200
def load(f):
    im=cv2.imread(f,cv2.IMREAD_REDUCED_COLOR_2)
    return None if im is None else cv2.resize(im,(W,H),interpolation=cv2.INTER_AREA)
def feats(im):
    g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY).astype(np.float32)/255
    g=np.log1p(g*60)/np.log(61)                       # lift shadows
    g=cv2.createCLAHE(3,(12,9)).apply((g*255).astype(np.uint8))
    k,d=cv2.SIFT_create(5000,contrastThreshold=.02).detectAndCompute(g,None)
    d=np.sqrt(d/(d.sum(1,keepdims=True)+1e-7))
    return np.float32([p.pt for p in k]),d
files=sorted(f for f in glob.glob('photos/raw/*.jpg'))
with ThreadPoolExecutor(6) as ex:
    ims=dict(zip([os.path.basename(f)[:2] for f in files],ex.map(load,files)))
    ims={k:v for k,v in ims.items() if v is not None}
    F=dict(zip(ims,ex.map(feats,ims.values())))
    def pair(ab):
        a,b=ab; (pa,da),(pb,db)=F[a],F[b]
        m=cv2.BFMatcher().knnMatch(da,db,k=2)
        g=[x for x,y in m if x.distance<.8*y.distance]
        # handheld from one spot: true matches move only a little
        g=[x for x in g if np.hypot(*(pa[x.queryIdx]-pb[x.trainIdx]))<220]
        if len(g)<12: return a,b,None,0
        M,i=cv2.findHomography(pa[[x.queryIdx for x in g]],pb[[x.trainIdx for x in g]],cv2.USAC_MAGSAC,3.5,maxIters=5000)
        return a,b,M,0 if M is None else int(i.sum())
    P=list(ex.map(pair,itertools.combinations(ims,2)))
G={}
for a,b,M,n in P:
    if n>=15: G.setdefault(a,{})[b]=(n,M); G.setdefault(b,{})[a]=(n,np.linalg.inv(M))
ref=max(G,key=lambda a:sum(min(n,150) for n,_ in G[a].values()))
# strongest-link tree out from the reference
T={ref:np.eye(3)}; via={ref:('-',0)}
while True:
    c=[(n,a,b,M) for a in G if a not in T for b,(n,M) in G[a].items() if b in T]
    if not c: break
    n,a,b,M=max(c,key=lambda t:t[0]); T[a]=T[b]@M; via[a]=(b,n)
print('ref',ref,'unplaced',sorted(set(ims)-set(T)))
for a in sorted(T):
    M=T[a]/T[a][2,2]; c=cv2.perspectiveTransform(np.float32([[[800,600]]]),M)[0,0]-[800,600]
    print(a,'via',*via[a],'shift',c.round(),'scale %.3f'%np.sqrt(abs(np.linalg.det(M[:2,:2]))))
    cv2.imwrite(f'{out}/{a}.png',cv2.warpPerspective(ims[a],M,(W,H)),[cv2.IMWRITE_PNG_COMPRESSION,1])
json.dump({a:M.tolist() for a,M in T.items()},open(f'{out}/H.json','w'))
