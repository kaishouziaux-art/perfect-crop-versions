// Boîte à outils « papier découpé » : sprites, textes, personnages. Tout est dessiné en code.
const W=1080,H=1920,BT=60/124,TAU=Math.PI*2;
const C={ink:'#141313',paper:'#e9e4d8',white:'#fbf8f0',yel:'#ffd400',red:'#ec1f2b',pink:'#ff2e93',blue:'#1747ff',grn:'#27e04f',cy:'#1fd6ff',or:'#ff7a00'};
const cv=document.getElementById('c');let g=cv.getContext('2d');
const mk=(w,h)=>{const c=document.createElement('canvas');c.width=Math.ceil(w);c.height=Math.ceil(h);return c};
const rng=s=>()=>{s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296};
const hash=(a,b=0)=>{const x=Math.sin(a*127.1+b*311.7)*43758.5453;return x-Math.floor(x)};
const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),mix=(a,b,p)=>a+(b-a)*p;
const P=(b,s,d)=>cl((b-s)/d);                       // progression 0→1
const oB=(p,k=1.9)=>1+(k+1)*(p-1)**3+k*(p-1)**2;    // dépassement puis retour
const iB=(p,k=1.7)=>(k+1)*p**3-k*p*p, oE=p=>p>=1?1:1-2**(-10*p), iE=p=>p<=0?0:2**(10*p-10);
const ioE=p=>p<.5?iE(2*p)/2:1-iE(2-2*p)/2;
const el=(x,f=3.2,d=5)=>x<=0?0:1-Math.exp(-d*x)*Math.cos(TAU*f*x*.5);   // ressort
const hit=(b,at,d=.5)=>b<at?0:Math.exp(-(b-at)/d*3);                      // impulsion
const hits=(b,l,d)=>l.reduce((m,a)=>Math.max(m,hit(b,a,d)),0);
let Q=0;                                             // horloge image-par-image (12 i/s)
const boil=(s,a=1)=>(hash(Q,s)-.5)*2*a;
// ---------- textures ----------
const TX={};
function noiseTile(n,fn){const c=mk(n,n),x=c.getContext('2d'),d=x.createImageData(n,n);for(let i=0;i<n*n;i++){const v=fn(i%n,i/n|0);d.data.set([v[0],v[1],v[2],v[3]],i*4)}x.putImageData(d,0,0);return c}
function vnoise(seed){const G=new Float32Array(65536),r=rng(seed);for(let i=0;i<65536;i++)G[i]=r();return(x,y)=>{const xi=Math.floor(x),yi=Math.floor(y),f=x-xi,k=y-yi,u=f*f*(3-2*f),v=k*k*(3-2*k),a=(i,j)=>G[((yi+j&255)<<8)|(xi+i&255)];return mix(mix(a(0,0),a(1,0),u),mix(a(0,1),a(1,1),u),v)}}
function initTex(){
  const r=rng(3);TX.grain=[0,1,2,3].map(()=>noiseTile(256,()=>{const v=r()*255|0;return[v,v,v,26]}));
  TX.fiber=noiseTile(256,()=>{const v=r();return v<.5?[0,0,0,v*50]:[255,255,255,(v-.5)*46]});
  const n=vnoise(9),hh=(x,y)=>{let s=0,a=1;for(let o=0;o<5;o++){s+=a*Math.abs(n(x/130*2**o+o*9,y/130*2**o)-.5);a*=.55}return s};
  const cr=mk(W/2,H/2),x=cr.getContext('2d'),d=x.createImageData(W/2,H/2);
  for(let j=0;j<H/2;j++)for(let i=0;i<W/2;i++){const e=(hh(i+2,j+2)-hh(i,j))*900,v=e>0?255:0;d.data.set([v,v,v,Math.min(70,Math.abs(e))],(j*W/2+i)*4)}
  x.putImageData(d,0,0);TX.crump=cr;
  const vg=mk(W,H),y=vg.getContext('2d'),gr=y.createRadialGradient(W/2,H/2,W*.45,W/2,H/2,H*.62);gr.addColorStop(0,'rgba(0,0,0,0)');gr.addColorStop(1,'rgba(0,0,0,.62)');y.fillStyle=gr;y.fillRect(0,0,W,H);TX.vig=vg;
}
const bgC={};
function bg(col,{dots=0,lines=0,notes=0,dark=0}={}){const k=col+dots+lines+notes+dark;if(!bgC[k]){const c=mk(W+240,H+240),x=c.getContext('2d');x.fillStyle=col;x.fillRect(0,0,c.width,c.height);
  const r=rng(5);if(dots)for(let j=0;j<c.height/26;j++)for(let i=0;i<c.width/26;i++){const s=12*Math.pow(j/(c.height/26),1.6);x.fillStyle=`rgba(0,0,0,${dots})`;x.beginPath();x.arc(i*26+(j%2)*13,j*26,s,0,TAU);x.fill()}
  if(lines){x.strokeStyle=`rgba(120,150,190,${lines})`;x.lineWidth=3;for(let j=60;j<c.height;j+=64){x.beginPath();x.moveTo(0,j);x.lineTo(c.width,j+6);x.stroke()}}
  if(notes){x.font='90px "DejaVu Sans"';x.fillStyle=notes;for(let j=0;j<14;j++)for(let i=0;i<9;i++){x.save();x.translate(i*160+(j%2)*80,j*165+40);x.rotate((r()-.5)*.7);x.fillText('♪♫♬'[(i+j)%3],0,0);x.restore()}}
  x.globalAlpha=dark?.8:.9;x.drawImage(TX.crump,0,0,c.width,c.height);x.globalAlpha=1;x.fillStyle=x.createPattern(TX.fiber,'repeat');x.fillRect(0,0,c.width,c.height);
  x.strokeStyle=dark?'rgba(255,255,255,.05)':'rgba(0,0,0,.10)';for(let i=0;i<40;i++){x.lineWidth=1+r()*2;x.beginPath();const a=r()*c.width,b=r()*c.height;x.moveTo(a,b);x.lineTo(a+(r()-.5)*260,b+(r()-.5)*260);x.stroke()}
  bgC[k]=c}g.drawImage(bgC[k],-120+boil(1,4),-120+boil(2,4))}
