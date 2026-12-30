import os,math,cv2,base64,numpy as np
import json
D={int(k):v for k,v in json.load(open('photos/foot.json')).items()}
LAB={1:'DL',2:'UL',3:'MC',4:'MC',5:'UR',6:'DR',7:'MR',8:'ML',9:'MR',10:'MC',11:'ML',12:'ML',13:'DC',14:'DR',15:'DL',16:'WL',17:'ML',18:'MC',19:'MR',20:'UR',21:'UC',22:'UL',23:'UL',24:'UL',25:'UC',26:'UC',27:'UR',28:'UR',29:'UL',30:'UR',31:'DR',32:'DL'}
NM={1: 'DL', 2: 'UL', 3: 'RC', 4: 'LC', 5: 'UR', 6: 'DR', 7: 'SR', 8: 'SL', 9: 'SR', 10: 'C', 11: 'SL', 12: 'SL', 13: 'DC', 14: 'DR', 15: 'DL', 16: 'LW', 17: 'SL', 18: 'C', 19: 'SR', 20: 'UR', 21: 'UC', 22: 'UL', 23: 'Far L', 24: 'L', 25: 'LC', 26: 'RC', 27: 'R', 28: 'Far R', 29: 'UL', 30: 'UR', 31: 'DR', 32: 'DL'}
kind=lambda n:'Front light' if n<=13 else 'Top light' if n<=19 else 'Back light' if n<=22 else 'Wash' if n<=28 else 'Side light'
rgb=lambda n:9<=n<=28
PX={1:(595,966),2:(795,967),3:(988,970),4:(1165,970),5:(1336,964),6:(1525,950),7:(1411,884),8:(718,913),9:(876,899),10:(1071,948),11:(1245,884),12:(1449,799),13:(1070,790),14:(945,687),15:(1175,681),16:(1429,615),17:(1273,581),18:(1067,587),19:(852,586),20:(901,420),21:(1064,420),22:(1234,421),23:(1311,326),24:(1212,326),25:(1114,326),26:(1013,326),27:(911,326),28:(816,326),29:(655,435),30:(1494,430),31:(1528,600),32:(527,605)}
POS={n:((x-1076)/25.3,(705-y)/25.3) for n,(x,y) in PX.items()}
up=lambda y:8+(y-8)*8/6 if y>8 else y
for n in D:
    for k in ('poly','soft'): D[n][k]=[[(x,min(up(y),16)) for x,y in p] for p in D[n][k]]
POS={n:(x,15.1 if 23<=n<=28 else up(y)) for n,(x,y) in POS.items()}
POS[13]=(0,POS[13][1])
# 13: circle that meets the front edge of the stage, bottom trimmed to the apron curve
D[13]['poly']=[[(x,max(y,10.34-math.sqrt(15.84**2-x*x))) for x,y in ((7.1*math.cos(t*math.pi/90),.9+7.1*math.sin(t*math.pi/90)) for t in range(180))]]
in_={a:[n for n in D if D[n]['areas'][a]>=(.25 if n in (29,30) else .5) or LAB[n]==a] for a in D[1]['areas']}
in_['WL']=[12,16,29,32]  # plot shows 12 reaching the edge of the wing
for a,l in in_.items(): print(a,l,'main',[n for n in l if LAB[n]==a])
for n in D:
    if D[n]['areas'][LAB[n]]<.35: print('label outside measured area:',n,LAB[n],D[n]['areas'])
P=lambda pts,s,ox,oy:' '.join(f'{ox+x*s:.1f},{oy-y*s:.1f}' for x,y in pts)
# Stage in feet from the scale drawing (1/4in = 1ft): x from center, + is stage left; y=0 is the straight front edge
arc=[(-12+i*.6,10.34-math.sqrt(15.84**2-(-12+i*.6)**2)) for i in range(41)]
STAGE=[(-24,0),(-24,8),(20,8),(20,0)]+arc[::-1]
RC=lambda x0,x1,y0,y1:[(x0,y0),(x0,y1),(x1,y1),(x1,y0)]
PLAT=RC(-12,12,8,16)
STEPS=[RC(-13,-12,8,16),RC(-14,-13,8,16),RC(12,13,8,16),RC(13,14,8,16)]
TONE=lambda v:240-195*np.clip((v-.2)/.8,0,1)**1.4   # brightness 0-1 to print gray
def grid(n):    # 0-1 brightness; 13 stays gray out to its edge
    v=np.load(f'photos/int{n:02d}.npy');return .45+.55*v if n==13 else v
