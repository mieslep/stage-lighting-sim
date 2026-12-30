"""Aligned photos -> one greyscale 'how much light lands here' map per light, plus a surface tint map."""
import cv2, numpy as np, json, os
from PIL import Image
from concurrent.futures import ThreadPoolExecutor
cv2.setNumThreads(1)
X0,X1,Y0,Y1=20,1480,110,860
OW,OH=1168,600
LEKO=[1,2,3,4,5,6,7,8,29,30,31,32]
os.makedirs('photos/maps',exist_ok=True)
lin=lambda a:np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4)
def one(n):
    im=cv2.imread(f'photos/aligned/{n:02d}.png')[Y0:Y1,X0:X1]
    valid=cv2.erode((im.max(2)>0).astype(np.uint8),np.ones((3,3)))
    im=cv2.resize(im,(OW,OH),interpolation=cv2.INTER_AREA).astype(np.float32)/255
    e=Image.open(f'photos/raw/{n:02d}.jpg')._getexif()
    return n,lin(im).astype(np.float32),float(e[33434])*float(e[34855])
with ThreadPoolExecutor(6) as ex: R={n:(a,k) for n,a,k in ex.map(one,range(1,33))}
blur=lambda a,s:cv2.GaussianBlur(a,(0,0),s)
lum={n:(a.mean(2) if n not in LEKO else a@np.float32([.1,.6,.3])) for n,(a,k) in R.items()}
def box(x0,y0,x1,y1):              # in 1600x1200 aligned pixels
    m=np.zeros((OH,OW),np.float32); s=OW/(X1-X0)
    m[max(0,int((y0-Y0)*s)):int((y1-Y0)*s),max(0,int((x0-X0)*s)):int((x1-X0)*s)]=1; return m
# people / a fingertip: rebuild the patch from smooth surrounding light x real surface texture
tex=lum[12]/(blur(lum[12],14)+1e-4)
fix={1:[(1240,520,1600,860)],2:[(1210,690,1330,860)],3:[(1210,690,1340,860)],4:[(1210,690,1340,860)],5:[(1210,690,1340,860)],8:[(0,0,120,230)]}
for n,bs in fix.items():
    for b in bs:
        m=box(*b); L=lum[n]; lo=L.copy()
        small=cv2.resize(np.clip(np.sqrt(L),0,1),(OW//4,OH//4),interpolation=cv2.INTER_AREA)
        ms=(cv2.resize(m,(OW//4,OH//4))>0).astype(np.uint8)
        fill=cv2.inpaint((small*255).astype(np.uint8),ms,9,cv2.INPAINT_TELEA).astype(np.float32)/255
        fill=blur(cv2.resize(fill,(OW,OH)),8)**2*np.clip(tex,.75,1.3)
        s=blur(m,6); lum[n]=L*(1-s)+fill*s
stats={}
yy=np.arange(OH)[:,None]*(X1-X0)/OW+Y0
air=np.clip((640-yy)/40,0,1).astype(np.float32)   # above the stage floor
for n in range(1,33):
    L=np.maximum(lum[n]-np.percentile(lum[n],2),0)
    if 13<=n<=22:                                  # lens haze from lamps facing the camera
        hz=blur(cv2.erode(L,np.ones((25,25))),18); L=np.maximum(L-.75*hz*air,0)
    p=np.percentile(L,99.3); true=p/R[n][1]
    lum[n]=np.clip(L/p,0,1.6)/1.6; stats[n]=true
g=np.exp(np.mean(np.log(list(stats.values()))))
gain={n:round(float((v/g)**.45),3) for n,v in stats.items()}  # soften: phone night mode already evens brightness
print(gain)
for n in range(1,33):
    Image.fromarray((np.sqrt(lum[n])*255+.5).astype(np.uint8)).save(f'photos/maps/{n:02d}.webp',quality=72,method=4)
# surface tint from the white lights only
S=sum(R[n][0]/R[n][1]*300 for n in LEKO if n!=1)+R[12][0]*0
S=np.stack([blur(S[...,c],2) for c in range(3)],2); t=S/(S.mean(2,keepdims=True)+1e-4)
med=np.median(t[int(OH*.62):int(OH*.8),300:800].reshape(-1,3),0); t=t/med
w=np.clip(S.mean(2,keepdims=True)/.02,0,1); t=1+(t-1)*w; t=np.clip(t,.35,1.9)
cv2.imwrite('photos/maps/tint.webp',(t/2*255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,75])
np.save('photos/maps/tint.npy',t); json.dump(gain,open('photos/maps/gain.json','w'))
tot=sum(lum[n]*1.6*gain[n] for n in range(1,33))
def show(ch):                       # ch: {light:(level,(r,g,b))}
    o=np.zeros((OH,OW,3),np.float32)
    for n,(a,c) in ch.items(): o+=(lum[n]*1.6*gain[n]*a**2)[...,None]*np.float32(c[::-1])
    o=1-np.exp(-1.25*o*t); return (np.where(o<=.0031308,o*12.92,1.055*o**(1/2.4)-.055)*255).astype(np.uint8)
W=(1,1,1);WW=(1,.9,.72)
c=lambda n:WW if n in LEKO else W
A=show({n:(.6,c(n)) for n in range(1,33)})
B=show({**{n:(.8,(.05,.12,1)) for n in range(14,23)},**{n:(1,(.25,.05,.9)) for n in range(23,29)},29:(.5,WW)})
C=show({**{n:(.8,(1,.35,.08)) for n in range(23,29)},**{n:(.6,(1,.55,.2)) for n in (9,10,11)},3:(.6,WW),4:(.6,WW)})
D=show({1:(1,WW),3:(1,WW)})
cv2.imwrite('photos/test.jpg',np.vstack([np.hstack([A,B]),np.hstack([C,D])]))
print(sum(os.path.getsize(f'photos/maps/{n:02d}.webp') for n in range(1,33))//1024,'KB')
# fine surface texture (floor seams, curtain folds) for lights that have no photo
d=np.clip(tot/(blur(tot,12)+1e-3),0,2)/2
Image.fromarray((d*255).astype(np.uint8)).save('photos/maps/detail.webp',quality=70)
import base64
u=lambda f:'data:image/webp;base64,'+base64.b64encode(open(f'photos/maps/{f}.webp','rb').read()).decode()
with open('docs/maps.js','w') as f:
    f.write('// Built from the light photos by tools/maps.py. One greyscale map per light, 1168x600.\nwindow.MAPS={\n')
    f.write('gain:'+json.dumps(gain)+',\n')
    for k in ('tint','detail'): f.write(f'{k}:"{u(k)}",\n')
    f.write('lights:{\n'+',\n'.join(f'{n}:"{u(f"{n:02d}")}"' for n in range(1,33))+'\n}};\n')