function burst(cx,cy,R,n,rot,c1,c2,inner=0){g.save();g.translate(cx,cy);g.rotate(rot);if(c2){g.fillStyle=c2;g.fillRect(-3e3,-3e3,6e3,6e3)}g.fillStyle=c1;for(let i=0;i<n;i++){const a=i/n*TAU;g.beginPath();g.moveTo(Math.cos(a)*inner,Math.sin(a)*inner);g.lineTo(Math.cos(a)*R,Math.sin(a)*R);g.lineTo(Math.cos(a+TAU/n/2)*R,Math.sin(a+TAU/n/2)*R);g.fill()}g.restore()}
function star(x,y,R,r,n,fill,rot=0,stroke=C.ink,lw=12){g.save();g.translate(x,y);g.rotate(rot);g.beginPath();for(let i=0;i<n*2;i++){const q=(i%2?r:R)*(1+.13*(hash(i,n+(Q%3))-.5)),a=i/n*Math.PI;g[i?'lineTo':'moveTo'](Math.cos(a)*q,Math.sin(a)*q)}g.closePath();g.shadowColor='rgba(0,0,0,.5)';g.shadowBlur=24;g.shadowOffsetY=12;g.fillStyle=fill;g.fill();g.shadowColor='transparent';if(lw){g.lineWidth=lw;g.strokeStyle=stroke;g.lineJoin='round';g.stroke()}g.restore()}
// ---------- découpe papier ----------
const SC={};
function cut(key,w,h,draw,{b=12,half=0,sh=1,col=C.white}={}){
  if(SC[key])return SC[key];const pad=b*2+34,a=mk(w+pad*2,h+pad*2),x=a.getContext('2d');x.translate(pad,pad);draw(x,w,h);x.setTransform(1,0,0,1,0,0);
  x.globalCompositeOperation='source-atop';
  if(half){x.fillStyle=`rgba(0,0,0,${half})`;for(let j=0;j<a.height/11;j++)for(let i=0;i<a.width/11;i++){const q=(i*11/a.width*.7+j*11/a.height*.6-.35);if(q>0){x.beginPath();x.arc(i*11+(j%2)*5.5,j*11,Math.min(6,q*7),0,TAU);x.fill()}}}
  x.fillStyle=x.createPattern(TX.fiber,'repeat');x.fillRect(0,0,a.width,a.height);
  const t=mk(a.width,a.height),y=t.getContext('2d');y.drawImage(a,0,0);y.globalCompositeOperation='source-in';y.fillStyle=col;y.fillRect(0,0,t.width,t.height);
  const V=[0,1,2].map(v=>{const o=mk(a.width,a.height),z=o.getContext('2d');if(b){const e=mk(a.width,a.height),q=e.getContext('2d');for(let i=0;i<28;i++){const an=i/28*TAU,r=b*(.62+.55*hash(i,v+key.length));q.drawImage(t,Math.cos(an)*r,Math.sin(an)*r)}q.globalCompositeOperation='source-atop';q.fillStyle=q.createPattern(TX.fiber,'repeat');q.fillRect(0,0,e.width,e.height);if(sh){z.shadowColor='rgba(0,0,0,.6)';z.shadowBlur=18;z.shadowOffsetX=6;z.shadowOffsetY=14}z.drawImage(e,0,0);z.shadowColor='transparent'}z.drawImage(a,0,0);return o});
  return SC[key]={v:V,w,h,pad}}
