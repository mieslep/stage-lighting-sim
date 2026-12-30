"""Simulator data: relight the floor for lights whose photo no longer matches the stage (2, 5, 13, 20-22, 32) -> docs/maps.js,
and write the printout's outlines, shading and area lists -> docs/plan.js."""
import json,re,base64,io,runpy,os,numpy as np,cv2
from PIL import Image
F,CX,CY=470.,624,392;C=np.array([-.095,-13.18,3.13]);W,H=1168,600
RT=np.array([[.99989,.01364,-.00508],[-.0135,.99951,.02809],[.00546,-.02802,.99959]])
i,j=np.meshgrid(np.arange(W)+.5,np.arange(H)+.5)
d=np.stack([(i-CX)/F,(j-CY)/F,np.ones((H,W))],-1)@RT.T;dx,dy,dz=d[...,0],d[...,2],-d[...,1]
dn=np.where(dz<-1e-4,dz,-1e-4)
def hit(z): t=(z-C[2])/dn;return C[0]+dx*t,C[1]+dy*t
x0,y0=hit(0);x1,y1=hit(.67)
main=(dz<0)&(y0<7.95)&(x0>-24)&(x0<20)&((y0>=0)|(x0**2+(y0-10.34)**2<=15.84**2))
plat=(dz<0)&~main&(y1>=8)&(y1<14)&(abs(x1)<12)
table=(i>242)&(i<384)&(j>524)
main&=(y0>=.1)|(y0>-5.5*(1-(x0/12.2)**2)+.45)      # stay just inside the real front edge
floor=(main|plat)&~table;X=np.where(plat,x1,x0);Y=np.where(plat,y1,y0)
B=lambda a,s:cv2.GaussianBlur(np.float32(a),(0,0),s)
nb=lambda a,m,s:B(a*m,s)/np.maximum(B(m,s),1e-3)          # blur using only pixels inside m
load=lambda n:(np.asarray(Image.open(f'photos/maps/{n:02d}.webp').convert('L'))/255.)**2
foot=json.load(open('photos/foot.json'))
os.environ['OUT']=os.devnull;q=runpy.run_path('tools/sheet_html.py');D=q['D'];foot['13']=D[13]   # same shapes as the printout
gx,gy=np.meshgrid(np.arange(-22,22.25,.25),np.arange(-5.5,14.25,.25))
samp=lambda g:cv2.remap(np.float32(g),np.float32((X+22)*4),np.float32((Y+5.5)*4),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
def inside(n):
    m=np.zeros((gx.shape[0]*4,gx.shape[1]*4),np.uint8)
    for p in foot[str(n)]['poly']: cv2.fillPoly(m,[np.int32([[(a+22)*16,(b+5.5)*16] for a,b in p])],1)
    return samp(B(cv2.resize(np.float32(m),gx.shape[::-1],interpolation=cv2.INTER_AREA),2))
new={}
def relight(n,target,w):
    m=load(n);low=np.maximum(nb(m,floor,7),.004);tex=np.clip(m/low,.7,1.35)
    a=B(floor,.8)*floor*w;out=m*(1-a)+target*tex*a
    ratio=np.clip(target/low,.05,1.5)*w+(1-w);near_=B(floor,4)       # rim and stage face change like the floor beside them
    ext=np.where(near_>.05,nb(ratio,floor,4),nb(ratio,floor,25));rim=(dz<0)&~floor&(y0<.1)&~((i>242)&(i<384)&(j>524))&(j>440)
    out=np.where(rim,m*np.minimum(ext,1.2),out);
    if n==13:                # wider pool: brighten the table patch along with the floor around it
        g=np.clip(target/low,.05,6)*w+(1-w);near=(y0>-5.5*(1-(x0/12.2)**2)+.45);patch=table&near;g=nb(g,floor,9)
        k=B(patch,1.2)*(dz<0);out=np.where(floor,out,m*(1-k)+np.minimum(m*g,np.percentile(target[floor],90))*k)
        seam=near&(((abs(j-524)<3.6)&(i>238)&(i<388))|((abs(i-384)<3.6)&(j>520)&(j<540)))   # join the patch to the floor
        out=np.where(seam,(cv2.inpaint(np.uint8(np.sqrt(np.clip(out,0,1))*255),np.uint8(seam),4,cv2.INPAINT_TELEA)/255.)**2,out)
    new[n]=np.clip(out,0,1)
for n in (2,5,13,20,21,22):
    m=load(n);pk=np.percentile(m[floor],98);relight(n,samp(q['grid'](n))*pk,inside(n))
# 32 was refocused to match 31: mirror 31's floor light left to right (same camera, reflected rays)
K=np.array([[F,0,CX],[0,F,CY],[0,0,1]]);h=K@RT.T@np.diag([-1.,1,1])@RT@np.linalg.inv(K)
f=np.float32(floor);wp=lambda a:cv2.warpPerspective(np.float32(a),h,(W,H),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP)
m31=load(31)
big=(i>222)&(i<392)&(j>512);ok=wp(floor&~big)>.98
t=nb(wp(m31*f),ok,5);hole=np.uint8((B(ok,5)<.3)&floor)        # floor hidden by the table in photo 31
t=(cv2.inpaint(np.uint8(np.sqrt(np.clip(t,0,1))*255),cv2.dilate(hole,np.ones((5,5))),12,cv2.INPAINT_TELEA)/255.)**2;t=np.where(hole>0,B(t,8),t)
relight(32,t,1.)
src=open('photos/site_before/maps.js',encoding='utf-8').read();os.makedirs('photos/relit',exist_ok=True)
for n,m in new.items():
    b=io.BytesIO();Image.fromarray(np.uint8(np.sqrt(m)*255+.5)).save(b,'WEBP',quality=72,method=4);open(f'photos/relit/{n:02d}.webp','wb').write(b.getvalue())
    src,k=re.subn(rf'(?m)^((?:lights:\{{)?{n}:")[^"]*"',lambda z:z[1]+'data:image/webp;base64,'+base64.b64encode(b.getvalue()).decode()+'"',src);assert k==1,(n,k)
g=json.load(open('photos/maps/gain.json'));src,k=re.subn(r'"32": [\d.]+',f'"32": {g["31"]}',src,count=1);assert k==1
src=src.replace('tools/maps.py.','tools/maps.py; floors of 2, 5, 13, 20-22 and 32 corrected by tools/relight.py.')
open('docs/maps.js','w',encoding='utf-8').write(src)
# plan data, from the same code that makes the printout
out={}
xd=np.arange(-23.9,20,.2);yd=np.arange(15.9,-5.6,-.2);ys=np.where(yd>8,8+(yd-8)*.75,yd);a,b=np.meshgrid((xd+22)*4,(ys+5.5)*4)
for n in D:
    v=cv2.remap(np.float32(q['grid'](n)),np.float32(a),np.float32(b),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    al=np.uint8(255*(.10+.85*np.clip((v-.2)/.8,0,1)**1.4));im=np.dstack([np.full((*al.shape,3),255,np.uint8),al]);o=io.BytesIO();Image.fromarray(im,'RGBA').save(o,'WEBP',quality=60,alpha_quality=100,method=6)
    out[n]={'p':[[[round(x,1),round(y,1)] for x,y in p] for p in D[n]['poly']],'i':'data:image/webp;base64,'+base64.b64encode(o.getvalue()).decode()}
areas={k:[[n for n in l if q['LAB'][n]==k],[n for n in l if q['LAB'][n]!=k]] for k,l in q['in_'].items()}
open('docs/plan.js','w').write('// Where each light lands, in feet, from the printed stage light map (tools/relight.py).\nwindow.PLAN='+json.dumps({'lights':out,'areas':areas},separators=(',',':'))+'\n')
print('plan.js KB',os.path.getsize('docs/plan.js')//1024,'maps.js KB',os.path.getsize('docs/maps.js')//1024);print(areas)
r=[]
for n in new:
    for m in (load(n),new[n]): z=cv2.resize(np.uint8(np.sqrt(m)*255),(780,400));cv2.putText(z,str(n),(8,34),0,1.1,255,2);r.append(z[150:])
cv2.imwrite('photos/z.png',np.vstack([np.hstack(r[k:k+2]) for k in (0,2,4)]))   # 2, 5, 13: photo, corrected
