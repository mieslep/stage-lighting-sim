"""Project each light map onto the stage plan (feet) and outline the lit floor."""
import numpy as np,cv2,json
from PIL import Image
F,CX,CY=470.,624,392;C=np.array([-.095,-13.18,3.13])
RT=np.array([[.99989,.01364,-.00508],[-.0135,.99951,.02809],[.00546,-.02802,.99959]]) # cam->world(cv)
S=.25;xs=np.arange(-22,22+S,S);ys=np.arange(-5.5,14+S,S);X,Y=np.meshgrid(xs,ys)
plat=(Y>=8)&(abs(X)<=12);main=(Y<8)&(X>-24)&(X<20)&((Y>=0)|(X**2+(Y-10.34)**2<=15.84**2))
Z=np.where(plat,.67,0.);w=np.stack([X-C[0],-(Z-C[2]),Y-C[1]],-1)@RT   # world->cam
u=(w[...,0]/w[...,2]*F+CX);v=(w[...,1]/w[...,2]*F+CY)
table=(u>222)&(u<390)&(v>518)
ok=(plat|main)&(u>=1)&(u<1166)&(v>=0)&(v<598)&~table
row=lambda a,b:(Y>=a)&(Y<b);col=lambda a,b:(X>=a)&(X<b)
A={};
for r,(a,b,m) in {'U':(8,14.1,plat),'M':(3,8,main),'D':(-6,3,main)}.items():
    for c,(l,h) in {'R':(-12.1,-4),'C':(-4,4),'L':(4,12.1)}.items(): A[r+c]=m&row(a,b)&col(l,h)
A['WR']=main&col(-22,-12.1);A['WL']=main&col(12.1,22.1)
G=lambda a:cv2.GaussianBlur(a.astype(np.float32),(0,0),2.6)
BAND={29:([(.8,8),(1.6,6.8),(4,6),(9,5.3),(14,4.9),(20,4.5),(20,7.4),(15,7.7),(12,8)],
          [(0,7.5),(0,-2.6),(.8,-3.9),(2,-4.2),(3.6,-3),(5.6,-.6),(7.6,2.2),(9.5,5.4),(4,7)]),
      30:([(1,8),(-.6,6.9),(-3,5.9),(-6,5.1),(-10,4.7),(-15,4.4),(-20,4),(-20,7.4),(-15,7.7),(-12,8)],
          [(0,7.4),(-.3,1),(-1,-1.6),(-2.4,-2.6),(-4.6,-2),(-8,0),(-12,1.2),(-16,1.9),(-20,3.2),(-20,5),(-4,7)])}
# backlights: (y, left x, right x) where the floor in photos 20-22 falls to about a fifth of full brightness
BACK={20:[(14,-12.1,3.4),(11,-12.1,4.3),(9,-12.1,4.8),(6,-12,5),(3,-11,4.2),(0,-9.2,2.7),(-2,-8,1.6),(-4,-6.3,.8),(-5.5,-5,.2)],
      21:[(14,-9,9),(11,-9,9),(9,-8.8,8.8),(6,-8.2,8.3),(3,-6.7,6.7),(0,-4.9,5.1),(-2,-4.2,4.4),(-4,-3.1,3.3),(-5.6,-2.4,2.5)],
      22:[(14,2.4,10.2),(11,.2,11.2),(9,-.9,11.7),(6,-1.6,11.5),(3,-1.9,11),(0,-1.4,9.4),(-2,-1,8),(-4,-.4,6),(-5.6,0,4)]}