function put(s,x,y,{s:k=1,sx=1,sy=1,r=0,a=1,ax=.5,ay=.5,seed=0}={}){if(a<=0||k===0)return;g.save();g.globalAlpha*=a;g.translate(x,y);g.rotate(r+boil(seed+s.w,.006));g.scale(k*sx,k*sy);g.drawImage(s.v[Q%3],-s.pad-s.w*ax,-s.pad-s.h*ay);g.restore()}
// ---------- textes ----------
const PALS={bw:[[C.ink,C.white],[C.white,C.ink],['#cfc8b8',C.ink]],y:[[C.yel,C.ink],[C.ink,C.yel],[C.white,C.ink]],r:[[C.red,C.white],[C.ink,C.white],[C.white,C.red]],p:[[C.pink,C.white],[C.ink,C.pink],[C.white,C.ink]],b:[[C.blue,C.white],[C.ink,C.cy],[C.white,C.blue]],g:[[C.grn,C.ink],[C.ink,C.grn],[C.white,C.ink]]};
const FT=['Anton','Abril Fatface','Anton','Anton','Rubik Mono One'];
const mc=mk(10,10).getContext('2d');
function letters(txt,size,pal){const k=txt+size+pal;if(letters[k])return letters[k];const r=rng([...k].reduce((a,c)=>a*31+c.charCodeAt(0)|0,7));let x=0;const o=[];for(const ch of txt){if(ch===' '){x+=size*.26;continue}const f=FT[r()*5|0],q=PALS[pal][r()*3|0],fs=size*(f==='Rubik Mono One'?.72:f==='Anton'?.92:.95)*(.94+r()*.12);mc.font=`${fs}px "${f}"`;const w=mc.measureText(ch).width+size*.13,h=size*1.24,sk=r();
  const s=cut('L'+ch+size+pal+f+(q[0])+fs.toFixed(0),w,h,c=>{c.fillStyle=q[0];c.beginPath();c.moveTo(4+sk*8,2+sk*6);c.lineTo(w-3,6-sk*6);c.lineTo(w-2-sk*7,h-3);c.lineTo(2,h-8+sk*8);c.fill();c.font=`${fs}px "${f}"`;c.fillStyle=q[1];c.textAlign='center';c.textBaseline='alphabetic';c.fillText(ch,w/2,h*(f==='Rubik Mono One'?.8:.86))},{b:3});o.push({s,x:x+w/2,r:(r()-.5)*.13,y:(r()-.5)*size*.08});x+=w-size*.01}
  o.W=x;return letters[k]=o}
// mot en lettres découpées : arrivée par lettre, sortie optionnelle
function word(txt,x,y,size,b,at,{pal='bw',step=.035,d=.42,max=940,r=0,out=0,mode='pop',wob=0,fall=0}={}){if(b<at)return;const L=letters(txt,size,pal),k=Math.min(1,max/L.W);g.save();g.translate(x,y);g.rotate(r);g.scale(k,k);L.forEach((l,i)=>{const p=P(b,at+i*step,d);if(p<=0)return;let e=oB(p,2.4),X=l.x-L.W/2,Y=l.y,R=l.r,S=e;
  if(mode==='slam'){S=mix(3.2,1,oE(p));g.globalAlpha=cl(p*5)}if(mode==='drop'){S=1;Y+=-900*(1-oB(p,1.2))}if(mode==='side'){S=1;X+=(i%2?1:-1)*1300*(1-oB(p,1.1))}
  if(wob){Y+=Math.sin(Q*1.7+i*1.3)*wob*size*.14;R+=boil(i,wob*.12)}
  if(fall){const f=Math.max(0,b-fall-hash(i,3)*.5);Y+=2600*f*f*.5;R+=f*(hash(i,1)-.5)*6}
  if(out){const q=P(b,out+i*.02,.3);S*=1-iB(q)}if(S>0.01)put(l.s,X,Y,{s:S,r:R,seed:i});g.globalAlpha=1});g.restore()}
// feutre : écriture révélée
function marker(txt,x,y,size,b,at,d,{col=C.ink,r=-.04,align='center',font='Permanent Marker',glow=0}={}){if(b<at)return;g.save();g.translate(x+boil(5,1.5),y+boil(6,1.5));g.rotate(r);g.font=`${size}px "${font}"`;const w=g.measureText(txt).width,p=P(b,at,d),x0=align==='center'?-w/2:0;g.beginPath();g.rect(x0-30,-size*1.3,(w+60)*p,size*2);g.clip();if(glow){g.shadowColor=col;g.shadowBlur=glow}g.fillStyle=col;g.fillText(txt,x0,0);if(glow)g.fillText(txt,x0,0);g.restore()}
// bulle papier + texte
function bubble(txt,x,y,b,at,{size=78,col=C.white,ink=C.ink,tail=[0,1],out=0,max=900}={}){if(b<at||(out&&b>out+.25))return;const ls=txt.split('|');mc.font=`${size}px Anton`;const w=Math.min(max,Math.max(...ls.map(l=>mc.measureText(l).width))+90),h=ls.length*size*1.16+56;
  const s=cut('B'+txt+size+col,w,h+70,c=>{c.fillStyle=col;c.beginPath();c.moveTo(14,8);c.lineTo(w-6,0);c.lineTo(w-14,h-4);c.lineTo(w/2+tail[0]*w*.28+50,h);c.lineTo(w/2+tail[0]*w*.4,h+(tail[1]>0?64:0));c.lineTo(w/2+tail[0]*w*.28-30,h);c.lineTo(4,h-10);c.fill();c.fillStyle=ink;c.font=`${size}px Anton`;c.textAlign='center';ls.forEach((l,i)=>c.fillText(l,w/2,28+size*(.98+i*1.16),w-50))},{b:10});
  put(s,x,y,{s:oB(P(b,at,.35),2.6)*(out?1-iB(P(b,out,.25)):1),r:-.03,ay:.8})}
