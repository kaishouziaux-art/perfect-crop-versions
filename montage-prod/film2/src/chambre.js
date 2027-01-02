// Extrait 5 s (5.70 → 10.86) : un seul mouvement de caméra dans une chambre de beatmaker. Rien n'avance par à-coups : courbes lisses + ressorts.
import {T,BT,cl,lp,ss,out,inn,rng,rendeur} from './moteur.js';
import {GLTFLoader} from '../vendor/jsm/loaders/GLTFLoader.js';
import {EXRLoader} from '../vendor/jsm/loaders/EXRLoader.js';
import {MeshoptDecoder} from '../vendor/jsm/libs/meshopt_decoder.module.js';
import {RoundedBoxGeometry as RB} from '../vendor/jsm/geometries/RoundedBoxGeometry.js';
const PI=Math.PI,Q=new URLSearchParams(location.search),W=+(Q.get('w')||540),H=Math.round(W*16/9),cv=document.querySelector('canvas');cv.width=W;cv.height=H;
const PL=await(await fetch('../plan.json')).json(),amp=t=>{const i=t*60,a=Math.floor(i),A=PL.amp;return cl(lp(A[a]||0,A[a+1]||0,i-a)*1.15-.08)};
// --- temps forts
const tE=6.38,tM=7.44,tV=8.08,tL=8.66,tD=8.9259,tY=tD+1.38*BT,tR=tD+2*BT,tP=tD+3.5*BT;export const TT={tE,tM,tV,tL,tD,tY,tR,tP};
const KICK=[0,3],BUL=[6.9,7.03,7.16];
// --- courbes : Hermite (vitesse continue), ressort amorti
const sp=(t,K)=>{const n=K.length;if(t<=K[0][0])return K[0][1];if(t>=K[n-1][0])return K[n-1][1];let i=0;while(t>K[i+1][0])i++;const m=j=>{if(j<=0||j>=n-1||K[j][2]===0)return 0;const a=K[j-1],b=K[j],c=K[j+1],d0=(b[1]-a[1])/(b[0]-a[0]),d1=(c[1]-b[1])/(c[0]-b[0]);return d0*d1<=0?0:2*d0*d1/(d0+d1)};const[a,b]=[K[i],K[i+1]],h=b[0]-a[0],u=(t-a[0])/h,u2=u*u,u3=u2*u;return(2*u3-3*u2+1)*a[1]+(u3-2*u2+u)*h*m(i)+(-2*u3+3*u2)*b[1]+(u3-u2)*h*m(i+1)};
const osc=(t,t0,f=3,d=5)=>t<t0?0:Math.exp(-(t-t0)*d)*Math.sin((t-t0)*f*6.283),choc=(t,t0,d=8)=>t<t0?0:Math.exp(-(t-t0)*d);
const vent=(t,k)=>.6*Math.sin(t*2.3+k*1.7)+.3*Math.sin(t*4.1+k*2.9)+.15*Math.sin(t*7.7+k*.6);
const V=(x,y,z)=>new T.Vector3(x,y,z),pos=(o,x,y,z,a=0,b=0,c=0)=>{o.position.set(x,y,z);o.rotation.set(a,b,c);return o};
// --- chargement
const im=s=>new Promise((k,e)=>{const i=new Image;i.onload=()=>k(i);i.onerror=e;i.src='../assets/'+s});
const [iB,iZ,iM,iP,iBar,iPlug]=await Promise.all(['bronze_b.png','bronze_z.png','bronze_m.png','playlist.png','fl_barre.jpg','plugin.jpg'].map(im));
{const f=new FontFace('vt2','url(../assets/vt323-latin-400-normal.ttf)');await f.load();document.fonts.add(f)}
{const f=new FontFace('hg','url(../assets/hanken-grotesk-latin-800-normal.woff2)');await f.load();document.fonts.add(f)}
const gl=new GLTFLoader;gl.setMeshoptDecoder(MeshoptDecoder);const glb=async n=>{const s=(await gl.loadAsync(`../assets/3d/${n}.glb`)).scene;s.traverse(m=>{if(m.isMesh){m.castShadow=m.receiveShadow=true}});return s};
const [gLampe,gPlante,gPot,gLivres,gVase,gMur,gBois,gCuir,gEtag]=await Promise.all(['light.pendant-industrial','plant.floor-tall','plant.table','decor.books','decor.vase-brass','wall.plaster-clay','floor.walnut','fabric.leather','shelf.steel-modern'].map(glb));
const mat1=(g,rx,ry,c)=>{let r;g.traverse(m=>{if(m.isMesh)r=r||m.material});r=r.clone();for(const k of['map','normalMap','roughnessMap','metalnessMap','aoMap'])if(r[k]){r[k]=r[k].clone();r[k].wrapS=r[k].wrapT=T.RepeatWrapping;r[k].repeat.set(rx,ry);r[k].anisotropy=8}if(c)r.color.set(c);r.side=T.FrontSide;return r};
const Rd=rendeur(cv,W,H,+(Q.get('n')||8),.8);
const pm=new T.PMREMGenerator(Rd.r),exr=await new EXRLoader().loadAsync('../assets/3d/apartment.exr');exr.mapping=T.EquirectangularReflectionMapping;const env=pm.fromEquirectangular(exr).texture;
const std=(c,r=.5,m=0,o={})=>new T.MeshStandardMaterial({color:c,roughness:r,metalness:m,...o});
const mesh=(g,m,o)=>{const x=new T.Mesh(g,m);x.castShadow=x.receiveShadow=true;o?.add(x);return x};
const can=(w,h,f)=>{const c=document.createElement('canvas');c.width=w;c.height=h;f(c.getContext('2d'),w,h);const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;t.anisotropy=8;return t};

