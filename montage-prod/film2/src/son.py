"""Bande-son du film : voix de l'auteur devant, prod réelle sous la voix puis seule, bruitages synthétisés calés sur les mots.
usage: son.py obs.wav voix.wav plan.json dossier"""
import sys,json,numpy as np,soundfile as sf,os
from scipy.signal import resample_poly
OBS,VOIX,PLAN,OUT=sys.argv[1:5];H=os.path.dirname(os.path.abspath(__file__))
src=open(H+'/../../src/audio.py').read();sys.argv=['x',OBS,OUT]
exec(src[:src.index('# ---------------- PROD')]);exec(src[src.index('# ---------------- SYNTHÈSE'):src.index('def F(')])
P=json.load(open(PLAN));D=P['duree'];N=int(D*SR);W=lambda i:P['mots'][i][0];mu={a:(t,n) for a,t,n in P['musique']}
music=np.zeros((N+SR*4,2));fx=music.copy();wet=music.copy();E=[]
def pt(bus,x,t,g=1,pan=0,rev=0):put(bus,x,t/BT,g,pan,rev)
def F(x,t,g,pan=0,rev=.05,n=''):
    pt(fx,x,t,g,pan,rev);n and E.append([round(t,3),n])
DR,OM,PM,FULL=14.315,34.379,58.307,101.442
ph=lambda x:x-.5*filt(x,85,'low',1)+.55*filt(x,1800,'high',1)
# --- prod : chaque couche s'entend seule quand la voix s'arrête, puis continue doucement dessous
def nappe(src0,t,n,g,sous,t2,lp=None,rot=0):
    x=rec[int(src0*SR):int((src0+16*BT)*SR)];a=ph(x[:int(n*BT*SR)]);pt(music,fade(a,.001,.02),t,g)
    L=t2-t-n*BT
    if L>.1:
        y=np.vstack([x]*4)[int(n*BT*SR):][:int(L*SR)];y=filt(y,lp,'low') if lp else y;pt(music,fade(y,.02,.12),t+n*BT,g*sous)
t,n=mu['drums'];nappe(DR,t,n,.95,.17,W(51),2200)
t,n=mu['lead'];nappe(OM,t,n,1.5,.24,W(69)-.02)
t,n=mu['peace'];nappe(PM,t,n,1.9,.30,W(154),None)
x=rec[int(DR*SR):int((DR+16*BT)*SR)];pt(music,fade(filt(x[:int((W(169)-W(154))*SR)],1500,'low'),.02,.05),W(154),.16)
t,n=mu['drop'];x=ph(rec[int(FULL*SR):int((FULL+16*BT)*SR)+int(.3*SR)]);pt(music,fade(x[:int((D-t)*SR)],.0005,.12),t,1.3)
# lit discret du début : la mélodie finale, très filtrée, comme derrière une porte
pt(music,fade(filt(rec[int(PM*SR):int((PM+8*BT)*SR)][:int(W(14)*SR)],900,'low'),.01,.1),0,.5)
# --- bruitages
def froisse(d,n=26):   # papier qu'on met en boule : rafale de petits craquements
    x=np.zeros(int(d*SR));
    for k in range(n):
        i=int((k/n)**1.2*(d-.05)*SR);c=nz(.012+.03*R.random());c=c*np.exp(-np.arange(len(c))/SR/.008)*(.4+.6*R.random());x[i:i+len(c)]+=c[:len(x)-i]
    return filt(x,[900,7000],'band')*1.6
def battant(t,n=6):    # lamelles qui claquent l'une après l'autre
    for k in range(n):F(click(1500+k*220),t+.05+k*.035,.45,(-.4,.4)[k%2]);F(whoosh(.14,400,3000),t+k*.035,.16,(-.4,.4)[k%2])