function label(txt,b,at,col,ink=C.ink,y=250,out=0){ // étiquette d'étape collée au scotch
  if(b<at||(out&&b>out+.4))return;mc.font='112px Anton';const w=mc.measureText(txt).width+90,s=cut('T'+txt+col,w,164,c=>{c.fillStyle=col;c.beginPath();c.moveTo(0,10);c.lineTo(w,0);c.lineTo(w-8,154);c.lineTo(8,164);c.fill();c.fillStyle=ink;c.font='112px Anton';c.textAlign='center';c.fillText(txt,w/2,126)},{b:9});
  const p=P(b,at,.45),q=out?P(b,out,.35):0;put(s,W/2,y-700*(1-oB(p,1.5))-900*iB(q),{r:-.035+.3*(1-oB(p,3))})}
// ---------- réveil ----------
function clock(h,x,y,k,b,at,{col=C.red,r=0}={}){const s=cut('clk',560,270,c=>{c.fillStyle='#2a2826';c.beginPath();c.roundRect(0,20,560,230,46);c.fill();c.fillStyle='#4b4843';c.fillRect(60,0,130,24);c.fillRect(370,0,130,24);c.fillRect(70,250,70,18);c.fillRect(420,250,70,18);c.fillStyle='#080606';c.beginPath();c.roundRect(34,52,492,164,20);c.fill()},{b:12,half:.3});
  const p=b<at?0:oB(P(b,at,.35),2.2);if(!p)return;put(s,x,y,{s:k*p,r});g.save();g.translate(x,y);g.rotate(r);g.scale(k*p,k*p);g.font='176px VT323';g.textAlign='center';g.fillStyle=col;g.shadowColor=col;g.shadowBlur=30;g.fillText(h,0,52);g.fillText(h,0,52);g.restore()}
// ---------- personnages ----------
const skin='#c9c4ba';
function heroHead(tired){return cut('hh'+tired,420,500,(x,w)=>{x.fillStyle=skin;x.beginPath();x.ellipse(34,290,34,52,0,0,TAU);x.ellipse(386,290,34,52,0,0,TAU);x.fill();
  x.beginPath();x.moveTo(50,190);x.quadraticCurveTo(50,70,210,70);x.quadraticCurveTo(370,70,370,190);x.lineTo(362,350);x.quadraticCurveTo(340,490,210,494);x.quadraticCurveTo(80,490,58,350);x.fill();
  x.fillStyle='rgba(0,0,0,.14)';x.beginPath();x.moveTo(300,90);x.quadraticCurveTo(372,120,370,200);x.lineTo(362,350);x.quadraticCurveTo(340,490,210,494);x.quadraticCurveTo(320,420,310,300);x.fill();
  x.fillStyle='#1b1918';const r=rng(21+tired);x.beginPath();x.moveTo(36,232);x.quadraticCurveTo(10,60,140,26);for(let i=0;i<9;i++){const a=130+i*24;x.lineTo(a,(tired?-6:6)+r()*26);x.lineTo(a+12,26+r()*14)}x.quadraticCurveTo(410,50,384,232);x.lineTo(362,160);for(let i=0;i<8;i++){x.lineTo(345-i*36,178+r()*26-i%2*40);x.lineTo(328-i*36,132+r()*12)}x.lineTo(58,170);x.fill();
  x.strokeStyle='#4a4643';x.lineWidth=5;for(let i=0;i<7;i++){x.beginPath();x.moveTo(90+i*36,110);x.quadraticCurveTo(100+i*33,70,120+i*28,48);x.stroke()}
  x.strokeStyle='#8f897f';x.lineWidth=8;x.beginPath();x.moveTo(206,288);x.quadraticCurveTo(176,352,214,350);x.stroke()},{b:13,half:.34})}