// --- le buste, en volume fermé, yeux mobiles
const YE=[[100/370,185/588,23/370,12/588],[203/370,185/588,25/370,12/588]];
function buste(HH=3,nx=110,ny=176){const g=new T.Group(),w=880,h=1400,WW=HH*w/h;const c=document.createElement('canvas');c.width=w;c.height=h;const x=c.getContext('2d',{willReadFrequently:true});
 x.drawImage(iB,0,0);const al=x.getImageData(0,0,w,h);for(const[a,b,ra,rb]of YE){for(let j=-80;j<80;j++)for(let i=-80;i<80;i++){const X=Math.round(a*w+i),Y=Math.round(b*h+j),k=(Y*w+X)*4,q=(i/(ra*w*1.05))**2+(j/(rb*h*1.05))**2;if(q<1&&al.data[k]+al.data[k+1]+al.data[k+2]<95)al.data[k+3]=0}}for(let j=Math.round(h*.47);j<h*.55;j++)for(let i=Math.round(w*.2);i<w*.66;i++){const k=(j*w+i)*4,d=al.data;if(d[k]>150&&d[k+2]>110){const f=.62+.12*Math.sin(i*.05);const g=(d[k]+d[k+1]+d[k+2])/3*f*1.12;d[k]=g;d[k+1]=g*.97;d[k+2]=g*.9}}x.putImageData(al,0,0);const tB=new T.CanvasTexture(c);tB.colorSpace=T.SRGBColorSpace;tB.anisotropy=8;
 const c2=document.createElement('canvas');c2.width=220;c2.height=350;const y=c2.getContext('2d',{willReadFrequently:true});y.filter='blur(1.6px)';y.drawImage(iZ,0,0,220,350);const dz=y.getImageData(0,0,220,350).data.slice();y.clearRect(0,0,220,350);y.filter='blur(6px)';y.drawImage(iB,0,0,220,350);const da=y.getImageData(0,0,220,350).data;
 const mk=(sg)=>{const geo=new T.PlaneGeometry(WW,HH,nx,ny),p=geo.attributes.position,u=geo.attributes.uv;for(let i=0;i<p.count;i++){const X=Math.min(219,Math.round(u.getX(i)*219)),Y=Math.min(349,Math.round((1-u.getY(i))*349)),k=(Y*220+X)*4,e=cl((da[k+3]/255-.42)/.56);p.setZ(i,sg*dz[k]/255*WW*.42*Math.sqrt(e))}geo.computeVertexNormals();return geo};
 const mB=new T.MeshStandardMaterial({map:tB,bumpMap:tB,bumpScale:2.2,metalness:.45,roughness:.44,alphaTest:.5,color:0xffffff});mB.color.setRGB(1.45,1.38,1.3);const av=mk(1),f=mesh(av,mB,g);
 const mD=std(0x2c3a31,.5,.6,{alphaMap:null,side:T.BackSide,map:tB,alphaTest:.5});mD.color.setRGB(.9,.95,.85);mesh(mk(-.9),mD,g);
 const tM2=new T.Texture(iM);tM2.colorSpace=T.SRGBColorSpace;tM2.needsUpdate=true;const ji=[],ix=av.index.array,uv=av.attributes.uv;for(let i=0;i<ix.length;i+=3){const v=uv.getY(ix[i]);if(v>.38&&v<.56)ji.push(ix[i],ix[i+1],ix[i+2])}const gj=av.clone();gj.setIndex(ji);const mJ=mB.clone();mJ.map=tM2;mJ.bumpMap=tM2;const jaw=mesh(gj,mJ,g);jaw.position.z=.02;
 const iris=can(256,256,(q)=>{q.fillStyle='#f3ead9';q.fillRect(0,0,256,256);const G=q.createRadialGradient(128,128,4,128,128,34);G.addColorStop(0,'#1a0d05');G.addColorStop(.45,'#1a0d05');G.addColorStop(.5,'#7a4a1f');G.addColorStop(.9,'#4b2a10');G.addColorStop(1,'#22120a');q.fillStyle=G;q.beginPath();q.ellipse(128,128,17,34,0,0,7);q.fill()});
 const ye=YE.map(([a,b])=>{const s=mesh(new T.SphereGeometry(.125,32,24),std(0xffffff,.12,0,{map:iris}));s.geometry.rotateY(-PI/2);const X=Math.round(a*219),Y=Math.round(b*349);const z=dz[(Y*220+X)*4]/255*WW*.42;s.userData.p=[(a-.5)*WW,(.5-b)*HH,z-.1];g.add(s);return s});
 // casque autour du cou
 const q=new T.Group(),nr=std(0x17171a,.45,.1),ch=std(0x3a3a3d,.3,.8),cu=mat1(gCuir,1,1,0x8a5a3a);const arc=mesh(new T.TorusGeometry(.74,.055,14,60,PI*1.16),nr,q);arc.rotation.set(PI/2+.25,0,-PI*.08+PI);for(const i of[-1,1]){const k=new T.Group();const a=mesh(new T.CylinderGeometry(.3,.33,.16,40),nr,k),b=mesh(new T.TorusGeometry(.24,.085,16,40),cu,k);b.rotation.x=PI/2;b.position.y=-.1;const d=mesh(new T.CylinderGeometry(.17,.17,.17,36),ch,k);d.position.y=.01;k.rotation.set(1.15,0,-i*.42);k.position.set(i*.52,-.2,.72);q.add(k)}q.position.set(.02,-.62,.1);g.add(q);
 g.userData={jaw,ye,q,HH};g.userData.pose=(a,ex,ey,pop=0)=>{jaw.position.y=-a*.2;jaw.rotation.x=a*.05;ye.forEach((s,i)=>{const p=s.userData.p;s.position.set(p[0]+(i?1:-1)*pop*.02,p[1],p[2]+pop*.17);s.scale.setScalar(1+pop*.5);s.rotation.set(-ey,ex*.5,0)})};return g}
// --- jack + câble
function jack(){const g=new T.Group(),c=std(0xd9dce0,.16,1),n=std(0x141416,.35,.3),o=std(0xc98d2e,.22,1);const L=(pts,m)=>{const x=mesh(new T.LatheGeometry(pts.map(p=>new T.Vector2(...p)),40),m,g);x.material.side=T.DoubleSide;x.rotation.z=-PI/2;return x};
 L([[0,0],[.05,.03],[.095,.1],[.1,.16],[.065,.22],[.1,.28],[.1,.34]],o);L([[.1,.34],[.085,.35],[.085,.37],[.1,.38]],n);L([[.1,.38],[.1,.52]],o);L([[.1,.52],[.085,.53],[.085,.55],[.1,.56]],n);L([[.1,.56],[.1,1.0],[.2,1.0],[.22,1.03],[.22,1.14],[.2,1.17]],o);L([[.2,1.17],[.215,1.2],[.215,1.72],[.19,1.78],[.1,1.84],[.09,2.15],[.06,2.2]],n);for(let i=0;i<5;i++){const r=mesh(new T.TorusGeometry(.098-.004*i,.014,8,28),n,g);r.rotation.y=PI/2;r.position.x=1.9+i*.06}g.userData.queue=V(2.15,0,0);return g}
