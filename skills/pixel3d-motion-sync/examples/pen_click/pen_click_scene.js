// ===== pen: local y up, button on top, tip at the bottom. Angles in "slots": 8 slots of 45 deg, even = deep, odd = shallow =====
const A=1.12,DUR=40;                                  // voice was sped up by A; all story times below are in ORIGINAL voice seconds
const SL=.42,YD=1.55,YS=.75,TOPY=2.3;                 // tooth slope per slot, fin height at rest in deep / shallow slot
const ang=u=>(u-4.5)*PI/4;
const scene=new THREE.Scene();scene.background=new THREE.Color(0x14171c);scene.environment=studioEnv();scene.environmentIntensity=.8;
const pen=new THREE.Group();scene.add(pen);
const cam=new THREE.PerspectiveCamera(30,W/H,2,80),cam2=new THREE.PerspectiveCamera(30,1,2,80);
const key=new THREE.SpotLight(0xfff0dc,520,0,.7,.5);key.castShadow=true;key.shadow.mapSize.set(1024,1024);key.shadow.bias=-.002;key.shadow.normalBias=.03;scene.add(key,key.target);
const flash=new THREE.PointLight(0xffa040,0,5,1.6);pen.add(flash);
const add=(g,m,x=0,y=0,z=0,p=pen)=>{const o=new THREE.Mesh(g,m);o.position.set(x,y,z);o.castShadow=o.receiveShadow=true;p.add(o);return o};
const Gp=(p=pen)=>{const g=new THREE.Group();p.add(g);return g};
const cyl=(r1,r2,h,s=40,open=false,a=0,b=2*PI)=>new THREE.CylinderGeometry(r1,r2,h,s,1,open,a,b);

const steel=metal(0xb4bcc7,T.brushed(1),.3),gun=metal(0x6b7686,T.brushed(1.2),.42),blue=metal(0x3f86d8,T.brushed(1.2),.4),
 brass=metal(0xe2ad4c,T.brushed(1.2),.34),orange=metal(0xff8a1e,T.brushed(1.2),.4,{metalness:.55}),dark=metal(0x2c3138,T.cast(1),.7,{metalness:.4}),
 chrome=metal(0xdfe5ec,T.brushed(.6),.18),springM=metal(0xe9eef5,T.brushed(1),.25),inkM=metal(0x1c49c8,T.cast(1),.35,{metalness:.1}),white=new THREE.MeshBasicMaterial({color:0xffffff});
for(const m of[brass,orange,gun,blue,springM])m.emissive=new THREE.Color(m===blue||m===gun?0x1c8cff:0xff6a00),m.emissiveIntensity=0;
const mkShell=()=>{const m=dithered(metal(0x1f4fb8,T.cast(2),.28,{metalness:.35,bump:.25}),1);m.side=THREE.DoubleSide;return m};
const shellF=mkShell(),shellB=mkShell(),nozF=dithered(metal(0xdfe5ec,T.brushed(.6),.2),1),nozB=dithered(metal(0xdfe5ec,T.brushed(.6),.2),1);nozF.side=nozB.side=THREE.DoubleSide;

// bent bar on a cylinder: u0..u1 in slots, sloped bottom yb(u) and top yt(u), radii rI..rO
function bars(list){const P=[],N=[],U=[];
  const q=(a,b,c,d,uv,rad)=>{const n=new THREE.Vector3().subVectors(b,a).cross(new THREE.Vector3().subVectors(d,a)).normalize();[[a,0],[b,1],[c,2],[a,0],[c,2],[d,3]].forEach(([p,i])=>{P.push(p.x,p.y,p.z);if(rad){const l=Math.hypot(p.x,p.z)*rad;N.push(p.x/l,0,p.z/l)}else N.push(n.x,n.y,n.z);U.push(...uv[i])})};
  for(const[u0,u1,yb,yt,rI,rO]of list){const n=Math.max(1,Math.ceil((u1-u0)/.13));
    for(let k=0;k<n;k++){const a=u0+(u1-u0)*k/n,b=u0+(u1-u0)*(k+1)/n,v=(u,r,y)=>new THREE.Vector3(r*Math.sin(ang(u)),y,r*Math.cos(ang(u)));
      const c=[v(a,rO,yb(a)),v(b,rO,yb(b)),v(b,rO,yt(b)),v(a,rO,yt(a)),v(a,rI,yb(a)),v(b,rI,yb(b)),v(b,rI,yt(b)),v(a,rI,yt(a))],
        uv=[[a*.5,yb(a)],[b*.5,yb(b)],[b*.5,yt(b)],[a*.5,yt(a)]],w=[[0,0],[.2,0],[.2,.3],[0,.3]];
      q(c[0],c[1],c[2],c[3],uv,1);q(c[5],c[4],c[7],c[6],uv,-1);q(c[4],c[5],c[1],c[0],w);q(c[3],c[2],c[6],c[7],w);
      if(!k)q(c[4],c[0],c[3],c[7],w);if(k==n-1)q(c[1],c[5],c[6],c[2],w)}}
  const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(P,3));g.setAttribute('normal',new THREE.Float32BufferAttribute(N,3));g.setAttribute('uv',new THREE.Float32BufferAttribute(U,2));return g}