function phones(col){return cut('ph'+col,520,360,x=>{x.strokeStyle=col;x.lineWidth=40;x.lineCap='round';x.beginPath();x.moveTo(44,250);x.bezierCurveTo(20,-50,500,-50,476,250);x.stroke();x.fillStyle='#1c1a19';x.beginPath();x.roundRect(0,196,84,160,34);x.roundRect(436,196,84,160,34);x.fill();x.fillStyle=col;x.beginPath();x.roundRect(0,222,46,108,20);x.roundRect(474,222,46,108,20);x.fill()},{b:9,half:.2})}
function face(f){ // f: lx,ly regard ; lid paupière ; br sourcil ; m bouche ; tired ; beard ; big
  const Y=250,ey=(s)=>{const cx=s*82,R=(f.big||1)*50;g.save();g.translate(cx,Y-250+14);g.beginPath();g.ellipse(0,0,R,R*1.12,0,0,TAU);g.fillStyle=f.dark?'#fff':C.white;g.fill();g.save();g.clip();g.fillStyle=C.ink;
    if(f.heart){g.fillStyle=C.red;heart(0,0,30*(f.big||1))}else if(f.spiral){g.strokeStyle=C.ink;g.lineWidth=7;g.beginPath();for(let i=0;i<50;i++){const a=i*.4+Q*.6*s;g.lineTo(Math.cos(a)*i,Math.sin(a)*i)}g.stroke()}else{g.beginPath();g.arc((f.lx||0)*24,(f.ly||0)*26,(f.pup||1)*19,0,TAU);g.fill();g.fillStyle='#fff';g.beginPath();g.arc((f.lx||0)*24-7,(f.ly||0)*26-8,6,0,TAU);g.fill()}
    if(f.lid){g.fillStyle='#a8a298';g.fillRect(-90,-130,180,130-R*1.12+f.lid*R*2.24);g.fillStyle=C.ink;g.fillRect(-90,-R*1.12+f.lid*R*2.24-4,180,8)}g.restore();g.lineWidth=7;g.strokeStyle=C.ink;g.stroke();
    if(f.tired){g.strokeStyle='#5d5570';g.lineWidth=7;for(let i=0;i<f.tired;i++){g.globalAlpha=.8;g.beginPath();g.arc(0,8+i*13,R*1.16,.6,Math.PI-.6);g.stroke()}g.globalAlpha=1}
    if(!f.dark){const br=f.br||0;g.strokeStyle='#1b1918';g.lineWidth=17;g.lineCap='round';g.beginPath();g.moveTo(-44*s,-R-26-br*26);g.lineTo(44*s,-R-28-(f.bo||0)*18+(-br)*-4);g.stroke()}g.restore()};
  ey(-1);ey(1);if(f.dark)return;
  if(f.beard){const r=rng(4);g.strokeStyle='#1b1918';g.lineWidth=4;g.beginPath();for(let i=0;i<300*Math.min(1,f.beard*2);i++){const a=.25+r()*(Math.PI-.5),R=150+r()*44,x=Math.cos(a)*R*.9,y=62+Math.sin(a)*R*.94;if(Math.abs(x)<66&&y<190)continue;g.moveTo(x,y);g.lineTo(x+(r()-.5)*24*f.beard,y+f.beard*(40+r()*130))}g.stroke()}
  const my=142;g.save();g.translate(0,my);g.strokeStyle=C.ink;g.fillStyle='#2a0d10';g.lineWidth=10;g.lineCap='round';g.lineJoin='round';g.beginPath();const m=f.m||'flat',o=f.mo||1;
  if(m==='flat'){g.moveTo(-40,0);g.lineTo(42,-3);g.stroke()}else if(m==='smile'){g.arc(0,-46,70,.5,Math.PI-.5);g.stroke()}else if(m==='sad'){g.arc(0,58,62,Math.PI+.55,-.55);g.stroke()}
  else if(m==='big'){g.moveTo(-82,-22);g.quadraticCurveTo(0,-4,82,-22);g.quadraticCurveTo(66,74*o,0,74*o);g.quadraticCurveTo(-66,74*o,-82,-22);g.fill();g.stroke();g.save();g.clip();g.fillStyle=C.white;g.fillRect(-80,-26,160,26);g.fillStyle=C.red;g.beginPath();g.ellipse(0,74*o,44,26,0,0,TAU);g.fill();g.restore()}
  else if(m==='o'){g.ellipse(0,4,26*o,34*o,0,0,TAU);g.fill();g.stroke()}else if(m==='grit'){g.roundRect(-70,-24,140,50,16);g.fillStyle=C.white;g.fill();g.stroke();for(let i=-2;i<3;i++){g.beginPath();g.moveTo(i*24,-22);g.lineTo(i*24,24);g.stroke()}g.beginPath();g.moveTo(-68,1);g.lineTo(68,1);g.stroke()}
  else if(m==='wob'){for(let i=-4;i<5;i++)g.lineTo(i*15,Math.sin(i*1.6+Q)*9);g.stroke()}g.restore()}