for i in range(12):F(click(1800+i*130),W(14)+.14+i*.075,.22,(i%4-1.5)*.3,n='notes FL' if i==0 else '')
F(impact(65),0,.5,n='ouverture');F(whoosh(.5,300,5000),.05,.3)
for i,k in enumerate((2,4,6)):F(impact([98,82,65][i],.45),W(k)-.02,.34,n='mot');F(tear(.16),W(k)-.05,.3,(-.3,.3,0)[i])
F(whoosh(.28,500,6000),W(8)-.2,.4);F(impact(55,.9),W(8)+.2,.6,n='horloge');F(ding(784,.7),W(8)+.24,.16);[F(tick(i%2),W(8)+.45+i*.16,.3) for i in range(3)]
F(whoosh(.45,200,8000),W(14)-.5,.6,n='plongée')
F(tear(.35),W(14)-.02,.45);F(whoosh(.22),W(18)-.12,.35)
for i in range(8):F(impact(58+i*4,.28),W(18)+.2+i*.07,.17,(i%4-1.5)*.4)
for i in range(5):F(impact(98,.25),W(22)-.05+.13+i*.075,.3,(i-2)*.25,n='lettre' if i==0 else '')
F(whoosh(.4,300,4000),W(24)-.05,.4);F(buzz(.5),W(31)-.02,.14);F(filt(rattle(.55),2500,'high'),W(31),.14,.5)
F(boing(150,.5),W(33)+.05,.3,.5,.1,'oreille')
F(tear(.3),W(34)-.1,.55,n='transition');[F(ding(f,1),W(36)+.05+i*.06,.14,(i%3-1)*.5,.5) for i,f in enumerate((1046.5,1244.5,1568,2093,2489))]
F(filt(whoosh(1.1,120,900),1800,'low'),W(41)-.1,1.0,0,.1,'fusée');F(filt(nz(1.0)*np.linspace(.2,1,int(1.0*SR))**2,[60,900],'band'),W(41)-.05,.5);F(impact(49,.8),W(44)-.03,.4)
t=mu['drums'][0];F(impact(49,.6),t,.3,n='drums')
F(froisse(.34),W(45)-.08,.75,n='boule');F(whoosh(.3,300,2500),W(45)+.2,.35,.4);F(whoosh(.25,300,4000),mu['drums'][0]-.2,.4);F(whoosh(.25),W(47)-.1,.3,.4);F(pop(240),W(47)+.2,.3,.4);F(whoosh(.25),W(53)-.2,.25);F(impact(98,.4),W(54)+.1,.3);F(whoosh(.35,300,5000),W(56)-.2,.4);F(boing(190,.3),W(56)+.1,.14)
for i in range(4):F(impact(65+i*6,.3),W(60)+.08+i*.06,.3,(i-1.5)*.3)
F(filt(whoosh(.42,500,3500),900,'high'),W(62)-.07,.5,-.2,n='page');F(froisse(.18,7),W(62)+.02,.4)
for k,f in((63,523),(65,622),(67,784)):F(pop(f),W(k)-.03,.3);F(impact(87,.25),W(k),.2)
F(whoosh(.3,200,2500),W(65)-.15,.25,-.4);F(impact(55,.7),W(69)-.01,.35,n='mâchoire');F(boing(98,.5),W(69)+.1,.22)
F(crickets(.75),W(69)+.45,.1,.3,.2,'silence');F(tick(),W(69)+.7,.3)
F(snare(3),W(70)-.03,.5,n='coupe');F(click(900),W(70)-.02,.6);F(whoosh(.3,1500,200),W(70)+.15,.35);F(impact(90,.2),W(70)+.48,.3);F(filt(whoosh(.5,2500,500),3500,'low'),W(72)-.1,.3);F(click(2600),W(74)+.02,.7,n='lunettes');F(ding(1568,.6),W(74)+.05,.13)
F(whoosh(.3),W(75)-.25,.3,.5);F(filt(whoosh(.8,150,1200),2200,'low'),W(78)-.15,1,.3,.1,'décollage');F(filt(nz(.7)*np.linspace(1,.2,int(.7*SR)),[70,1200],'band'),W(78)-.1,.4,.3);F(impact(49,.6),W(80)-.02,.4)
F(whoosh(.5,200,7000),W(81)-.3,.65,n='fouet');F(whoosh(.45,200,3500),W(85)-.15,.35);F(impact(65,.5),W(85)+.2,.25)
for i,k in((0,90),(1,91)):F(ding((784,1046.5)[i],1.2),W(k)-.02,.18,(-.3,.3)[i],.5)
F(impact(82,.5),W(94),.3);[F(pop((392,523)[i]),W((95,96)[i]),.35,(-.5,.5)[i]) for i in(0,1)];F(impact(110,.25),W(100)+.05,.45,n='tampon')
battant(W(107)-.06);E.append([round(W(107)-.06,3),'lamelles']);F(pop(330),W(110)+.05,.3);F(scrib(.18),W(114),.4);F(impact(55,.8),W(115),.5,n='gratuit');F(ding(1318.5,.9),W(115)+.06,.2,0,.4)
F(whoosh(.35),W(116)-.2,.4);F(pop(440),W(124),.25);F(scrib(.4),W(131),.35,-.2,n='cercle');F(whoosh(.2),W(133)-.1,.2)
for i in range(6):F(click(3200+R.integers(600)),W(136)+(W(137)+.12-W(136))*(i+1)/6,.42,(i%3-1)*.15,n='frappe' if i==0 else '');F(knock(i),W(136)+(W(137)+.12-W(136))*(i+1)/6,.5,(i%3-1)*.2)
F(ding(1046.5,.5),W(137)+.22,.22);F(whoosh(.55,400,6000),W(138),.5,.3);F(tear(.14),W(143)-.02,.35);F(impact(65,.5),W(142)+.06,.35,n='MP');F(ding(1568,.7),W(145),.15,0,.4)
F(tear(.3),W(147)-.18,.55,n='transition');F(whoosh(.3,3000,500),W(147)-.05,.25);F(pop(260),W(147)+.25,.4,n='chapeau')
F(fade(sine(620,.5,760,.1)*ex(.5,.4)*.5+.3*np.sign(sine(622,.5,762,.1)),.02,.08),W(149)-.02,.2,.3,.1,'mirliton');F(impact(82,.4),W(153),.35)
F(click(900),W(154)-.06,.6,n='photo');F(whoosh(.5,2500,200),W(154)+.02,.5);F(crowd(1.6),W(154),.2,0,.2);[F(pop(300+R.integers(500)),W(154)+i*.03,.09,R.uniform(-.8,.8)) for i in range(20)];F(impact(73,.5),W(162),.35);F(impact(87,.4),W(168),.3)
t0=W(169)-.05;F(fade(sine(520,.7,70,.25)*.7,.002,.05),t0,.35,0,.1,'bug');F(buzz(.18),W(171),.16);F(crickets(1.15),t0+.45,.12,.4,.2,'criquets');F(pop(180),W(176),.35)
F(whoosh(.35,300,6000),W(178)-.2,.7,n='hop');F(impact(60,.6),W(178)+.08,.5);F(tear(.3),W(180)-.12,.5,n='transition');F(filt(whoosh(.5,500,90),700,'low'),W(180),.4)
d=mu['drop'][0];F(riser(.62)*.9,d-.66,.4,0,.1,'montée');F(whoosh(.45,200,9000),d-.46,.6);F(impact(41,1.5),d,.5,0,.2,'DROP');F(glass(.9),d,.16,0,.3)
for b in(4,8,12):F(whoosh(.3),d+b*BT-.24,.3,(-.4,.4,0)[b//4-1],n='coupe')
b=d+13.5*BT;F(whoosh(.25),b-.1,.4);F(impact(52,.9),b+.2,.6,n='horloge finale');[F(tick(i%2),b+.25+i*.05,.3) for i in range(11)];F(ding(1046.5,.8),b+.25+.6,.3,0,.3);F(scrib(.15),d+15*BT,.6,n='rature');F(impact(73,.3),d+15*BT+.1,.3)
# --- mixage : la voix commande, tout le reste se règle par rapport à elle
from scipy.ndimage import maximum_filter1d,uniform_filter1d
M=pyln.Meter(SR);exec(src[src.index('def limit('):src.index('mix=music+fx')])
L=lambda x:M.integrated_loudness(x);st=lambda v:np.stack([v,v],1)
v,_=sf.read(VOIX);v=np.concatenate([v,np.zeros(max(0,N-len(v)))])[:N]
for a,b,_ in P['segs']:   # chaque phrase au même niveau
    i,j=int(a*SR),int(b*SR);x=v[i:j];v[i:j]=x*min(10**((-16-L(st(x)))/20),40)
for _ in range(3):        # compression douce puis crêtes tenues : claire sur téléphone
    e=np.sqrt(np.maximum(filt(v**2,18,'low',1),1e-10));th=10**(-19/20);v=v*np.where(e>th,(e/th)**-.45,1);v=v*limit(st(v),.42)[:,0];v*=10**((-15-L(st(np.concatenate([v[int(a*SR):int(b*SR)] for a,b,_ in P['segs']]))))/20)
voix=st(v);voix=voix*limit(voix,.7)
ir=R.standard_normal((int(1.0*SR),2))*np.exp(-np.arange(int(1.0*SR))/SR/.25)[:,None];ir=filt(ir,[250,6500],'band');ir/=np.sqrt((ir**2).sum(0))
fx+=.5*np.stack([fftconvolve(wet[:,c],ir[:,c])[:len(fx)] for c in(0,1)],1);fx=filt(fx,35,'high')[:N];music=music[:N]
# niveaux voulus (LUFS) : solos -15, drop -11, lit sous la voix -31, bruitages sous la voix -25
g=np.ones(N);parle=np.zeros(N,bool)
for a,b,_ in P['segs']:parle[int(a*SR):int(b*SR)]=1
for n,(t,l) in mu.items():
    i,j=int(t*SR),min(N,int((t+l*BT)*SR)+(SR if n=='drop' else 0));g[i:j]=10**(((-10.6 if n=='drop' else -14.5)-L(music[i:j]))/20)
for a,b,_ in P['segs']:
    i,j=int(a*SR),int(b*SR);x=music[i:j];l=L(x);g[i:j]=min(10**((-31-l)/20),3) if np.isfinite(l) else 1
music=music*uniform_filter1d(g,int(.03*SR))[:,None]
pk=uniform_filter1d(parle.astype(float),int(.05*SR));cr=filt(fx,[700,4500],'band');fx=fx*limit(fx,.5);fx=(fx-cr*(.45*pk)[:,None])
for a,b,_ in P['segs']:
    i,j=int(a*SR),int(b*SR);l=L(fx[i:j]);fx[i:j]*=min(1,10**((-25.5-l)/20)) if np.isfinite(l) else 1
mix=voix+music+fx;gain=1
for _ in range(6):y=mix*gain;q=limit(y,10**(-1.6/20));gain*=10**((-14-L(y*q))/20)
q=limit(mix*gain,10**(-1.6/20))*gain;fin=mix*q
for n,x in(('mix',fin),('voix-seule',voix*q),('prod-seule',music*q),('bruitages-seuls',fx*q)):sf.write(f'{OUT}/{n}.wav',x,SR,subtype='PCM_24')
print('LUFS',round(L(fin),2),'TP',round(20*np.log10(np.abs(resample_poly(fin,4,1,axis=0)).max()),2),'réduction max',round(20*np.log10((q/gain).min()),1))
db=lambda x:20*np.log10(np.sqrt((x**2).mean())+1e-6);B=lambda x:filt(x,[300,4000],'band');pire=99
for a,b,_ in P['segs']:
    i,j=int(a*SR),int(b*SR);e=db(B(voix*q)[i:j])-db(B((music+fx)*q)[i:j]);pire=min(pire,e);print(f'voix {a:5.1f}-{b:5.1f}  {L((voix*q)[i:j]):6.1f} LUFS  devance le reste de {e:5.1f} dB')
for n,(t,l) in mu.items():
    i,j=int(t*SR),min(N,int((t+l*BT)*SR));print(f'{n:6s} {L(fin[i:j]):.1f} LUFS')
print('pire écart',round(pire,1));json.dump(E,open(OUT+'/evenements.json','w'),ensure_ascii=False)