const K=c=>()=>c;

// fixed sleeve: ribs end in ramps; odd slots are closed at YS (shallow), even slots stay open (deep)
const sleeve=Gp(),ribs=[],shal=[];
for(let i=0;i<8;i++){ribs.push([i+.28,i+.72,u=>SL*(u-i),K(TOPY),.55,.71]);if(i%2)shal.push([i-.28,i+.28,u=>YS+SL*(u-i),K(TOPY),.55,.71])}
add(bars(ribs),gun,0,0,0,sleeve);add(bars(shal),blue,0,0,0,sleeve);
add(cyl(.72,.72,.22,48,true),gun,0,TOPY+.1,0,sleeve);add(new THREE.RingGeometry(.55,.72,48).rotateX(-PI/2),gun,0,TOPY+.21,0,sleeve);
// plunger: 8 slanted teeth, keyed so it only slides
const plung=Gp(),teeth=[];for(let i=0;i<8;i++)teeth.push([i-.26,i+.74,u=>SL*(u-i),K(1.1),.37,.535]);
add(bars(teeth),brass,0,0,0,plung);add(cyl(.535,.535,2.0,40),brass,0,2.05,0,plung);add(cyl(.5,.54,.12,40),chrome,0,3.08,0,plung);add(cyl(.3,.5,.08,40),chrome,0,3.17,0,plung);
// rotor: 4 fins with the same slope; one carries a white mark so the turn is visible
const rotor=Gp(),fins=[];for(let j=0;j<4;j++)fins.push([4+2*j-.26,4+2*j+.26,u=>-.95,u=>SL*(u-4-2*j),.34,.69]);
add(bars(fins),orange,0,0,0,rotor);add(bars([[3.93,4.07,K(-.8),K(-.18),.69,.7]]),white,0,0,0,rotor);
add(cyl(.355,.355,1.3,30),dark,0,-.3,0,rotor);add(cyl(.5,.5,.35,36),steel,0,-1.12,0,rotor);add(cyl(.34,.3,.35,30),steel,0,-1.45,0,rotor);
// refill
const refill=Gp();add(cyl(.2,.2,5.6,24),metal(0xe6e9ee,T.cast(1),.4,{metalness:.05}),0,-4.35,0,refill);add(cyl(.205,.205,4.1,24),inkM,0,-5.0,0,refill);
add(cyl(.33,.33,.14,24),steel,0,-7.0,0,refill);add(cyl(.15,.15,2.4,20),steel,0,-8.25,0,refill);add(cyl(.15,.06,.75,20),brass,0,-9.82,0,refill);add(new THREE.SphereGeometry(.07,14,10),chrome,0,-10.2,0,refill);
// spring: unit coil scaled to its real length
class Coil extends THREE.Curve{getPoint(t){const a=t*2*PI*9;return new THREE.Vector3(.3*Math.cos(a),-t,.3*Math.sin(a))}}
const spring=Gp(),coil=add(new THREE.TubeGeometry(new Coil(),260,.045,7),springM,0,0,0,spring);
// barrel halves, nozzle, clip
const barrel=Gp(),front=Gp(barrel),back=Gp(barrel);
for(const[g,s,n,a]of[[front,shellF,nozF,-PI/2],[back,shellB,nozB,PI/2]]){
  add(cyl(.86,.86,9.6,28,true,a,PI),s,0,-2.2,0,g);add(cyl(.77,.77,9.6,28,true,a,PI),s,0,-2.2,0,g);add(cyl(.89,.89,.3,28,true,a,PI),n,0,2.55,0,g);
  add(cyl(.89,.89,.22,28,true,a,PI),n,0,-6.9,0,g);add(cyl(.86,.26,2.1,28,true,a,PI),n,0,-8.02,0,g);add(cyl(.72,.2,2.1,28,true,a,PI),n,0,-8.02,0,g);
  for(let i=0;i<6;i++)add(cyl(.885,.885,.09,28,true,a,PI),n,0,-4.7-i*.32,0,g)}