function cable(mat,n=130,rs=12,r=.07){const g=new T.BufferGeometry,P=new Float32Array((n+1)*(rs+1)*3),N=P.slice(),I=[];for(let i=0;i<n;i++)for(let j=0;j<rs;j++){const a=i*(rs+1)+j,b=a+rs+1;I.push(a,b,a+1,b,b+1,a+1)}g.setIndex(I);g.setAttribute('position',new T.BufferAttribute(P,3));g.setAttribute('normal',new T.BufferAttribute(N,3));const m=mesh(g,mat);m.frustumCulled=false;
 m.userData.trace=(pts,bosse)=>{const c=new T.CatmullRomCurve3(pts,false,'centripetal'),f=c.computeFrenetFrames(n,false);let k=0;for(let i=0;i<=n;i++){const u=i/n,p=c.getPointAt(u),R=r*(1+bosse(u));for(let j=0;j<=rs;j++){const a=j/rs*2*PI,s=Math.sin(a),d=-Math.cos(a),x=f.normals[i].x*d+f.binormals[i].x*s,y=f.normals[i].y*d+f.binormals[i].y*s,z=f.normals[i].z*d+f.binormals[i].z*s;P[k]=p.x+x*R;N[k++]=x;P[k]=p.y+y*R;N[k++]=y;P[k]=p.z+z*R;N[k++]=z}}g.attributes.position.needsUpdate=g.attributes.normal.needsUpdate=true};return m}
// --- enceinte
function enceinte(){const g=new T.Group(),w=1.5,h=2.35;mesh(new RB(w,h,1.25,5,.08),std(0x1b1b1d,.55,.05),g);const fc=mesh(new RB(w*.9,h*.94,.06,4,.03),std(0x28282b,.38,.1),g);fc.position.z=.63;const cone=new T.Group();g.add(cone);const lt=(p,m,o)=>{const x=mesh(new T.LatheGeometry(p.map(a=>new T.Vector2(...a)),56),m,o);x.material.side=T.DoubleSide;x.rotation.x=PI/2;return x};
 const an=lt([[.5,.0],[.63,.0],[.64,.03],[.63,.06],[.52,.07]],std(0x8d9094,.3,1),g);an.position.set(0,-.38,.66);lt([[.13,-.24],[.25,-.18],[.42,-.05]],std(0xe2d9c6,.75),cone);lt([[.42,-.05],[.45,.02],[.49,.03],[.52,-.01]],std(0x0e0e0f,.6),cone);const dm=mesh(new T.SphereGeometry(.17,30,16,0,7,0,1.3),std(0x1a1a1c,.3,.1),cone);dm.rotation.x=PI/2;dm.position.z=-.27;cone.position.set(0,-.38,.69);
 const tw=lt([[.05,-.08],[.16,-.06],[.27,.02],[.3,.02]],std(0x131315,.35),g);tw.position.set(0,.62,.67);const td=mesh(new T.SphereGeometry(.1,24,14,0,7,0,1.5),std(0xb9bcc2,.25,1),g);td.rotation.x=PI/2;td.position.set(0,.62,.61);const le=mesh(new T.CircleGeometry(.025,16),new T.MeshBasicMaterial({color:0x9dffb0}),g);le.position.set(.52,-1,.67);g.userData.pulse=a=>{cone.position.z=.69+a*.13;g.scale.set(1+a*.025,1+a*.035,1+a*.025)};return g}
