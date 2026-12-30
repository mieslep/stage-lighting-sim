/* The stand-in actor: a simple figure lit by whatever lights reach it.
   Units are feet. x runs to the actor's left (the audience's right), y upstage, z up.
   How much light reaches the body is an estimate, worked out from where each light lands on the stage. */
/* What can be chosen. Every choice goes with every other one. */
const ACTOR={
  hair:['Short','Shaved','Curls','Shoulder length','Bun','Braids','Headscarf'],
  clothes:['T-shirt and pants','Long sleeves and pants','T-shirt and skirt','Long robe'],
  skin:['#f3d3bd','#e3b48f','#c68e63','#9c683f','#6e452a','#472b1c'],
  tint:['#1d1815','#4a2e1e','#8f5a2c','#d9b26a','#a8432a','#9a9a9c','#3f7f86'], // hair or headscarf
  shirt:['#bcbcbf','#26262a','#a83232','#2f5fa8','#d19a2a','#3f7a4a'],
  low:48,high:80} // height in inches
const makeActor=()=>{
  let look={hair:0,clothes:0,skin:'#c68e63',tint:'#1d1815',shirt:'#bcbcbf'}
  /* ---- the figure, seen from the front: rounded shapes joined together ---- */
  const cap=(p,a,b,r,s)=>{const x=p[0]-a[0],y=p[1]-a[1],z=p[2]-a[2],u=b[0]-a[0],v=b[1]-a[1],w=b[2]-a[2],t=Math.max(0,Math.min(1,(x*u+y*v+z*w)/(u*u+v*v+w*w)));return Math.hypot(x-u*t,y-v*t,z-w*t)-r-(s-r)*t}
  const egg=(p,c,r)=>{const x=(p[0]-c[0])/r[0],y=(p[1]-c[1])/r[1],z=(p[2]-c[2])/r[2],k=Math.hypot(x,y,z),g=Math.hypot(x/r[0],y/r[1],z/r[2]);return g?k*(k-1)/g:-r[0]}
  const mix=(a,b,k)=>{const h=Math.max(k-Math.abs(a-b),0)/k;return Math.min(a,b)-h*h*k/4}
  const bump=(p,f,k)=>k*Math.sin(p[0]*f)*Math.sin(p[1]*f+1)*Math.sin(p[2]*f)
  /* hair: 4 */
  function hair(p){const h=look.hair,x=p[0],y=p[1],z=p[2]
    if(h===1)return 9
    if(h===6){const hood=egg(p,[0,.04,5.24],[.4,.44,.52]),open=(Math.hypot(x/.27,(z-5.2)/.36)-1)*.27,drape=cap(p,[0,.04,4.85],[0,.02,4.42],.27,.42)
      return Math.min(Math.max(hood,-Math.max(open,y+.02)),Math.max(drape,-Math.max(open,y+.02)))}
    if(h===2)return Math.max(egg(p,[0,.08,5.4],[.52,.48,.46])+bump(p,26,.03),Math.min(5.5-z,Math.max(-.06-y,4.95-z)))
    const top=Math.max(egg(p,[0,.04,5.3],[.365,.4,.445]),Math.min(5.52-.35*x-z,Math.max(-.04-y,5.02-z)))
    if(h===3)return mix(top,Math.min(cap(p,[.31,.03,5.3],[.36,-.02,4.5],.1,.1),Math.max(egg(p,[0,.17,4.95],[.4,.24,.6]),-.02-y)),.06)
    if(h===4)return Math.min(top,egg(p,[0,.06,5.86],[.19,.19,.17]))
    if(h===5)return Math.min(top,cap(p,[.34,-.02,5.2],[.36,-.3,4.02],.075,.06)+.014*Math.sin(z*34))
    return top}
  /* Each dot is traced at one height, so only the parts near that height are worth measuring. */
  function dist(q){const p=[Math.abs(q[0]),q[1],q[2]],c=look.clothes,z=p[2];let d=9,m=0;const add=(v,n)=>{if(v<d){d=v;m=n}} // both sides are the same
    if(z>4.3){add(Math.min(egg(p,[0,0,5.26],[.325,.38,.44]),cap(p,[0,-.36,5.28],[0,-.4,5.18],.03,.055)),0);add(cap(p,[0,.03,4.6],[0,0,5],.155,.145),0)}
    if(z>3.7)add(hair(p),4)
    if(z>2.4&&z<5){let s=mix(egg(p,[0,0,4.02],[.56,.35,.72]),cap(p,[0,.02,4.48],[.54,.02,4.4],.19,.18),.25);s=mix(s,egg(p,[0,0,3.3],[.5,.34,.42]),.2)
      s=mix(s,cap(p,[.62,.02,4.38],[.8,.02,3.5],.18,.135),.08);if(c===1||c===3)s=Math.min(s,cap(p,[.8,.02,3.55],[.79,-.15,2.74],.135,c===3?.17:.11));add(s,1)}
    if(z>2.1&&z<3.9){add(cap(p,[.8,.02,3.5],[.79,-.16,2.72],.112,.085),0);add(egg(p,[.79,-.2,2.52],[.09,.12,.2]),0)}
    if(c>1){const lo=c===2?1.75:.35,top=c===2?3.02:3.3,wide=c===2?.64:.62;if(z<top+.3&&z>lo-.3){const R=.5+(wide-.5)*(top-Math.max(lo,Math.min(top,z)))/(top-lo);add(Math.max((Math.hypot(p[0],p[1]*1.4)-R)*.7,lo-z,z-top),c===2?2:1)}}
    if(z<(c===3?.6:c===2?2:3.7)){let l=mix(cap(p,[.27,0,2.95],[.3,0,1.6],.27,.19),cap(p,[.3,0,1.6],[.32,.04,.3],.19,.13),.1);if(z>2)l=mix(l,egg(p,[0,0,3.05],[.5,.33,.3]),.15);add(l,c>1?5:2)}
    if(z<.6)add(cap(p,[.33,.04,.13],[.4,-.42,.1],.14,.12),3)
    return[d,m]}
  const lin=h=>[1,3,5].map(i=>{const v=parseInt(h.slice(i,i+2),16)/255;return v<=.04045?v/12.92:((v+.055)/1.055)**2.4})
  function paint(p,m){if(m===1)return lin(look.shirt);if(m===2)return[.13,.15,.2];if(m===5)return[.035,.035,.045];if(m===3)return[.05,.045,.04];if(m===4)return lin(look.tint)
    const skin=lin(look.skin);if(p[2]<4.95||p[1]>0)return skin
    const x=Math.abs(p[0]),e=Math.hypot((x-.13)/.058,(p[2]-5.29)/.036);if(e<1)return e<.55?[.03,.025,.02]:[.6,.58,.55]
    if(x>.07&&x<.19&&Math.abs(p[2]-5.385+(x-.13)**2*2)<.01)return skin.map(v=>v*.22)
    if(x<.085&&Math.abs(p[2]-5.03)<.018)return[skin[0]*.7,skin[1]*.42,skin[2]*.42]
    return skin}
  /* for every dot of the picture: where on the body it is, which way it faces, its color */
  function trace(w,h,cx,cz,span){const s=span/h,n=w*h,g={w,h,s,cx,cz,span,a:new Float32Array(n),p:new Float32Array(n*3),n:new Float32Array(n*3),c:new Float32Array(n*3),m:new Uint8Array(n),on:[]}
    for(let j=0,i=0;j<h;j++)for(let k=0;k<w;k++,i++){const x=cx+(k+.5-w/2)*s,z=cz-(j+.5-h/2)*s;let y=-.75,best=9,by=0,d=9,m=0,bm=0
      for(let t=0;t<40&&y<.7;t++){[d,m]=dist([x,y,z]);if(d<best){best=d;by=y;bm=m}if(d<.004)break;y+=Math.max(.006,d*.8)}
      const a=d<.004?1:Math.max(0,1-best/s);if(a<=0)continue;if(a<1){y=by;m=bm}
      const e=.012,f=(a,b,c)=>dist([x+a,y+b,z+c])[0],v=[f(e,0,0)-f(-e,0,0),f(0,e,0)-f(0,-e,0),f(0,0,e)-f(0,0,-e)],l=Math.hypot(...v)||1
      g.a[i]=a;g.p.set([x,y,z],i*3);g.n.set(v.map(q=>q/l),i*3);g.m[i]=m;g.on.push(i)}
    g.cv=document.createElement('canvas');g.cv.width=w;g.cv.height=h;g.ctx=g.cv.getContext('2d');g.im=g.ctx.createImageData(w,h);return g}
  const color=g=>{for(const i of g.on)g.c.set(paint([g.p[i*3],g.p[i*3+1],g.p[i*3+2]],g.m[i]),i*3)}
  /* put on a look; only a new shape needs tracing again */
  const out={body:null,face:null,aim,shade,wear(o){const same=out.body&&o.hair===look.hair&&o.clothes===look.clothes;look={...o};if(!same){out.body=trace(110,290,0,3,6.4);out.face=trace(150,150,0,5.1,2)}color(out.body);color(out.face)}}
  /* ---- light reaching the figure, per light ---- */
  function aim(g,at,lights,view,size){ // at: feet; view: unit vector from the camera to the actor, flat; size: 1 is 5.7 ft tall
    const[fx,fy]=view;g.w8=lights.map(L=>{const o=new Float32Array(g.on.length)
      g.on.forEach((i,k)=>{const px=g.p[i*3]*size,py=g.p[i*3+1]*size,pz=g.p[i*3+2]*size,nx=g.n[i*3],ny=g.n[i*3+1],nz=g.n[i*3+2]
        const X=L.x-(at[0]+px*fy+py*fx),Y=L.y-(at[1]-px*fx+py*fy),Z=L.z-(at[2]+pz),d=Math.hypot(X,Y,Z),lx=(X*fy-Y*fx)/d,ly=(X*fx+Y*fy)/d,lz=Z/d
        const c=nx*lx+ny*ly+nz*lz,rim=ly>0?(1-Math.min(1,Math.abs(ny)))**2*ly*Math.max(0,c+.35)*1.3:0,h=Math.max(0,Math.min(8.99,pz*1.5)),q=h|0
        o[k]=(Math.max(0,(c+.12)/1.12)+rim)*(L.e[q]+(L.e[q+1]-L.e[q])*(h-q))});return{s:L.s,o}})}
  const lut=new Uint8ClampedArray(1025);for(let i=0;i<=1024;i++){const v=i/1024;lut[i]=255*(v<=.0031308?12.92*v:1.055*v**(1/2.4)-.055)}
  function shade(g,u,e,fill){const n=g.on.length,R=new Float32Array(n).fill(fill[0]),G=new Float32Array(n).fill(fill[1]),B=new Float32Array(n).fill(fill[2])
    for(const{s,o}of g.w8||[]){const r=u[s*3],q=u[s*3+1],b=u[s*3+2];if(r+q+b<=0)continue;for(let k=0;k<n;k++){const w=o[k];R[k]+=w*r;G[k]+=w*q;B[k]+=w*b}}
    const d=g.im.data,f=v=>lut[1024*(1-Math.exp(-v))|0]
    for(let k=0;k<n;k++){const i=g.on[k],c=i*3,o=i*4;d[o]=f(R[k]*g.c[c]*e+.0012);d[o+1]=f(G[k]*g.c[c+1]*e+.0012);d[o+2]=f(B[k]*g.c[c+2]*e+.0015);d[o+3]=g.a[i]*255}
    g.ctx.putImageData(g.im,0,0)}
  return out}
