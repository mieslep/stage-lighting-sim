/* The stand-in actor: a simple figure lit by whatever lights reach it.
   Units are feet. x runs to the actor's left (the audience's right), y upstage, z up.
   How much light reaches the body is an estimate, worked out from where each light lands on the stage. */
const makeActor=()=>{
  /* ---- the figure, seen from the front: rounded shapes joined together ---- */
  const cap=(p,a,b,r,s)=>{const x=p[0]-a[0],y=p[1]-a[1],z=p[2]-a[2],u=b[0]-a[0],v=b[1]-a[1],w=b[2]-a[2],t=Math.max(0,Math.min(1,(x*u+y*v+z*w)/(u*u+v*v+w*w)));return Math.hypot(x-u*t,y-v*t,z-w*t)-r-(s-r)*t}
  const egg=(p,c,r)=>{const x=(p[0]-c[0])/r[0],y=(p[1]-c[1])/r[1],z=(p[2]-c[2])/r[2],k=Math.hypot(x,y,z),g=Math.hypot(x/r[0],y/r[1],z/r[2]);return g?k*(k-1)/g:-r[0]}
  const mix=(a,b,k)=>{const h=Math.max(k-Math.abs(a-b),0)/k;return Math.min(a,b)-h*h*k/4}
  function dist(q){const p=[Math.abs(q[0]),q[1],q[2]] // both sides are the same
    const head=Math.min(egg(p,[0,0,5.26],[.33,.38,.44]),cap(p,[0,-.36,5.3],[0,-.42,5.17],.03,.065)),neck=cap(p,[0,.03,4.6],[0,0,5],.17,.16)
    let shirt=mix(egg(p,[0,0,4.02],[.62,.36,.72]),cap(p,[0,.02,4.5],[.6,.02,4.42],.2,.19),.25);shirt=mix(shirt,egg(p,[0,0,3.3],[.52,.34,.42]),.2)
    shirt=mix(shirt,cap(p,[.68,.02,4.4],[.86,.02,3.5],.19,.14),.08)
    const arm=cap(p,[.86,.02,3.5],[.84,-.16,2.72],.115,.085),hand=egg(p,[.84,-.2,2.52],[.09,.12,.2])
    let leg=mix(cap(p,[.27,0,2.95],[.3,0,1.6],.27,.19),cap(p,[.3,0,1.6],[.32,.04,.3],.19,.13),.1);leg=mix(leg,egg(p,[0,0,3.05],[.5,.33,.3]),.15)
    const shoe=cap(p,[.33,.04,.13],[.4,-.42,.1],.14,.12)
    let d=head,m=0;for(const[v,n]of[[neck,0],[shirt,1],[arm,0],[hand,0],[leg,2],[shoe,3]])if(v<d){d=v;m=n}
    return[d,m]}
  const PAINT=[[.46,.31,.22],[.5,.5,.52],[.13,.15,.2],[.05,.045,.04]],HAIR=[.045,.035,.03]
  function paint(p,m){if(m||p[2]<4.95)return PAINT[m]
    const x=Math.abs(p[0]);if(p[2]>5.5-.12*(x/.3)||(p[1]>.02&&p[2]>5.02))return HAIR
    if(p[1]<0){const e=Math.hypot((x-.13)/.055,(p[2]-5.31)/.032);if(e<1)return e<.5?[.03,.025,.02]:[.6,.58,.55]
      if(x>.06&&x<.2&&Math.abs(p[2]-5.4)<.014)return HAIR
      if(x<.1&&Math.abs(p[2]-5.02)<.018)return[.3,.11,.09]}
    return PAINT[0]}
  /* for every dot of the picture: where on the body it is, which way it faces, its color */
  function trace(w,h,cx,cz,span){const s=span/h,n=w*h,g={w,h,s,cx,cz,span,a:new Float32Array(n),p:new Float32Array(n*3),n:new Float32Array(n*3),c:new Float32Array(n*3),on:[]}
    for(let j=0,i=0;j<h;j++)for(let k=0;k<w;k++,i++){const x=cx+(k+.5-w/2)*s,z=cz-(j+.5-h/2)*s;let y=-.75,best=9,by=0,d=9,m=0
      for(let t=0;t<40&&y<.7;t++){[d,m]=dist([x,y,z]);if(d<best){best=d;by=y}if(d<.004)break;y+=Math.max(.006,d*.8)}
      const a=d<.004?1:Math.max(0,1-best/s);if(a<=0)continue;if(a<1)y=by
      const e=.012,f=(a,b,c)=>dist([x+a,y+b,z+c])[0],v=[f(e,0,0)-f(-e,0,0),f(0,e,0)-f(0,-e,0),f(0,0,e)-f(0,0,-e)],l=Math.hypot(...v)||1
      g.a[i]=a;g.p.set([x,y,z],i*3);g.n.set(v.map(q=>q/l),i*3);g.c.set(paint([x,y,z],dist([x,y,z])[1]),i*3);g.on.push(i)}
    g.cv=document.createElement('canvas');g.cv.width=w;g.cv.height=h;g.ctx=g.cv.getContext('2d');g.im=g.ctx.createImageData(w,h);return g}
  const body=trace(108,270,0,2.86,5.9),face=trace(150,150,0,5.02,1.75)
  /* ---- light reaching the figure, per light ---- */
  function aim(g,at,lights,view){ // at: feet; view: unit vector from the camera to the actor, flat
    const[fx,fy]=view;g.w8=lights.map(L=>{const o=new Float32Array(g.on.length)
      g.on.forEach((i,k)=>{const px=g.p[i*3],py=g.p[i*3+1],pz=g.p[i*3+2],nx=g.n[i*3],ny=g.n[i*3+1],nz=g.n[i*3+2]
        const X=L.x-(at[0]+px*fy+py*fx),Y=L.y-(at[1]-px*fx+py*fy),Z=L.z-(at[2]+pz),d=Math.hypot(X,Y,Z),lx=(X*fy-Y*fx)/d,ly=(X*fx+Y*fy)/d,lz=Z/d
        const c=nx*lx+ny*ly+nz*lz,rim=ly>0?(1-Math.min(1,Math.abs(ny)))**2*ly*Math.max(0,c+.35)*1.3:0,h=Math.max(0,Math.min(8.99,pz*1.5)),q=h|0
        o[k]=(Math.max(0,(c+.12)/1.12)+rim)*(L.e[q]+(L.e[q+1]-L.e[q])*(h-q))});return{s:L.s,o}})}
  const lut=new Uint8ClampedArray(1025);for(let i=0;i<=1024;i++){const v=i/1024;lut[i]=255*(v<=.0031308?12.92*v:1.055*v**(1/2.4)-.055)}
  function shade(g,u,e,fill){const n=g.on.length,R=new Float32Array(n).fill(fill[0]),G=new Float32Array(n).fill(fill[1]),B=new Float32Array(n).fill(fill[2])
    for(const{s,o}of g.w8||[]){const r=u[s*3],q=u[s*3+1],b=u[s*3+2];if(r+q+b<=0)continue;for(let k=0;k<n;k++){const w=o[k];R[k]+=w*r;G[k]+=w*q;B[k]+=w*b}}
    const d=g.im.data,f=v=>lut[1024*(1-Math.exp(-v))|0]
    for(let k=0;k<n;k++){const i=g.on[k],c=i*3,o=i*4;d[o]=f(R[k]*g.c[c]*e+.0012);d[o+1]=f(G[k]*g.c[c+1]*e+.0012);d[o+2]=f(B[k]*g.c[c+2]*e+.0015);d[o+3]=g.a[i]*255}
    g.ctx.putImageData(g.im,0,0)}
  return{body,face,aim,shade}}