function heart(x,y,r){g.beginPath();g.moveTo(x,y+r);g.bezierCurveTo(x-r*1.9,y-r*.3,x-r*.8,y-r*1.5,x,y-r*.5);g.bezierCurveTo(x+r*.8,y-r*1.5,x+r*1.9,y-r*.3,x,y+r);g.fill()}
function torso(){return cut('torso',640,520,x=>{x.fillStyle='#55514d';x.beginPath();x.moveTo(20,520);x.quadraticCurveTo(10,170,190,110);x.lineTo(450,110);x.quadraticCurveTo(630,170,620,520);x.fill();x.fillStyle='#3b3835';x.beginPath();x.moveTo(190,112);x.quadraticCurveTo(320,300,450,112);x.quadraticCurveTo(470,40,320,40);x.quadraticCurveTo(170,40,190,112);x.fill();x.fillStyle=skin;x.beginPath();x.moveTo(250,0);x.lineTo(390,0);x.lineTo(392,110);x.quadraticCurveTo(320,190,248,110);x.fill();x.strokeStyle='#e9e4d8';x.lineWidth=9;x.beginPath();x.moveTo(262,190);x.lineTo(252,330);x.moveTo(378,190);x.lineTo(390,310);x.stroke();x.strokeStyle='#37332f';x.lineWidth=8;x.beginPath();x.moveTo(170,520);x.quadraticCurveTo(150,360,180,280);x.moveTo(470,520);x.quadraticCurveTo(490,360,460,280);x.stroke()},{b:13,half:.5})}
function armS(){return cut('arm',110,360,x=>{x.fillStyle='#4a4643';x.beginPath();x.roundRect(8,0,94,290,46);x.fill();x.fillStyle=skin;x.beginPath();x.ellipse(55,308,40,48,0,0,TAU);x.fill();x.strokeStyle='#6d675f';x.lineWidth=5;for(let i=0;i<3;i++){x.beginPath();x.moveTo(38+i*16,320);x.lineTo(38+i*16,348);x.stroke()}},{b:10,half:.4})}
function hero(x,y,k,f={},o={}){g.save();g.translate(x,y);g.rotate(o.lean||0);g.scale(k*(o.sx||1),k*(o.sy||1));
  const A=armS(),ar=o.arms||[.35,-.35];if(!o.noBody){const tb=()=>put(torso(),0,150,{ay:0});tb();}
  [-1,1].forEach((s,i)=>{if(!o.noBody){g.save();g.translate(s*262,330);put(A,0,0,{r:ar[i],ay:.08});g.fillStyle='#d8b34a';g.strokeStyle='#3a2c0c';g.lineWidth=4;g.beginPath();g.arc(0,16,13,0,TAU);g.fill();g.stroke();g.restore()}});
  g.save();g.translate((o.hx||0),40+(o.hy||0));g.rotate(o.tilt||0);g.scale(o.hsx||1,o.hsy||1);put(heroHead(f.tired>1?1:0),0,-70,{seed:3});g.save();g.translate(boil(8,1.5),-26+boil(9,1.5));face(f);g.restore();put(phones(o.col||C.yel),0,-150,{seed:4});g.restore();g.restore()}
function granHead(){return cut('gh',460,480,x=>{x.fillStyle='#b9b4aa';x.beginPath();x.ellipse(230,210,215,165,0,0,TAU);x.fill();for(const[a,b]of[[60,110],[130,48],[225,24],[320,48],[398,112],[30,200],[430,204]]){x.fillStyle=C.pink;x.beginPath();x.roundRect(a-46,b-28,92,60,26);x.fill();x.strokeStyle='#a3165a';x.lineWidth=6;for(let i=-1;i<2;i++){x.beginPath();x.moveTo(a+i*24,b-26);x.lineTo(a+i*24,b+30);x.stroke()}}
  x.fillStyle='#d6d0c4';x.beginPath();x.ellipse(230,285,160,180,0,0,TAU);x.fill();x.strokeStyle='#8f897f';x.lineWidth=5;for(const s of[-1,1]){x.beginPath();x.arc(230+s*118,372,40,s>0?2:.0,s>0?3.6:1.2);x.stroke()}x.beginPath();x.moveTo(190,172);x.quadraticCurveTo(230,160,270,172);x.moveTo(196,190);x.quadraticCurveTo(230,180,264,190);x.stroke();x.fillStyle='#bdb5a8';x.beginPath();x.ellipse(230,325,30,24,0,0,TAU);x.fill()},{b:13,half:.3})}