// --- écran : son FL Studio
const bloc=(x,X,Y,w,h)=>{const k=h/517,l=281*k;for(let i=0;X+i*l<X+w;i++)x.drawImage(iP,0,0,281,517,X+i*l,Y,l+1,h)};
const ecT=can(1680,1050,(x,w,h)=>{x.fillStyle='#20262a';x.fillRect(0,0,w,h);x.drawImage(iBar,0,0,w,w*100/1565);x.fillStyle='#14181a';x.fillRect(0,107,w,30);x.fillStyle='#98a6a8';x.font='20px hg';for(let i=0;i<4;i++)x.fillText(String(i*4+1),90+i*496,129);x.save();x.beginPath();x.rect(80,138,w-80,h-138);x.clip();bloc(x,80,138,w-80,h-138);x.restore();x.fillStyle='#2b3236';x.fillRect(0,138,78,h-138);x.fillStyle='#8fa0a3';for(let i=0;i<7;i++){x.beginPath();x.arc(54,230+i*130,7,0,7);x.fill();x.fillRect(12,168+i*130,40,5)}});
// --- décor
const s=new T.Scene();s.background=new T.Color(0x0b0a09);s.environment=env;s.environmentIntensity=.42;const cam=new T.PerspectiveCamera(45,W/H,.05,160);s.add(cam);
const SW=4.7,SH=SW*1050/1680,SY=4.45,SZ=-1.9; // écran
const ch=new T.Group();s.add(ch);const mu=mat1(gMur,3,3,0x7d8a8c),muX=(w,h,x,y)=>{const m=mesh(new T.PlaneGeometry(w,h),mu,ch);const u=m.geometry.attributes.uv;for(let i=0;i<u.count;i++)u.setXY(i,(x+(u.getX(i)-.5)*w)/8,(y+(u.getY(i)-.5)*h)/8);m.position.set(x,y,-3.2);return m};
{const a=SW/2-.15,b=SH/2-.15;muX(12,24,-6-a,0);muX(12,24,6+a,0);muX(a*2,12,0,SY+b+6);muX(a*2,14,0,SY-b-7)}
const bu=mesh(new RB(12,.28,5.6,4,.06),mat1(gBois,3,1.4,0xa98a70),ch);bu.position.set(0,-.14,0);const sol=mesh(new T.PlaneGeometry(40,40),std(0x2a211c,.8),ch);pos(sol,0,-4.5,0,-PI/2);
const EN=[-1,1].map(i=>{const e=enceinte();pos(e,i*1.95,1.19,-1.15,0,-i*.3);ch.add(e);return e});
const mo=new T.Group();ch.add(mo);mo.position.set(0,SY,SZ);const cadre=new T.Shape();{const a=SW/2+.1,b=SH/2+.1;cadre.moveTo(-a,-b);cadre.lineTo(a,-b);cadre.lineTo(a,b);cadre.lineTo(-a,b);const h=new T.Path();h.moveTo(-SW/2,-SH/2);h.lineTo(-SW/2,SH/2);h.lineTo(SW/2,SH/2);h.lineTo(SW/2,-SH/2);cadre.holes.push(h)}mesh(new T.ExtrudeGeometry(cadre,{depth:.16,bevelSize:.03,bevelThickness:.03,bevelSegments:3}),std(0x121214,.35,.2),mo).position.z=-.06;
const ec=new T.Mesh(new T.PlaneGeometry(SW,SH),new T.MeshBasicMaterial({map:ecT,color:0xe8e8e8}));mo.add(ec);const pied=mesh(new RB(.5,2.4,.18,3,.05),std(0x17171a,.4,.5),ch);pied.position.set(0,1.9,-2.15);
const tete=new T.Mesh(new T.PlaneGeometry(.022,SH*.86),new T.MeshBasicMaterial({color:0xfff1d6}));tete.position.z=.02;tete.position.y=-SH*.06;mo.add(tete);const lE=new T.PointLight(0x8fe3dc,14,9,1.8);lE.position.set(0,SY,-.9);s.add(lE);
const fe=new T.Mesh(new T.PlaneGeometry(SW,SH),new T.MeshBasicMaterial({transparent:true,map:can(1100,690,(x,w,h)=>{const R=rng(5);x.strokeStyle='rgba(225,255,250,.75)';for(let i=0;i<17;i++){let a=i/17*6.28+R()*.3,X=560,Y=330;x.lineWidth=1+R()*3.2;x.beginPath();x.moveTo(X,Y);for(let j=0;j<7;j++){a+=(R()-.5)*.5;const l=30+R()*95;X+=Math.cos(a)*l;Y+=Math.sin(a)*l;x.lineTo(X,Y)}x.stroke()}x.lineWidth=1.3;for(const r of[38,85,150]){x.beginPath();for(let a=0;a<6.4;a+=.37)x.lineTo(560+Math.cos(a)*r*(1+R()*.3),330+Math.sin(a)*r*(1+R()*.3));x.stroke()}x.fillStyle='#050606';x.beginPath();for(let a=0;a<6.3;a+=.5)x.lineTo(560+Math.cos(a)*30*(.6+R()*.8),330+Math.sin(a)*30*(.6+R()*.8));x.fill()})}));fe.position.z=.012;mo.add(fe);
const clone=(g,k)=>{const o=new T.Group(),c=g.clone();c.scale.setScalar(k);o.add(c);return o};
const pl1=clone(gPlante,3.4);pos(pl1,-3.6,-1.6,-2.2);ch.add(pl1);
// objets qui s'envolent : [objet, x,y,z, hauteur, rotation]
const OB=[];const ob=(o,x,y,z,h,k,a=0)=>{o.userData.o=[x,y,z,h,k,a];ch.add(o);OB.push(o);return o};
ob(clone(gPot,3.3),1.95,.01,.9,1.9,.5,.5);ob(clone(gLivres,2.4),-1.75,.01,.7,1.5,-.4,.35);ob(clone(gVase,2.3),-1.45,.01,1.55,2.6,.8);
{const g=new T.Group();mesh(new RB(1.15,.72,.14,4,.05),std(0x2a2724,.4,.05),g);const et=mesh(new T.PlaneGeometry(1,.44),std(0xffffff,.7,0,{map:can(500,220,(x,w,h)=>{x.fillStyle='#efe3c8';x.fillRect(0,0,w,h);x.fillStyle='#c8452c';x.fillRect(0,150,w,16);x.fillStyle='#e39a3b';x.fillRect(0,170,w,16);x.fillStyle='#222';x.font='700 44px hg';x.fillText('drums vol. 7',22,58);x.fillStyle='#15120f';x.beginPath();x.roundRect(110,84,280,58,29);x.fill();x.fillStyle='#efe3c8';for(const i of[155,345]){x.beginPath();x.arc(i,113,20,0,7);x.fill()}})}),g);et.position.set(0,.05,.075);const o=new T.Group();g.rotation.x=-PI/2;g.position.y=.08;o.add(g);ob(o,.95,0,1.75,2.3,1.1,-.35)}
{const g=new T.Group(),c=std(0xd9d2c4,.35);const l=mesh(new T.LatheGeometry([[0,0],[.26,0],[.29,.04],[.29,.62],[.26,.62],[.25,.06],[0,.06]].map(p=>new T.Vector2(...p)),40),c,g);c.side=T.DoubleSide;const a=mesh(new T.TorusGeometry(.17,.045,12,28,PI),c,g);pos(a,.28,.32,0,0,0,-PI/2);const k=mesh(new T.CircleGeometry(.25,30),std(0x1c0d06,.08),g);pos(k,0,.5,0,-PI/2);ob(g,-2.2,.01,1.5,2.0,-.7,.4)}
// clavier maître, touches qui s'enfoncent
const KB=new T.Group(),TO=[];{mesh(new RB(3.5,.2,1.15,4,.05),std(0x202023,.45,.1),KB).position.y=.1;const wm=std(0xa9a397,.3),bm=std(0x121214,.3);for(let i=0;i<15;i++){const k=mesh(new RB(.212,.12,.66,2,.02),wm,KB);k.position.set(-1.54+i*.22,.23,.2);TO.push(k)}for(let i=0;i<14;i++)if(![2,6,9,13].includes(i)){const k=mesh(new RB(.12,.13,.4,2,.02),bm,KB);k.position.set(-1.43+i*.22,.31,.08)}for(let i=0;i<8;i++){const k=mesh(new T.CylinderGeometry(.055,.065,.1,18),std(0x3a3a3e,.4,.4),KB);k.position.set(-1.35+i*.27,.25,-.36)}}ob(KB,0,0,1.95,1.0,.22);
const la=new T.Group();{const c=clone(gLampe,3.0);la.add(c);s.add(la)}{const b=new T.Box3().setFromObject(la);la.userData.b=[b.min.toArray(),b.max.toArray()]}window.infoLampe=la.userData.b;
// --- l'intérieur de FL
const fl=new T.Group();s.add(fl);const pT=can(1124,1034,(x,w,h)=>{x.drawImage(iP,0,0,w,h)});pT.wrapS=pT.wrapT=T.RepeatWrapping;pT.repeat.set(1,7);
const noir=std(0x6f7a7b,.35,.2,{map:pT,emissive:0xffffff,emissiveMap:pT,emissiveIntensity:.5});const rt=(w,l,y,r)=>{const m=new T.Mesh(new T.PlaneGeometry(w,l),noir);pos(m,0,y,-3.3-l/2,-PI/2+r);m.receiveShadow=true;fl.add(m);return m};rt(18,120,1.2,0);rt(18,120,11,PI);for(const i of[-1,1]){const m=new T.Mesh(new T.PlaneGeometry(120,10),noir);pos(m,i*7,6,-63.3,0,-i*PI/2);fl.add(m)}
const R=rng(11),BL=[];const cM=[0x8ff0dc,0xe9e4d8,0x5fb7b0,0xd9733a];for(let i=0;i<64;i++){const l=.8+R()*3.2,m=mesh(new RB(.55+R()*.7,.5,l,3,.08),std(cM[i%4],.3,.05,{emissive:cM[i%4],emissiveIntensity:.25}),fl);const sd=i%2?1:-1;m.userData={x:sd*(2.5+R()*3.4),y:1.5,z:-5-i*.85-R()*2,b:i%4*.5,h:.5+R()*2.6,i};m.castShadow=false;BL.push(m)}const lF=new T.PointLight(0xfff0dd,18,30,1.5);fl.add(lF);
// éclats de l'écran
const EC=[];{const m=std(0x9fd9d3,.08,.6,{side:T.DoubleSide,emissive:0x2f6f6a,emissiveIntensity:.6});for(let i=0;i<90;i++){const g=new T.BufferGeometry,a=.07+R()*.24;g.setAttribute('position',new T.Float32BufferAttribute([0,a,0,-a*(.4+R()),-a*R(),0,a*(.3+R()),-a*.6,0],3));g.computeVertexNormals();const k=mesh(g,m,s);const X=(R()-.5)*SW,Y=(R()-.5)*SH;k.userData={p:[X,SY+Y,SZ+.1],v:[X*(1+R()*1.6),Y*1.6+1.5+R()*2.5,1+R()*9],r:[R()*14-7,R()*14-7,R()*14-7]};EC.push(k)}}
// --- acteurs
const B=buste();const Bg=new T.Group();B.position.y=1.5;Bg.add(B);s.add(Bg);const J=jack();s.add(J);const noirC=std(0x1d1c1e,.42,.05);const C=cable(noirC);s.add(C);
// lumières
const k=new T.SpotLight(0xffe0bd,210,0,.8,.6,1.9);k.castShadow=true;k.shadow.mapSize.set(2048,2048);k.shadow.bias=-.0006;k.shadow.normalBias=.03;k.shadow.radius=5;k.shadow.camera.near=.6;k.shadow.camera.far=30;s.add(k,k.target);
const rim=new T.SpotLight(0xffa468,90,0,.9,.8,1.8);rim.position.set(-4.5,4,-2.4);rim.target.position.set(0,1.8,0);s.add(rim,rim.target);const doux=new T.DirectionalLight(0xbfd4ff,.55);doux.position.set(4,3,6);s.add(doux);