OV={13:(-6.35,6.35,-4.7,8)};TH={}  # ovals from light plot 3 of 3
out={};ov=[]
for n in range(1,33):
    m=(np.asarray(Image.open(f'photos/maps/{n:02d}.webp').convert('L'))/255.)**2
    s=cv2.remap(m.astype(np.float32),u.astype(np.float32),v.astype(np.float32),cv2.INTER_LINEAR)
    # page 3 skips the platform's vertical front face, which catches light but is not floor
    ok2=ok&~((Y>5)&(Y<8.9)) if n not in (29,30) else ok;raw=np.where(plat|main,G(s*ok2)/np.maximum(G(ok2),.02),0)
    whole=np.where(plat|main,G(s*ok)/np.maximum(G(ok),.03),0);side=np.clip((abs(xs)-10)/4,0,1)   # wings have no platform face
    if n not in (29,30):      # blend straight across that strip (a foot is only a few pixels tall there)
        a0,a1=np.searchsorted(ys,4.6),np.searchsorted(ys,9.3)
        for r_ in range(a0+1,a1):
            w_=(r_-a0)/(a1-a0);edge=np.where(abs(xs)<=12,raw[a1],raw[a0]);raw[r_]=(raw[a0]*(1-w_)+edge*w_)*(1-side)+whole[r_]*side
    s=np.where(plat|main,G(s*ok)/np.maximum(G(ok),.03),0)
    pk=np.percentile(s[plat|main],98.5);s=np.minimum(s/pk,1)
    keep=plat|main
    if n in OV: x0,x1,y0,y1=OV[n];s=np.where(((X-(x0+x1)/2)/((x1-x0)/2))**2+((Y-(y0+y1)/2)/((y1-y0)/2))**2<1,1.,0)
    elif n==32: s=s31[:,::-1]      # refocused since the photos: now matches 31, from the other side
    elif n in BACK:
        yy,l,h=np.array(sorted(BACK[n])).T;s=np.where((X>=np.interp(Y,yy,l))&(X<=np.interp(Y,yy,h)),1.,0)
    elif n>=23 and n<=30: keep=plat        # tails downstage are glare off the floor
    if n==31: s31=s.copy()
    k=cv2.resize(((s>TH.get(n,.36))&keep).astype(np.float32),None,fx=4,fy=4,interpolation=cv2.INTER_LINEAR);k=(cv2.GaussianBlur(k,(0,0),3)>.5).astype(np.uint8)
    cs=[c for c in cv2.findContours(k,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)[0] if cv2.contourArea(c)>16*16*12]
    poly=[[[round(float(p[0][0]+.5)/16-22-.125,2),round(float(p[0][1]+.5)/16-5.5-.125,2)] for p in cv2.approxPolyDP(c,1.2,True)] for c in cs]
    lit=((s>TH.get(n,.36))&keep);am={a:round(float(lit[q].mean()),2) for a,q in A.items()}
    soft=[]
    if n in BAND:          # main-stage floor, smoothed from brightness measured in photos 29 and 30
        ins=lambda q:np.array([[cv2.pointPolygonTest(np.array(q,np.float32),(float(a),float(b)),False)>=0 for a,b in zip(*z)] for z in zip(X,Y)])
        full=lit|(ins(BAND[n][0])&main);am={a:round(float(full[z].mean()),2) for a,z in A.items()};print(n,'with spill',am)
        poly.append(BAND[n][0])   # BAND[n][1] is only floor reflection: not drawn
    # brightness inside the outline, on a grid in feet, for page 3
    if n==31: raw31=raw.copy()
    if n==32: raw=raw31[:,::-1]
    if n==13:                 # photo shows a smaller pool: keep its falloff, stretched to the drawn circle
        iy,ix=np.unravel_index(np.argmax(np.where(main,cv2.GaussianBlur(raw,(0,0),3),0)),raw.shape)
        d=np.hypot(X-X[iy,ix],Y-Y[iy,ix]);rr=np.arange(0,9,.5);pf=np.array([np.median(raw[(d>=a)&(d<a+.5)&main]) for a in rr]);pf=np.minimum.accumulate(pf/pf[0])
        R=np.interp(-.15,-pf,rr);print('13 pool in photo: center',X[iy,ix],Y[iy,ix],'radius',round(float(R),1))
        raw=np.interp(np.hypot(X/6.35,(Y-1.65)/6.35)*R,rr,pf).astype(np.float32)
    if n in (2,5,7,8,20,21,22):            # hot spot seen on stage: middle of the lit area, about at the platform edge
        near=lit&(Y>5)&(Y<11);hx=float(X[near].mean());hy=7.7
        if n>=20: prof=np.where(near,whole,0).sum(0);top_=prof>.8*prof.max();hx=float((xs*prof)[top_].sum()/prof[top_].sum())   # backlights: brightest stretch of the edge in the photo
        dx=X-hx;dy=np.where(Y>8,(Y-8)*8/6,Y-8)+8-hy;d_=np.hypot(dx,dy);an=((np.arctan2(dy,dx)/(2*np.pi))%1)*72
        far=np.array([d_[lit&(np.abs((an-q+36)%72-36)<1.5)].max() for q in range(73)])   # hot spot to outline, by direction
        far=np.convolve(np.r_[far[-4:-1],far,far[1:4]],np.ones(7)/7,'valid')
        t_=d_/np.interp(an,range(73),far)                                               # 0 at hot spot, 1 at outline
        ph=np.minimum(whole/np.percentile(whole[lit],97),1)
        mix=.35 if n in (7,8) else .05      # backlight photos carry more floor shine; 2 and 5 were re-aimed after the photos
        fall=np.exp(-(t_/.8)**2.2) if n in (2,5) else np.exp(-(t_/(.58 if n<20 else .66))**2)   # 2 and 5: darker further out, like 1 and 4
        if n in (2,5): mix=.2
        raw=((1-mix)*(.36+.64*fall)+mix*ph).astype(np.float32);raw=cv2.GaussianBlur(raw,(0,0),1.5)
        print(n,'hot spot x',round(hx,1),'brightest at',[round(float(q[np.unravel_index(np.argmax(np.where(lit,raw,0)),raw.shape)]),1) for q in (X,Y)])
    ins2=np.zeros(raw.shape,bool)|lit
    if n in BAND: ins2|=ins(BAND[n][0])&main
    lv=raw/np.percentile(raw[ins2],97);np.save(f"photos/int{n:02d}.npy",np.clip(lv,0,1).astype(np.float32))
    print(n,'bright p10/p50/p90: '+' '.join(f'{x:.2f}' for x in np.percentile(np.clip(lv,0,1)[ins2],[10,50,90])))
    out[n]={'poly':poly,'areas':am,'soft':soft}
    top=max(am.values());print(n,' '.join(f'{a}:{x:.2f}' for a,x in am.items() if x>=.5*top))
    g=cv2.cvtColor((np.sqrt(s[::-1])*255).astype(np.uint8),cv2.COLOR_GRAY2BGR);g=cv2.resize(g,None,fx=2,fy=2)
    for p in poly: cv2.polylines(g,[np.array([[int((a+22)/S*2),int((14-b)/S*2)] for a,b in p])],True,(0,220,255),1)
    cv2.putText(g,str(n),(4,18),0,.6,(0,255,0),2);ov.append(np.pad(g,((2,2),(2,2),(0,0)),constant_values=90))
json.dump(out,open('photos/foot.json','w'))
while len(ov)%4: ov.append(ov[0]*0)
cv2.imwrite('photos/foot.png',np.vstack([np.hstack(ov[i:i+4]) for i in range(0,len(ov),4)]))