def shade(n):   # darker = brighter; the photo grid runs y -5.5..14 ft, drawn as -5.5..16
    v=grid(n);yd=np.arange(16,-5.6,-.1);xd=np.arange(-24,20.01,.1)
    ys=np.where(yd>8,8+(yd-8)*6/8,yd);gx,gy=np.meshgrid((xd+22)*4,(ys+5.5)*4)
    t=cv2.remap(v,gx.astype(np.float32),gy.astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    return 'data:image/png;base64,'+base64.b64encode(cv2.imencode('.png',TONE(t).astype(np.uint8))[1]).decode()
MARK=os.environ.get('MARK','A')   # A: same everywhere, B: arrow on off-stage lights, C: ring for off-stage lights
def mini(n,g=False):
    s=3.35;ox=84.7;oy=57;x,y=POS[n]
    o=f'<svg viewBox="0 0 156 96"><polygon points="{P(STAGE,s,ox,oy)}" class="st"/>'
    for p in D[n]['soft']: o+=f'<polygon points="{P(p,s,ox,oy)}" class="soft"/>'
    if g:
        o+=f'<clipPath id="c{n}">'+''.join(f'<polygon points="{P(p,s,ox,oy)}"/>' for p in D[n]['poly'])+f'</clipPath><image href="{shade(n)}" x="{ox-24.05*s:.2f}" y="{oy-16.05*s:.2f}" width="{44.1*s:.2f}" height="{21.6*s:.2f}" preserveAspectRatio="none" clip-path="url(#c{n})"/>'
    for p in D[n]['poly']: o+=f'<polygon points="{P(p,s,ox,oy)}" class="lit{" no" if g else ""}"/>'
    o+=f'<polygon points="{P(STAGE,s,ox,oy)}" class="ln"/><polygon points="{P(PLAT,s,ox,oy)}" class="ln"/>'+''.join(f'<polygon points="{P(q,s,ox,oy)}" class="ln"/>' for q in STEPS)
    X,Y=ox+x*s,min(oy-y*s,91)
    off=not((-12<=x<=12 and 8<=y<=16) or (-24<=x<=20 and 0<=y<=8) or (y<0 and x*x+(y-10.34)**2<=15.84**2))
    if off and MARK=='B':     # short arrow from the light toward its area
        q=max(D[n]['poly'],key=len);cx=ox+s*sum(p[0] for p in q)/len(q);cy=oy-s*sum(p[1] for p in q)/len(q)
        L_=math.hypot(cx-X,cy-Y);ux,uy=(cx-X)/L_,(cy-Y)/L_;a0,a1=5.6,15
        o+=f'<path d="M{X+ux*a0:.1f},{Y+uy*a0:.1f}L{X+ux*(a1-3):.1f},{Y+uy*(a1-3):.1f}" class="ar"/><polygon points="{X+ux*a1:.1f},{Y+uy*a1:.1f} {X+ux*(a1-4.5)-uy*2.6:.1f},{Y+uy*(a1-4.5)+ux*2.6:.1f} {X+ux*(a1-4.5)+uy*2.6:.1f},{Y+uy*(a1-4.5)-ux*2.6:.1f}"/>'
    c='dot ring' if off and MARK=='C' else 'dot'
    o+=(f'<rect x="{X-7:.1f}" y="{Y-2.2:.1f}" width="14" height="6" rx="1.5" class="dot"/>' if 23<=n<=28 else f'<circle cx="{X:.1f}" cy="{Y:.1f}" r="4.5" class="{c}"/>')
    return f'<div class="m"><div class="t"><b>{n}</b><span>{kind(n)}, {NM[n]}</span>{"<i>color</i>" if rgb(n) else ""}</div>{o}</svg></div>'
# front: areas
s=22.4;ox=545;oy=364
def box(a,name,x,y,w):
    X=ox+x*s;Y=oy-y*s;main=[n for n in in_[a] if LAB[n]==a]
    o=f'<text x="{X}" y="{Y}" class="an" text-anchor="middle">{name}</text>';Y+=25
    if main: o+=f'<text x="{X}" y="{Y}" class="mn" text-anchor="middle">{"&#160;&#160;".join(f"<tspan class='u'>{n}</tspan>" if rgb(n) else str(n) for n in main)}</text>'
    else: Y-=22
    Y+=17
    for lab,f in (('White',False),('Color',True)):
        l=[str(n) for n in in_[a] if rgb(n)==f and n not in main]
        k=8 if not f else 7
        for i in range(0,len(l),k):
            o+=f'<text x="{X}" y="{Y}" class="nm" text-anchor="middle">'+(f'<tspan class="k">{lab}&#8194;</tspan>' if i==0 else '')+'&#8194;'.join(l[i:i+k])+'</text>';Y+=15.5
    return o
L=lambda x1,y1,x2,y2:f'<line x1="{ox+x1*s}" y1="{oy-y1*s}" x2="{ox+x2*s}" y2="{oy-y2*s}" class="dv"/>'
FS=[RC(-1.6,1.4,-6.5,-5.5)]
f=f'<svg viewBox="0 0 1000 530" class="big"><polygon points="{P(PLAT,s,ox,oy)}" class="pl"/><polygon points="{P(STAGE,s,ox,oy)}" class="fl"/>'+''.join(f'<polygon points="{P(q,s,ox,oy)}" class="stp"/>' for q in STEPS+FS)
f+=L(-4,14.1,-4,-4.9)+L(4,14.1,4,-4.9)+L(-12,3,12,3)+L(-12,0,-12,7.2)+L(12,0,12,7.2)
for a,nm,x,y in (('UR','UR',-8,13.2),('UC','UC',0,13.2),('UL','UL',8,13.2),('MR','SR',-8,7.25),('MC','C',0,7.25),('ML','SL',8,7.25),('DR','DR',-7.8,2.1),('DC','DC',0,2.1),('DL','DL',7.8,2.1),('WR','RW',-18,4.6),('WL','LW',16,4.6)): f+=box(a,nm,x,y,8)
for n in range(23,29):
    x=(25.5-n)*4;f+=f'<rect x="{ox+(x-1.75)*s:.1f}" y="{oy-15.75*s:.1f}" width="{3.5*s}" height="{1.35*s:.1f}" class="bar"/><text x="{ox+x*s:.1f}" y="{oy-14.78*s:.1f}" text-anchor="middle" class="bt">{n}</text>'
T=lambda x,y,t,c="nt",e="":f'<text x="{ox+x*s:.1f}" y="{oy-y*s:.1f}" text-anchor="middle" class="{c}"{e}>{t}</text>'
for a,b,m in ((-23.8,-11.7,-18),(10.9,19.8,16)):   # traveler curtain
    f+='<path class="cu" d="M'+' '.join(f'{ox+(a+t*.1)*s:.1f},{oy-7.55*s+4*math.sin(t*1.05):.1f}' for t in range(int((b-a)*10)+1))+'"/>'+T(m,6.5,'Curtain')
for x in (-13,13): f+=f'<text transform="translate({ox+x*s+4:.1f},{oy-12*s:.1f}) rotate(-90)" text-anchor="middle" class="sm">Steps</text>'
f+=T(-19,12,'BSR')+T(17.6,12,'BSL')+T(-8,8.4,'Platform')+T(5.2,-6.3,'Audience')+'</svg>'
html=f'''<!DOCTYPE html><html lang="en"><meta charset="utf-8"><title>Stage light map</title><style>
@page{{size:11in 8.5in;margin:.4in}}*{{box-sizing:border-box}}body{{margin:0;font:11pt/1.35 "Segoe UI",Arial,sans-serif;color:#000}}
.pg{{height:7.65in;overflow:hidden;display:flex;flex-direction:column}}.pg+.pg{{break-before:page}}
h1{{font-size:21pt;line-height:1.1;margin:0}}.sub{{margin:3pt 0 6pt}}
.big{{width:100%;height:5.9in}}.bar{{fill:#666;print-color-adjust:exact}}.bt{{fill:#fff;font-size:20px;font-weight:800;text-decoration:underline}}.cu{{fill:none;stroke:#000;stroke-width:2}}.fl,.pl{{fill:#fff;stroke:#000;stroke-width:2.2}}.pl{{fill:#f0f0f0}}.dv{{stroke:#888;stroke-width:1.2;stroke-dasharray:5 4}}
.an{{font-size:16px;font-weight:700}}.nm{{font-size:13.5px}}.k{{font-size:12.5px;fill:#444}}.mn{{font-weight:800;font-size:22px}}.stp{{fill:#fff;stroke:#000;stroke-width:1.2}}.sm{{font-size:12px;fill:#444;paint-order:stroke;stroke:#fff;stroke-width:4px}}.u{{text-decoration:underline;text-decoration-thickness:2px}}.nt{{font-size:15px;fill:#444}}
.wall{{display:grid;grid-template-columns:auto repeat(6,1fr);border:1.5pt solid #000;font-size:10pt}}.wall>*{{padding:3pt 6pt;border-left:.5pt solid #888}}.wall>:first-child{{border:0;font-weight:700}}.wall b{{font-size:12pt}}
.ty{{display:flex;justify-content:space-between;white-space:nowrap;font-size:9.5pt;gap:.12in;margin-top:auto;padding-top:5pt}}.ty p{{margin:0}}
.g{{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:.04in .14in;flex:1;align-content:space-between}}.m svg{{width:100%;height:.88in;display:block}}
.t{{display:flex;align-items:baseline;gap:3pt;font-size:8pt;line-height:1.1;white-space:nowrap}}.t span{{letter-spacing:-.1pt}}.t b{{font-size:14pt}}.t i{{margin-left:auto;font-style:normal;border:.7pt solid #000;border-radius:6pt;padding:0 3pt;margin-right:1pt;font-size:7pt}}
.st{{fill:#fff}}.lit{{fill:#a8a8a8;stroke:#000;stroke-width:.8}}.no{{fill:none}}.ramp{{display:flex;align-items:center;gap:7pt;font-weight:700}}.ramp i{{display:block;width:2.6in;height:.2in;border:.7pt solid #000;background:linear-gradient(90deg,{','.join('rgb(%d,%d,%d)'%((int(240-195*k/10),)*3) for k in range(11))});print-color-adjust:exact}}.soft{{fill:#dedede;stroke:#777;stroke-width:.6;stroke-dasharray:2 1.5}}.ln{{fill:none;stroke:#555;stroke-width:.8}}.dot{{fill:#ffd60a;stroke:#000;stroke-width:1.2;print-color-adjust:exact}}.dot.ring{{fill:#fff;stroke:#000;stroke-width:1}}.dot.ring{{fill:#fff;stroke:#ffc400;stroke-width:2.6}}.ar{{stroke:#000;stroke-width:1.4;fill:none}}.key{{grid-column:span 4;align-self:center;padding-left:.15in;font-size:10.5pt}}.key p{{margin:0 0 3pt}}
</style><div class="pg"><h1>Which lights hit this part of the stage?</h1><p class="sub">Find the area you want to light, then use the numbers in it. Big numbers are aimed mainly there; small ones reach it too.</p>
{f}
<div class="ty"><p><b>White lights:</b> 1 to 8 and 29 to 32.</p><p><b>Color lights (underlined):</b> 9 to 28.</p><p><b>Washbars 23 to 28</b> light the back wall.</p><p><b>To turn on light 7 at 50%:</b> type 7 a 50, Enter.</p></div></div>
<div class="pg"><h1>What does each light hit?</h1><p class="sub">Gray is the lit area. Yellow marks the light itself. The audience is at the bottom, so SR is on your left.</p><div class="g">{''.join(mini(n) for n in range(1,33))}</div></div>
<div class="pg pg3"><h1>Where is each light brightest?</h1><p class="sub">Darker shading means more light. Each light is compared with its own brightest spot, not with the other lights.</p><div class="g">{''.join(mini(n,True) for n in range(1,33))}
<div class="key"><div class="ramp">Dimmest<i></i>Brightest</div></div></div></div></html>'''
open(os.environ.get('OUT','print/stage-light-map.html'),'w',encoding='utf-8').write(html)