function gran(x,y,k,f={},o={}){g.save();g.translate(x,y);g.scale(k*(o.sx||1),k*(o.sy||1));g.rotate(o.lean||0);
  put(cut('gb',560,760,x=>{x.fillStyle=C.grn;x.beginPath();x.moveTo(150,30);x.lineTo(410,30);x.quadraticCurveTo(560,260,540,760);x.lineTo(20,760);x.quadraticCurveTo(0,260,150,30);x.fill();x.fillStyle='#0f8f2e';const r=rng(6);for(let i=0;i<26;i++){const a=40+r()*480,b=90+r()*650;for(let q=0;q<5;q++){x.beginPath();x.arc(a+Math.cos(q*1.256)*15,b+Math.sin(q*1.256)*15,10,0,TAU);x.fill()}}x.fillStyle=C.white;x.beginPath();x.moveTo(190,30);x.lineTo(280,230);x.lineTo(370,30);x.fill();x.fillStyle='#0b6e22';x.fillRect(30,420,500,44)},{b:13,half:.3}),0,120,{ay:0});
  // balai
  g.save();g.translate(200,300-(o.broom||0));g.rotate(o.br||.06);put(cut('broom',170,1000,x=>{x.fillStyle='#8a6a3f';x.fillRect(70,150,30,850);x.fillStyle=C.red;x.fillRect(20,120,130,44);x.fillStyle='#e6c25a';x.beginPath();x.moveTo(22,122);x.lineTo(0,0);for(let i=0;i<9;i++)x.lineTo(i*21,i%2*16);x.lineTo(148,122);x.fill();x.strokeStyle='#a88325';x.lineWidth=4;for(let i=0;i<8;i++){x.beginPath();x.moveTo(30+i*16,118);x.lineTo(14+i*20,14);x.stroke()}},{b:9,half:.25}),0,-60,{ay:.55});
  g.fillStyle='#d6d0c4';g.strokeStyle=C.white;g.lineWidth=12;for(const q of[-20,120]){g.beginPath();g.ellipse(0,q,50,36,0,0,TAU);g.stroke();g.fill()}g.restore();
  g.save();g.translate(0,-60+(o.hy||0));g.rotate(o.tilt||0);put(granHead(),0,0);g.translate(0,14+boil(11,1.5));
  for(const s of[-1,1]){g.beginPath();g.ellipse(s*66,10,58,58,0,0,TAU);g.fillStyle='rgba(255,255,255,.92)';g.fill();g.lineWidth=12;g.strokeStyle=C.ink;g.stroke();g.fillStyle=C.ink;if(f.heart){g.fillStyle=C.red;heart(s*66,12,26)}else{g.beginPath();g.arc(s*66+(f.lx||0)*26,10+(f.ly||0)*26,15,0,TAU);g.fill()}g.strokeStyle='#4a4643';g.lineWidth=15;g.lineCap='round';g.beginPath();g.moveTo(s*24,-62+(f.an||0)*26);g.lineTo(s*116,-74-(f.an||0)*14);g.stroke()}
  g.beginPath();g.moveTo(-10,10);g.lineTo(10,10);g.lineWidth=12;g.strokeStyle=C.ink;g.stroke();g.translate(0,138);g.beginPath();const o2=f.mo||0;if(o2>.05){g.ellipse(0,0,50,12+44*o2,0,0,TAU);g.fillStyle='#2a0d10';g.fill();g.lineWidth=9;g.stroke();g.fillStyle=C.white;g.fillRect(-16,-10-44*o2+6,32,16)}else{g.lineWidth=10;if(f.sm)g.arc(0,-30,44,.5,Math.PI-.5);else g.arc(0,44,50,Math.PI+.6,-.6);g.stroke()}g.restore();g.restore()}