add(new THREE.RingGeometry(.54,.87,40).rotateX(-PI/2),nozB,0,2.7,0,back);
const clip=Gp(back);clip.rotation.y=PI*.72;add(new THREE.BoxGeometry(.3,3.6,.08),nozB,0,.85,1.12,clip);add(new THREE.BoxGeometry(.3,.14,.4),nozB,0,2.55,.97,clip);add(new THREE.SphereGeometry(.14,12,8),nozB,0,-.8,1.05,clip);

// room: back wall + desk with a sheet of paper for the writing shot
const wall=add(new THREE.PlaneGeometry(80,50),metal(0x3a3f47,T.cast(9),.95,{metalness:0}),0,0,-7,scene);
const desk=Gp(scene);add(new THREE.BoxGeometry(60,.2,40),metal(0x4a3526,T.brushed(5),.75,{metalness:0}),0,-.12,0,desk);
add(new THREE.BoxGeometry(11,.03,15),metal(0xd9d6cc,T.cast(5),.95,{metalness:0,bump:.4}),.4,0,.5,desk).rotation.y=.12;
// the ink path is drawn only as far as the ball has travelled
const pathPt=s=>{const x=-3.6+7*s;return new THREE.Vector3(x+.42*Math.sin(s*52),.03,1.3+.62*Math.cos(s*52)*(1-.25*Math.sin(s*9))+.4*Math.sin(s*5))};
class Ink extends THREE.Curve{getPoint(s){return pathPt(s)}}
const inkG=new THREE.TubeGeometry(new Ink(),900,.05,5),ink=add(inkG,new THREE.MeshBasicMaterial({color:0x1236b0}),0,0,0,desk);ink.castShadow=false;

const ball=new THREE.IcosahedronGeometry(1,1),box=new THREE.BoxGeometry(1,1,1),bm=()=>new THREE.MeshBasicMaterial({depthWrite:false});
const sparks=swarm(pen,box,bm(),90),dust=swarm(scene,box,bm(),50),force=swarm(pen,ball,bm(),44);
const HOT=new THREE.Color(5,3.4,1.3),OR=new THREE.Color(2.2,.8,.1),CY=new THREE.Color(.35,1.1,2.2);

// ---------- clicks (original voice seconds) ----------
// a start, b fins leave the slots, c bottom, d..e slanted teeth turn the rotor, g release, r fin meets ramp, s over next slot, q seated
const fast=(t,x=1)=>({a:t,b:t+.09*x,c:t+.11*x,d:t+.11*x,e:t+.15*x,g:t+.2*x,r:t+.22*x,s:t+.27*x,q:t+.33*x});
const CL=[fast(.2,1.1),fast(.75,1.1),fast(2.72,1.5),fast(4.12,1.5),
 {a:8.3,b:10.7,c:11.75,d:12.55,e:14.0,g:15.35,r:15.75,s:17.2,q:18.05},{a:19.85,b:20.35,c:20.5,d:20.6,e:21.05,g:21.15,r:21.25,s:21.75,q:22.25},
 fast(27.15,1.6),fast(28.0,1.5),fast(34.3),fast(35.55),fast(37.38),fast(43.1)];