// --- sous-titres : une police, en minuscules, accrochés à l'objectif (donc flous quand ils bougent)
const ST=new T.Group();s.add(ST);const FS=170;const mots=[];const mesure=document.createElement('canvas').getContext('2d');
function motT(txt){mesure.font=`${FS}px hg`;mesure.letterSpacing='-7px';const w=Math.ceil(mesure.measureText(txt).width)+60,h=Math.round(FS*1.5);const t=can(w,h,x=>{x.font=`${FS}px hg`;x.letterSpacing='-7px';x.textBaseline='alphabetic';x.fillStyle='#fffaf0';x.shadowColor='rgba(0,0,0,.8)';x.shadowBlur=30;x.shadowOffsetY=3;x.fillText(txt,30,h*.7);x.shadowColor='rgba(0,0,0,.95)';x.fillText(txt,30,h*.7);x.shadowBlur=9;x.fillText(txt,30,h*.7);x.fillText(txt,30,h*.7)});const m=new T.Mesh(new T.PlaneGeometry(w/FS,h/FS),new T.MeshBasicMaterial({map:t,transparent:true,depthTest:false,depthWrite:false,fog:false}));m.renderOrder=200;m.userData.w=(w-60)/FS-.03;return m}
// groupe : ligne de morceaux [texte, début], corps, x,y en fraction d'écran
function ligne(ms,fs,y,fin,o={}){const L=ms.map(([t,a])=>{const m=motT(t);ST.add(m);return{m,a}});const es=o.lettres?-.015:.24,tot=L.reduce((a,q)=>a+q.m.userData.w+es,-es);let x=-tot/2;for(const q of L){q.x=x+q.m.userData.w/2;x+=q.m.userData.w+es}mots.push({L,fs:Math.min(fs,.455/tot),y,fin,o});}
const lettres=(s,a,d)=>[...s].map((c,i)=>[c,a+i*d]);
ligne([['on',5.72],['a',5.85],['envie',5.95],['que',6.13],['ça',6.24]],.072,-.30,6.37,{sort:'choc'});
ligne([['enc*le',6.34]],.15,-.30,6.74,{entre:'choc'});
ligne([['les',6.73],['oreilles',6.88]],.098,-.30,7.24,{bosse:1});
ligne([['que',7.2],['ce',7.26],['soit',7.3]],.072,-.30,7.43);
ligne(lettres('magique',7.42,.022),.125,-.30,8.07,{lettres:1,flotte:1});
ligne([['vraiment',8.07]],.078,-.30,8.27,{sec:1});
ligne([['on',8.25],['veut',8.3],['que',8.36],['ça',8.47],['aille',8.54]],.072,-.30,8.66,{sort:'zoom'});
const LO=[0,1,2,3].map(i=>{const m=motT('loin');s.add(m);m.renderOrder=150-i;return m});
function sousTitres(t,foc){const hh=2*Math.tan(cam.fov*PI/360)*foc;ST.quaternion.copy(cam.quaternion);ST.position.copy(cam.position).add(V(0,0,-foc).applyQuaternion(cam.quaternion));ST.scale.setScalar(hh);for(const g of mots){const{L,fs,y,fin,o}=g;L.forEach((q,i)=>{const m=q.m,d=t-q.a,e=t-fin;m.visible=d>-.02&&e<.09;if(!m.visible)return;let X=q.x*fs,Y=y,S=fs,r=0,al=cl(d/.07);
  const u=Math.exp(-Math.max(0,d)*17);if(o.entre==='choc'){X+=.35*u;S*=1+.5*osc(t,q.a+.04,5,9);r=-.12*osc(t,q.a+.03,4,7)}else if(!o.sec){Y-=.045*u*(1+.0*i);S*=1-.25*u;r=(i%2?1:-1)*.05*u}
  if(o.bosse){const b=BUL.reduce((a,b)=>a+choc(t,b+.05,13),0);S*=1+.13*b*(i?1:.3);X+=i?b*.035+b*.01*Math.sin(t*90):-b*.03;r+=i?.03*osc(t,BUL[0],8,3):0}
  if(o.flotte){const f=ss(0,.6,d);Y+=f*(.03+.022*Math.sin(t*5+i*1.1));r+=f*.16*Math.sin(t*3.1+i*2);X*=1+.12*f}
  if(e>0){const v=cl(e/.09);al*=1-v;if(o.sort==='choc'){X-=v*.5;r+=v*.3}else if(o.sort==='zoom'){S*=1+v*.0;Y-=v*.1}else if(o.flotte){Y-=v*v*.25;r+=v*(i%2?1:-1)}else Y+=v*.03}
  m.position.set(X,Y,0);m.scale.setScalar(S);m.rotation.z=r;m.material.opacity=al})}}