// ---------- objets ----------
const drum=()=>cut('drum',300,240,x=>{x.fillStyle=C.red;x.fillRect(6,60,288,130);x.fillStyle='#d8d2c4';x.beginPath();x.ellipse(150,190,146,46,0,0,Math.PI);x.fill();x.fillStyle='#8b857a';x.beginPath();x.ellipse(150,182,146,44,0,0,Math.PI);x.lineTo(4,172);x.ellipse(150,172,146,44,0,Math.PI,0,true);x.fill();x.fillStyle=C.red;x.beginPath();x.ellipse(150,170,144,44,0,0,Math.PI);x.fill();x.fillStyle='#d8d2c4';for(let i=0;i<5;i++)x.fillRect(24+i*60,74+12*Math.sin(i*.78),12,110);x.fillStyle='#8b857a';x.beginPath();x.ellipse(150,62,148,54,0,0,TAU);x.fill();x.fillStyle='#f2eee2';x.beginPath();x.ellipse(150,54,138,46,0,0,TAU);x.fill();x.fillStyle='rgba(0,0,0,.12)';x.beginPath();x.ellipse(150,58,60,18,0,0,TAU);x.fill()},{b:10,half:.22});
const spk=()=>cut('spk',380,620,x=>{x.fillStyle='#2b2927';x.beginPath();x.roundRect(0,0,380,620,24);x.fill();x.strokeStyle='#5a5652';x.lineWidth=8;x.strokeRect(20,20,340,580);x.fillStyle='#0e0d0c';x.beginPath();x.arc(190,140,78,0,TAU);x.arc(190,410,160,0,TAU);x.fill()},{b:12,half:.3});
function speaker(x,y,k,p,col=C.blue,r=0){g.save();g.translate(x,y);g.rotate(r);g.scale(k,k);put(spk(),0,0);for(const[cy,R]of[[100,140*(1+.10*p)],[-170,66*(1+.08*p)]]){for(let i=0;i<4;i++){g.beginPath();g.arc(0,cy,R*(1-i*.24),0,TAU);g.fillStyle=[col,'#171514','#4b4742',col][i];g.fill();g.lineWidth=5;g.strokeStyle=C.ink;g.stroke()}}g.restore()}
const note=(i,col)=>cut('n'+i+col,120,150,x=>{x.fillStyle=col;x.beginPath();x.ellipse(40,118,38,28,-.35,0,TAU);x.fill();x.fillRect(62,8,16,112);if(i){x.beginPath();x.moveTo(62,8);x.quadraticCurveTo(120,30,108,86);x.quadraticCurveTo(100,50,70,50);x.fill()}},{b:9});
const duckS=()=>cut('duck',180,150,x=>{x.fillStyle=C.yel;x.beginPath();x.ellipse(90,106,84,44,0,0,TAU);x.ellipse(122,48,42,42,0,0,TAU);x.fill();x.fillStyle=C.or;x.beginPath();x.moveTo(156,40);x.lineTo(182,54);x.lineTo(154,66);x.fill();x.fillStyle=C.ink;x.beginPath();x.arc(132,38,7,0,TAU);x.fill()},{b:9});
const handS=c=>cut('hd'+c,170,420,x=>{x.fillStyle=c;x.beginPath();x.roundRect(40,150,90,270,30);x.fill();x.beginPath();x.roundRect(28,110,116,110,34);x.fill();for(let i=0;i<4;i++){x.beginPath();x.roundRect(28+i*30,[26,0,8,40][i],26,140,13);x.fill()}x.save();x.translate(30,180);x.rotate(-.7);x.beginPath();x.roundRect(-20,-84,28,96,14);x.fill();x.restore()},{b:9,half:.35});
function bulb(x,y,k,on,r=0){g.save();g.translate(x,y);g.rotate(r);g.scale(k,k);if(on>0){g.globalCompositeOperation='lighter';const q=g.createRadialGradient(0,120,20,0,120,620);q.addColorStop(0,`rgba(255,215,60,${.85*on})`);q.addColorStop(1,'rgba(255,190,0,0)');g.fillStyle=q;g.fillRect(-640,-500,1280,1280);g.globalCompositeOperation='source-over'}g.strokeStyle='#0c0b0b';g.lineWidth=10;g.beginPath();g.moveTo(0,-60);g.lineTo(0,-1600);g.stroke();
  put(cut('bulb'+(on>.5),230,330,x=>{x.fillStyle='#4b4742';x.beginPath();x.roundRect(72,0,86,84,12);x.fill();x.fillStyle=on>.5?C.yel:'#a9a49a';x.beginPath();x.moveTo(78,84);x.quadraticCurveTo(70,120,24,170);x.arc(115,214,112,-2.7,-.45,true);x.quadraticCurveTo(160,120,152,84);x.fill();x.strokeStyle=on>.5?'#fff':'#5c5750';x.lineWidth=8;x.beginPath();x.moveTo(92,90);x.lineTo(80,200);x.lineTo(104,176);x.lineTo(116,206);x.lineTo(130,176);x.lineTo(152,200);x.lineTo(138,90);x.stroke()},{b:10,half:.15}),0,80);g.restore()}
// cadre papier déchiré autour d'une image réelle
function torn(key,img,w,h,bw=0){return cut('tr'+key,w,h,x=>{const r=rng(8);x.beginPath();const n=26;for(let i=0;i<=n;i++)x.lineTo(i/n*w,r()*14);for(let i=0;i<=n;i++)x.lineTo(w-r()*14,i/n*h);for(let i=n;i>=0;i--)x.lineTo(i/n*w,h-r()*14);for(let i=n;i>=0;i--)x.lineTo(r()*14,i/n*h);x.clip();if(bw)x.filter='grayscale(1) contrast(1.3)';x.drawImage(img,0,0,w,h)},{b:20})}
// bord déchiré horizontal/vertical pour transitions
function tearPath(x,y0,seed,flip){g.beginPath();g.moveTo(flip?W+400:-400,-400);for(let y=-400;y<=H+400;y+=46)g.lineTo(x+(y-H/2)*y0+(hash(y,seed)-.5)*64,y);g.lineTo(flip?W+400:-400,H+400);g.closePath()}
function crt(draw,x,y,w,h){g.save();g.translate(x,y);g.fillStyle='#22201e';g.beginPath();g.roundRect(-w/2-46,-h/2-46,w+92,h+110,56);g.shadowColor='rgba(0,0,0,.6)';g.shadowBlur=30;g.shadowOffsetY=16;g.lineWidth=16;g.strokeStyle=C.white;g.stroke();g.fill();g.shadowColor='transparent';g.beginPath();g.roundRect(-w/2,-h/2,w,h,40);g.clip();draw(w,h);g.fillStyle='rgba(0,0,0,.20)';for(let i=-h/2;i<h/2;i+=7)g.fillRect(-w/2,i,w,3);const q=g.createLinearGradient(-w/2,-h/2,w/2,h/2);q.addColorStop(0,'rgba(255,255,255,.16)');q.addColorStop(.4,'rgba(255,255,255,0)');g.fillStyle=q;g.fillRect(-w/2,-h/2,w,h);g.restore()}