const li=(a,b,x)=>cl((x-a)/(b-a)),es=(a,b,x)=>{const u=li(a,b,x);return u*u*(3-2*u)};
const rest=k=>k%2?YS:YD;
function mech(v){let k=0;for(const c of CL){if(v<c.a)break;if(v>=c.q){k++;continue}
    const y0=rest(k),y1=rest(k+1);
    if(v<c.b){const y=y0*(1-es(c.a,c.b,v));return{u:k,y,p:y,k,ph:'press'}}
    if(v<c.d){const y=-.1*es(c.b,c.c,v);return{u:k,y,p:y,k,ph:'edge'}}
    if(v<c.g){const f=.48*es(c.d,c.e,v);return{u:k+f,y:-.1+SL*f,p:-.1,k,ph:v<c.e?'twist':'hold'}}
    if(v<c.r){const w=li(c.g,c.r,v);return{u:k+.48,y:-.1+SL*.48+.1*w,p:-.1+.56*w,k,ph:'release'}}
    if(v<c.s){const f=.48+.52*es(c.r,c.s,v);return{u:k+f,y:SL*f,p:.46+(.68-.46)*li(c.r,c.s,v),k,ph:'ramp'}}
    const w=li(c.s,c.q,v);return{u:k+1,y:SL+(y1-SL)*w*w,p:Math.max(SL+(y1-SL)*w*w,.68+(y1-.68)*w*w),k,ph:'rise'}}
  return{u:k,y:rest(k),p:rest(k),k,ph:'rest'}}
// contact moments that throw sparks: [time, height, colour strength]
const HITS=CL.flatMap(c=>[[c.d,0,.5],[c.q,1,1]]);

// ---------- camera: v, yaw, pitch, dist, target y, target x, pen lean (z), pen yaw ----------
const CK=[[0,-.15,.1,37,-1.7,-.9,-.42,-1.5],[3.4,.1,.06,36,-1.7,-.8,-.36,-.9],[5.2,.1,.06,35.5,-1.7,-.7,-.3,-.5],[7.0,0,.13,15,1.55,0,0,0],[10.9,.14,.1,14.4,1.55,0,0,0],[12.3,.1,-.08,10.6,.95,0,0,0],[14.5,-.1,-.05,10.4,.95,0,0,0],
 [16.6,.05,.1,11,1.05,0,0,0],[19.2,.25,.12,12,1.15,0,0,0],[19.9,.75,.08,12.2,1.2,0,0,0],[22.9,.85,.12,13.6,1.45,0,0,0],[24.0,.45,.12,20,1.7,0,0,0],[26.6,-.2,.08,19.4,1.7,0,0,0],[27.1,0,.1,14,1.5,0,0,0],[28.6,.1,.1,14,1.5,0,0,0],
 [28.75,.14,.1,38,.4,0,0,0],[32.3,-.12,.08,38,.4,0,0,0],[33,-.12,.08,38,.4,0,0,0]];