const EX=[];const P={s,cam,k,ex:1,foc:7,ouv:.1,vig:.5,hal:.35,gr:.05,ab:.02,fl:[0,0,0,0],sous:null};const v0=V(0,0,0),qa=new T.Quaternion,X1=V(1,0,0);
const OR=V(.66,.5,.26); // oreille, dans le repère du buste centré
function uE(t){
 EX.forEach(o=>o.visible=false);ec.material.map=ecT;fe.material.opacity=1;
 const a=amp(t),dr=t>=tD?(t-tD)/BT:-1,kk=KICK.reduce((m,b)=>Math.max(m,choc(t,tD+b*BT,6)),0),cla=choc(t,tR,6),bt=Math.max(kk,cla);
 const fly=ss(tM-.05,tM+.5,t)*(1-inn(tV-.1,tV+.03,t,2)),sat=BUL.reduce((m,b)=>m+choc(t,b+.06,10),0);
 // tête : position
 const av=sp(t,[[tL,0],[tD-.03,.86],[tY,1],[tR-.13,.9],[tR,0]]),dehors=av;
 const ant=sp(t,[[8.3,0],[8.56,1],[8.66,-.4],[8.8,0]]);
 let x=-.13*osc(t,tE,2.6,5)*1.6-.05*sat+.06*vent(t,1)*fly,y=fly*(.95+.16*Math.sin((t-tM)*4.2))+.05*osc(t,tV+.03,4,9)*-1,z=0;
 const gr2=osc(t,tR,2.7,6);y+=.1*Math.abs(osc(t,tR+.02,2.1,4))*2+(t>tR+.3?.26*Math.abs(Math.sin((dr-2)*PI))*ss(tR+.3,tR+.5,t):0);
 const arc=Math.sin(Math.min(1,av*1.25)*PI/2);y+=arc*(SY-1.75)+av*.5;z+=sp(t,[[tL,0],[8.8,-.5],[tD,-3.2],[tD+.25,-12.5],[tY,-21.5],[tR-.2,-9],[tR,0]]);x+=av*Math.sin(t*9)*.5;
 const sq=-.16*ant-.2*choc(t,tR,11)*Math.cos((t-tR)*26)+.05*sat+.09*osc(t,tE,5,7)-.07*osc(t,tV+.02,5,9)+(t>tR?-.035*kk:0);
 const SS=1+.1*sat*(1-.3*fly)+.05*ss(tE,7.2,t)*(1-ss(tM,tM+.2,t));
 Bg.position.set(x,y,z);Bg.scale.set(SS*(1-sq*.55),SS*(1+sq),SS*(1-sq*.4));
 Bg.rotation.set(-.12*ant*2+.1*vent(t,2)*fly-.5*dehors*(t<tY?1:-.6)+.16*choc(t,tR,7),.16*sp(t,[[5.7,1.6],[6.2,1.1],[6.4,-.5],[6.9,-.8],[7.5,.2],[8.1,0],[8.6,0],[9.3,1],[9.9,-.9],[10.4,.5],[10.9,-.4]]),.34*osc(t,tE,2.3,4.2)+.04*sat*Math.sin(t*60)+.13*Math.sin((t-tM)*2.6)*fly+dehors*.5*Math.sin(t*6)+.16*osc(t,tR,2.2,4)+(dr>2?.15*Math.sin(dr*PI):0)-.1*osc(t,tP,4,6));
 const bou=t<tE?a*.8:t<6.75?1.15-.3*Math.sin(t*50)*.3:t<tL?Math.max(a,sat*.9):t<tR?1.3:Math.max(.15,bt*.9);
 const exx=sp(t,[[5.7,0],[5.9,.25],[6.05,.75],[6.34,.85],[6.42,-.3],[7.3,0],[7.6,-.35],[7.9,.35],[8.1,0],[10.3,0],[10.42,.7],[10.9,.6]]),eyy=sp(t,[[5.7,-.2],[6.2,.05],[7.4,0],[7.7,.5],[8.08,.05],[8.5,.1]]);
 const pop=1.15*choc(t,tE,5)+.9*sat+.85*(t>tL&&t<tR+.1?1:0)*ss(tL,tL+.1,t)+.9*choc(t,tR,4);B.userData.pose(bou,exx,eyy,Math.min(1.5,pop));B.userData.q.rotation.z=.12*osc(t,tE,3,4)+.1*osc(t,tR,3,4);B.userData.q.position.y=-.62+.16*fly+.1*Math.abs(osc(t,tR,3,5));
 // jack
 Bg.updateMatrixWorld();const or=Bg.localToWorld(V(OR.x,OR.y+1.5,OR.z));const libre=V(sp(t,[[5.55,1.75],[5.85,1.55],[6.1,1.12],[6.29,1.6],[6.38,1]]),sp(t,[[5.55,.3],[5.72,.7],[6.0,2.25],[6.29,2.42],[6.38,2]]),sp(t,[[5.5,2.5],[6.0,1.35],[6.28,1.0],[6.38,.3]]));libre.x+=.09*Math.sin(t*11)*ss(6.3,6.1,t);libre.y+=.05*Math.sin(t*8.3);
 const pl=ss(6.28,tE,t),sor=t>tP?ss(tP,tP+.07,t):0,ps=libre.clone().lerp(or,pl*pl);const dir0=V(sp(t,[[5.5,.2],[6.05,.75],[6.3,1]]),sp(t,[[5.5,-.9],[5.95,-.7],[6.3,.18]]),sp(t,[[5.5,.6],[6.3,.28]]));const d1=V(1,.16,.22).applyEuler(Bg.rotation),dir=dir0.normalize().lerp(d1.normalize(),pl).normalize();if(dehors>0)dir.lerp(V(.45,-.1,1).normalize(),.55*Math.min(1,dehors*3)).normalize();
 const enf=.72*pl;let pj=ps.clone().addScaledVector(dir,-enf);if(sor){const w=t-tP;pj.addScaledVector(dir,enf*sor).add(V(.42*out(tP,tP+.3,t),.3*out(tP,tP+.25,t)+.16*osc(t,tP+.05,4,5),.55*out(tP,tP+.3,t)));dir.lerp(V(.75,-.25,-.45).normalize(),ss(tP+.03,tP+.3,t)).normalize()}
 J.position.copy(pj);qa.setFromUnitVectors(X1,dir);J.quaternion.copy(qa);const q0=pj.clone().addScaledVector(dir,2.15),q1=pj.clone().addScaledVector(dir,2.9);
 const pr=V(2.9,.08,2.3),fn=V(5.2,-1.2,5.5),ten=ss(tL,tL+.2,t)*(1-ss(tR-.05,tR+.1,t)),mi=q1.clone().lerp(pr,.5);mi.y+=lp(-.35,0,ten)+.16*Math.sin(t*5)*(1-ten)+.5*osc(t,tY,9,7);mi.x+=lp(.75,0,ten)+.25*osc(t,tY,11,7);const mi2=q1.clone().lerp(pr,.8);mi2.y=lp(.12,mi2.y,ten);
 C.userData.trace([q0,q1,mi,mi2,pr,fn],u=>{let b=0;for(const c of BUL){const w=(c+.05-t)/.22;if(w>-.05&&w<1)b+=1.5*Math.exp(-(((u-w)/.045)**2))}return b+.0});
 // décor qui réagit
 const pu=Math.max(bt*(t>tR-.02?1.3:.7),sat*.9,t>6.32&&t<6.75?.6*a:.25*a*(t<tV||t>8.2));EN.forEach((e,i)=>{e.userData.pulse(pu);e.rotation.z=.02*osc(t,tR,6,6)*(i?1:-1)});
 OB.forEach((o,i)=>{const[x0,y0,z0,h,kr,an]=o.userData.o,dl=i*.035,f=ss(tM-.03+dl,tM+.62+dl*.6,t)*(1-inn(tV-.17+dl*.5,tV+.02+dl*.35,t,2)),ht=tV+.02+dl*.35,sa=.17*Math.abs(osc(t,ht,3.2,8))+.3*Math.abs(osc(t,tR,2.4,6))*(i%2?1:.7)+.1*kk*(t>tR)+(t>tR+.3?.13*Math.abs(Math.sin((dr-2)*PI)):0);o.position.set(x0*(1-.36*f)+.14*vent(t,i)*f,y0+h*f*[.95,1.35,.55,.5,.95,.5][i]+.09*Math.sin(t*3.3+i)*f+sa+.05*Math.max(0,osc(t,tE,5,8)),z0+.2*Math.sin(t*1.7+i*2)*f);o.rotation.set(f*kr*.9*Math.sin(t*1.9+i)+.14*osc(t,ht,5,8)+.12*osc(t,tR,5,6),an+f*kr*1.2,f*kr*.8*Math.cos(t*1.6+i)+.1*osc(t,tR+.02,4.4,6)*(i%2?1:-1))});
 TO.forEach((k,i)=>{const d=dr>=2?choc((dr*2)%1,0,3)*((i*5+Math.floor(dr*2)*3)%7<2):0;k.rotation.x=d*.09;k.position.y=.23-d*.03});
 // lampe qui balance, c'est elle la lumière principale
 const bl=.05*Math.sin(t*1.9)+.34*osc(t,tE,1.15,1.1)+.2*osc(t,tR,1.3,1.6);la.position.set(.35,7.6,1.35);la.rotation.z=bl;la.rotation.x=.5*bl*Math.cos(t);la.visible=dehors<.02||t>tR-.1;const Lx=.35+Math.sin(bl)*3.2+1.4,Lz=3.6;P.k0=V(Lx,6.4-Math.abs(bl),Lz);k.target.position.set(Bg.position.x*.5-Math.sin(bl)*1.2,1.4,Math.max(-1,Bg.position.z));
 k.intensity=205*(1-.62*ss(tM-.04,tM+.25,t)*(1-ss(tV-.03,tV+.05,t)))*(1+.25*bt*(t>tR-.02))*(1-.35*choc(t,tE,14)*(Math.sin(t*140)>0?1:0));rim.intensity=90*(1+1.6*fly);lE.intensity=(14+26*fly+14*bt)*(dehors>0?0:1)+(t>tR?10*bt:0);s.environmentIntensity=.42-.12*fly;
 // écran cassé, monde derrière
 const re=t>tR+.08&&(t>tR+.3||Math.sin(t*97)>.1),ca=t>=tD-.035;ec.visible=!ca||re;fe.visible=re;tete.visible=ec.visible;tete.position.x=-SW/2+SW*80/1680+(ca?SW*.95*dr/32*2.2:.06);fl.visible=t>tD-.15&&!re;
 const camZ=sp(t,[[5.7,5.4],[6.3,6.6],[6.9,6.2],[7.42,6.1],[7.95,8.3],[8.55,5.6],[8.68,6.4],[tD,2.4],[tD+.22,-5],[tY-.02,-15.5,0],[tR-.16,-3.2],[tR-.02,5.6],[tR+.16,7.6],[10.3,7.0],[10.86,6.3]]);
 BL.forEach(m=>{const q=m.userData,b=dr-q.b,h=b>0?Math.exp(-((b%1)*3.2)):0,ap=cl((t-tD+.1)*9-Math.abs(q.z+5)*.05);m.position.set(q.x,q.y+h*q.h*1.5,q.z);m.scale.set(1,ap*(1+h*q.h*2),1);m.material.emissiveIntensity=.14+h*.8});lF.position.set(0,7.5,Math.min(-6,camZ-9));
 EC.forEach(e=>{const q=e.userData,d=t-tD+.035;e.visible=d>0&&d<2.2;if(e.visible){const yy=q.p[1]+q.v[1]*d-7*d*d;e.position.set(q.p[0]+q.v[0]*d,Math.max(.03,yy),q.p[2]+q.v[2]*Math.min(d,.9)*.8);const w=yy>.03?d:0;e.rotation.set(q.r[0]*w+(w?0:PI/2),q.r[1]*w,q.r[2]*w)}});
 // « loin » et ses échos
 LO.forEach((m,i)=>{const d=t-(tL-.02+i*BT/2);m.visible=d>0&&d<1.05&&t<tR-.06;if(!m.visible)return;const v=out(0,1.05,d,1.7),S=(1.5-.17*i);m.position.set(Math.sin(i*2.4+.5)*1.0*v,lp(i?SY+1.7:1.0,SY+2.1,cl(d/.24))+v*(3+1.5*(i%2)),lp([3,-4.5,-13,-21][i],-42,v));m.quaternion.copy(cam.quaternion);m.scale.setScalar(S*(1+v*1.5));m.material.opacity=cl(d/.05)*(1-.17*i)*(1-ss(.75,1.05,d));m.material.depthTest=false});
 // caméra : un seul trajet
 const cx=sp(t,[[5.7,2.3],[6.1,1.5],[6.38,.7],[6.9,.35],[7.42,1.35],[8.05,-.75],[8.5,-.15],[8.9,0],[9.5,.35],[tR,.25],[10.2,-.75],[10.86,.15]]),cy=sp(t,[[5.7,1.0],[6.1,1.9],[6.38,2.15],[7.0,2.3],[7.42,1.7],[8.05,2.5],[8.55,2.25],[8.7,2.5],[tD,SY-.3],[9.6,SY+.5],[tR-.15,SY-.1],[tR,2.9],[10.3,2.45],[10.86,2.3]]);
 const tx=sp(t,[[5.7,1.0],[6.1,.75],[6.38,.25],[7,.05],[8,0],[10.3,0],[10.6,.42],[10.86,.85]]),ty=sp(t,[[5.7,1.0],[6.1,1.95],[6.4,2.0],[7.0,2.15],[7.42,1.9],[7.8,2.75],[8.1,1.95],[8.55,1.95],[tD,SY],[9.6,SY+.3],[tR-.1,SY],[tR+.05,2.3],[10.86,2.25]]),tz=sp(t,[[5.7,1.2],[6.3,.2],[8.55,0],[tD,-6],[tD+.25,-22],[tY,-36],[tR-.12,-14],[tR,0]]);
 const im2=.1*osc(t,tE,7,8)+.14*osc(t,tR,7,7)+.035*sat*Math.sin(t*70)+.05*osc(t,tV+.03,8,10)+(dr>=3?.05*osc(t,tD+3*BT,7,8):0);cam.position.set(cx+.035*vent(t*.9,3)+im2*.5,cy+.03*vent(t*.8,4)+im2,camZ-.25*choc(t,tE,7)+.15*sat);cam.up.set(0,1,0);cam.lookAt(tx,ty,tz);
 cam.rotateZ(sp(t,[[5.7,.1],[6.38,-.03],[7,.02],[7.5,.07],[8.05,-.06],[8.5,0],[8.8,.05],[9.2,-.16],[tY,-.05],[tR,.06],[10.86,-.03]])+.012*vent(t,6)+.1*osc(t,tR,3,6)-.07*osc(t,tE,4,7));
 cam.fov=sp(t,[[5.7,40],[6.38,47],[7.4,42],[8.05,46],[8.55,38],[8.75,50],[tD+.1,68],[tY,60],[tR-.1,74],[tR+.12,46],[10.86,42]]);cam.updateProjectionMatrix();cam.updateMatrixWorld();
 const dis=cam.position.distanceTo(V(Bg.position.x,Bg.position.y+1.9,Bg.position.z+.5)),dj=cam.position.distanceTo(J.position);P.foc=Math.max(1.5,lp(dj+.3,dis,ss(5.85,6.15,t)));if(dehors>.1&&t<tR)P.foc=Math.min(dis,16);P.ouv=lp(.11,.05,cl(dehors*3));
 P.fl=[-.05*choc(t,tE,12)*(t<tE+.3),0,.30*ss(tL+.02,tD,t)*ss(tD+.45,tD+.05,t)+.38*ss(tY+.1,tR-.08,t)*ss(tR+.1,tR-.02,t)+.035*sat,.05*osc(t,tR,3,9)];P.ex=1.12+.25*choc(t,tD-.03,12)+.18*choc(t,tR,10)+.12*choc(t,tE,16);P.tei=[1,1-.02*fly,1-.05+.1*fly];P.hal=.35+.5*fly;
 sousTitres(t,P.foc);return P}
const SU=await import('./suite.js');const u=SU.default({iPlug,T,BT,cl,lp,ss,out,inn,rng,V,pos,sp,osc,choc,vent,amp,W,H,s,cam,P,B,Bg,buste,J,C,EN,OB,TO,KB,la,k,rim,doux,lE,ec,ecT,fe,tete,fl,BL,lF,EC,LO,EX,SW,SH,SY,SZ,OR,ch,mo,std,mesh,can,RB,clone,gPlante,gPot,gLivres,gBois,gCuir,mat1,im,PL,ligne,lettres,sousTitres,uE,tD,BUL,qa,X1});
window.img=(t,dt=1/30)=>{Rd.image(t,dt,u);Rd.r.getContext().finish?.()};window.pret=1;