function camKey(v){let i=0;while(i<CK.length-2&&v>CK[i+1][0])i++;const a=CK[i],b=CK[i+1],u=es(a[0],b[0],v);return a.map((q,j)=>q+(b[j]-q)*u)}
const place=(c,yaw,pit,d,x,y,z)=>{c.position.set(x+d*Math.sin(yaw)*Math.cos(pit),y+d*Math.sin(pit),z+d*Math.cos(yaw)*Math.cos(pit));c.lookAt(x,y,z)};
const PIP={x:232,y:392,s:116};                         // round-the-tip window, screen pixels from the top left
let live=true;
window.seekTo=t=>{live=false;const v=t*A,m=mech(v),turn=es(12.5,12.9,v)*(1-es(14.1,14.6,v))+es(20.55,20.8,v)*(1-es(21.7,22,v));
  const ex1=es(23.35,24.1,v)*(1-es(26.55,27.05,v)),ex2=es(28.75,29.5,v),full=v>=28.75&&v<32.64,out=v>=38.0;
  const E2=full?ex2:0,E1=full?0:ex1;
  plung.position.set(0,m.p+1.9*E1+2.4*E2,0);sleeve.position.set(0,.2*E1+.9*E2,0);
  rotor.position.set(0,m.y-1.75*E1-1.7*E2,0);rotor.rotation.y=(m.u-4)*PI/4-(m.u>=4?0:0);
  refill.position.set(-3.3*E2,m.y-(E1?1.9*E1:0)+.3*E2,0);
  const s0=m.y-7.08,s1=-8.75,len=E2?(s0-s1)*(1-E2)+2.7*E2:s0-s1;spring.position.set(0,E2?s0*(1-E2)-3.0*E2:s0,0);coil.scale.set(1,len,1);
  barrel.position.set(3.3*E2,1.6*E2,0);
  // shells dissolve pixel by pixel
  let dF=1,dB=1;if(!full&&!out){dF=1-es(5.3,6.7,v);if(v>32.64)dF=0;if(v>36.7)dF=es(36.7,37.3,v);dB=1-.0*E1}
  const eB=full||out?1:1-es(23.3,23.8,v)*(1-es(26.7,27.1,v));
  shellF.userData.density.value=nozF.userData.density.value=dF;front.visible=dF>.01;shellB.userData.density.value=nozB.userData.density.value=eB;back.visible=eB>.01;
  front.traverse(o=>o.castShadow=dF>.99);
  // glow on whatever the voice is naming
  const pulse=.55+.45*Math.sin(t*9);
  brass.emissiveIntensity=.55*pulse*(es(8.3,8.7,v)*(1-es(10.4,10.9,v))+turn+es(24.8,25.1,v)*(1-es(25.5,25.8,v)));
  orange.emissiveIntensity=.12+.5*turn*pulse+.4*pulse*es(16.9,17.2,v)*(1-es(19,19.3,v));
  blue.emissiveIntensity=.6*pulse*(es(17.3,17.6,v)*(1-es(18.4,18.8,v))+es(25.6,25.9,v)*(1-es(26.4,26.7,v)));gun.emissiveIntensity=.35*pulse*es(25.6,25.9,v)*(1-es(26.4,26.7,v));
  springM.emissiveIntensity=.45*pulse*(es(9.6,10,v)*(1-es(10.9,11.3,v))+es(15.8,16,v)*(1-es(16.8,17.2,v))+es(21.8,22,v)*(1-es(22.8,23.1,v)));
  // particles
  let fl=0;const near=HITS.map(([h,q,s])=>[t-h/A,q,s]).filter(h=>h[0]>=0&&h[0]<.6).pop();
  if(near)fl=Math.exp(-near[0]*11)*near[2];
  const hu=m.u,big=v>5.3&&dF<.3&&!full&&!out;
  flash.intensity=big?fl*26+turn*9*pulse:0;flash.position.set(1.3*Math.sin(ang(hu)),m.y+.3,1.3*Math.cos(ang(hu)));
  sparks(i=>{if(!near||!big)return null;const L=.25+.3*rnd(i,1),g=near[0];if(g>L)return null;const j=i%4,a=ang(hu+2*j)+(rnd(i,2)-.5)*.5,ya=rnd(i,3)*2-.7,sp=(1.2+2.6*rnd(i,4))*near[2],r=.74+sp*g*.8;
    return{p:[r*Math.sin(a),m.y+ya*sp*g-1.5*g*g,r*Math.cos(a)],s:[.02,.02+.07*(1-g/L),.02],c:C.copy(HOT).multiplyScalar(1-g/L)}});
  // force beads: down with the finger, up with the spring
  const dn=(m.ph==='press'||m.ph==='edge')&&(v>8.3&&v<12.5||v>19.8&&v<20.6),up=['release','ramp','rise'].includes(m.ph)&&v>15&&v<23;
  force(i=>{if(!dn&&!up)return null;const q=(t*(dn?.9:1.5)+rnd(i,1))%1,a=ang(hu)+(rnd(i,2)-.5)*3,r=.98+.35*rnd(i,3),y=dn?3.4-q*3.2:-2.4+q*3;
    return{p:[r*Math.sin(a),y,r*Math.cos(a)],s:.026*Math.sin(q*PI)+.008,c:dn?CY:OR}});
  dust(i=>({p:[(rnd(i,1)-.5)*7+.3*Math.sin(t*.5+i),((rnd(i,2)*16+t*(.08+.12*rnd(i,3)))%16)-8,1.6+rnd(i,4)*2.5],s:.016+.014*rnd(i,5),c:C.setRGB(.8,.62,.42).multiplyScalar(.3+.6*Math.sin(t*1.3+i)**2)}));
  // framing
  desk.visible=out;wall.visible=!out;let st={};
  if(out){const w=cl((v-38.35)/(43.0-38.35)),s=w*.985,p=pathPt(s);inkG.setDrawRange(0,Math.floor(900*s)*30);
    const lift=(1-es(38.0,38.35,v))*1.2+es(43.0,43.2,v)*1.0;
    const lean=new THREE.Euler(-.45,0,-.5,'XYZ'),tip=new THREE.Vector3(0,YS-10.27,0).applyEuler(lean);
    pen.rotation.copy(lean);pen.position.set(p.x-tip.x,p.y+.02+lift-tip.y,p.z-tip.z);
    const z=es(38,41.2,v),z2=es(41.0,43.7,v);place(cam,-.3+.35*z,.72-.08*z,23+4*z+6*z2,p.x*.6+.4+.8*z2,1.6+.8*z+1.0*z2,.2);
    key.position.set(-6,14,9);key.target.position.set(0,1,0);key.intensity=950}
  else{let k;if(v<32.64)k=camKey(v);else{const u=es(32.64,36.6,v),x=es(36.6,37.6,v);k=[0,-.25+.5*u,.08,33-3*u+6*x,-2.0-.1*x,-.35,-.14-.2*x,0]}
    pen.position.set(0,0,0);pen.rotation.set(0,k[7],k[6]);place(cam,k[1],k[2],k[3],k[5],k[4],0);
    key.position.set(-6,7+k[4],12);key.target.position.set(0,k[4]*.6,0);key.intensity=520+(k[3]>20?260:0)}
  scene.updateMatrixWorld();cam.updateMatrixWorld();
  // main view, then the tip window drawn into the same low-res target
  post.uniforms.nf.value.set(2,80);post.uniforms.ink.value=.05;
  const pip=(v>=1.95&&v<5.25)||(v>=8.3&&v<22.95)||(v>=27.05&&v<28.7)||(v>=32.8&&v<37.95);
  R.setRenderTarget(RT);RT.scissorTest=false;RT.viewport.set(0,0,W,H);R.render(scene,cam);
  if(pip){const tp=pen.localToWorld(new THREE.Vector3(0,-8.55,0));place(cam2,.25,.05,7.6,tp.x,tp.y,tp.z);cam2.up.set(-Math.sin(pen.rotation.z),Math.cos(pen.rotation.z),0);cam2.lookAt(tp);
    const f=front.visible,d0=[shellF.userData.density.value,nozF.userData.density.value];if(v>5.25){front.visible=false}
    RT.scissorTest=true;RT.scissor.set(PIP.x,H-PIP.y-PIP.s,PIP.s,PIP.s);RT.viewport.set(PIP.x,H-PIP.y-PIP.s,PIP.s,PIP.s);R.setRenderTarget(RT);R.render(scene,cam2);
    front.visible=f;RT.scissorTest=false;RT.viewport.set(0,0,W,H)}
  R.setRenderTarget(null);R.render(pScene,pCam);
  const pr=(x,y,z,g=pen)=>{const q=g.localToWorld(new THREE.Vector3(x,y,z)).project(cam);return[(q.x+1)/2*W,(1-q.y)/2*H]};
  const at=(u,r,y)=>pr(r*Math.sin(ang(u)),y,r*Math.cos(ang(u)));
  return{t,v,cl:t===0?CL:undefined,...m,pip:pip?PIP:null,turn,pts:{button:pr(0,3.2,0,plung),teeth:pr(.3,.35,.5,plung),fin:at(m.u,.7,m.y-.4),shallow:at(5,.71,.86),deep:at(m.u>=5?6:4,.71,1.75),ramp:at(m.k+.5,.71,.5),
    sleeve:pr(-.5,1.4,.5,sleeve),rotor:pr(.5,-.6,.4,rotor),spring:pr(0,-len*.5,.3,spring),refill:pr(0,-4.6,.2,refill),barrel:pr(0,-2,.86,barrel),plunger2:pr(.4,1.2,.4,plung),plunger:pr(-.35,2.85,.4,plung)}}};
window.getMeta=()=>({width:W,height:H,duration:DUR,fps:FPS,bpm:120});
(function loop(n){if(!live)return;const t=(n||0)/1000%DUR;seekTo(t);live=true;requestAnimationFrame(loop)})(0);
