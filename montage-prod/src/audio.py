"""Bande-son : prod réelle (capture FL Studio) + bruitages 100 % synthétisés. Temps en beats, 124 BPM."""
import numpy as np, soundfile as sf, sys, json
from scipy.signal import butter,sosfilt,fftconvolve,resample_poly
import pyloudnorm as pyln
SR=48000;BT=60/124;N=int(120*BT*SR);OUT=sys.argv[2];rec,_=sf.read(sys.argv[1])
R=np.random.default_rng(7)
s=lambda b:int(round(b*BT*SR))
def filt(x,f,k,o=2):return sosfilt(butter(o,f,k,fs=SR,output='sos'),x,axis=0)
music=np.zeros((N+SR*4,2));fx=np.zeros((N+SR*4,2));wet=np.zeros((N+SR*4,2))
def put(bus,x,b,g=1,pan=0,rev=0,off=0):
    if x.ndim==1:x=np.stack([x*np.cos((pan+1)*np.pi/4),x*np.sin((pan+1)*np.pi/4)],1)*1.414
    i=s(b)+int(off*SR);x=x[:max(0,len(bus)-i)];bus[i:i+len(x)]+=x*g
    if rev:wet[i:i+len(x)]+=x*g*rev
def fade(x,a=.004,r=.02):
    x=x.copy();n=int(a*SR);m=int(r*SR);e=np.ones(len(x));e[:n]=np.linspace(0,1,n);e[-m:]*=np.linspace(1,0,m);return x*(e[:,None] if x.ndim>1 else e)
def seg(t0,b0,nb,tail=0):
    a=int((t0+b0*BT)*SR);return rec[a:a+s(nb)+int(tail*SR)]
FULL,DRUM,PM,OM=101.442,14.315,58.307,34.379
# ---------------- PROD ----------------
def sweep(x,f0,f1):   # passe-bas mobile
    o=np.zeros_like(x);B=2048;w=np.hanning(B*2)[:,None];pad=np.vstack([x,np.zeros((B*2,2))])
    for i in range(0,len(x),B):
        f=f0*(f1/f0)**(i/len(x));o2=filt(pad[max(0,i-4096):i+2*B],min(f,20000),'low')[-2*B:]
        o2=o2[:len(w)]*w[:len(o2)];e=min(len(o),i+len(o2));o[i:e]+=o2[:e-i]
    return o
def stop(x,d):        # arrêt de bande
    n=int(d*SR);ph=np.cumsum(np.linspace(1,0,n)**1.3);i=ph.astype(int);return x[np.minimum(i,len(x)-1)]*np.linspace(1,.2,n)[:,None]
GF=.30
def phone(x):return x-.5*filt(x,85,'low',1)+.55*filt(x,1800,'high',1)   # moins de sub, plus de présence sur téléphone
_seg=seg
def seg(t0,b0,nb,tail=0):return phone(_seg(t0,b0,nb,tail)) if t0 in(FULL,DRUM) else _seg(t0,b0,nb,tail)
put(music,fade(seg(FULL,0,4),.001,.003),0,GF*.9);put(music,stop(seg(FULL,4,2),.42),4,GF*.8)
put(music,fade(seg(OM,0,3.9),.004,.3),8.4,.8,rev=.5)
put(music,fade(seg(PM,0,14),.002,.12),12,.44)
pmloop=np.vstack([seg(PM,0,16)]*3)
put(music,fade(pmloop[:s(8)],.002,.01),40,.36)
d=seg(DRUM,0,24);put(music,fade(filt(d[:s(8)],170,'high',4),.001,.005),40,.55)
put(music,fade(sweep(pmloop[s(8):s(12)],9000,350),.002,.25),48,.4)
put(music,fade(pmloop[:s(8)],.002,.01),52,.2);put(music,fade(d[:s(8)],.0005,.01),52,.36)
q=filt(pmloop[s(8):s(8)+s(8)],420,'low');put(music,fade(q,.1,.15),60,.30)
put(music,fade(sweep(pmloop[:s(2)],300,9000),.05,.005),68,.55)
put(music,fade(seg(FULL,0,24),.0005,.004),88,GF*1.75)
# ---------------- SYNTHÈSE ----------------
T=lambda d:np.arange(int(d*SR))/SR
nz=lambda d:R.standard_normal(int(d*SR))
def sine(f,d,f1=None,tau=None):
    t=T(d);fr=f if f1 is None else f1+(f-f1)*np.exp(-t/(tau or d/4));return np.sin(2*np.pi*np.cumsum(np.broadcast_to(fr,t.shape))/SR)
ex=lambda d,tau:np.exp(-T(d)/tau)
def click(f=2500,g=1):return fade(filt(nz(.03),[f*.7,f*1.5],'band')*ex(.03,.004)+.5*sine(f*.5,.03)*ex(.03,.006),.0005,.005)*g
def whoosh(d=.45,lo=300,hi=5000,up=True):
    x=nz(d);o=np.zeros(len(x));B=512
    for i in range(0,len(x),B):
        p=i/len(x);p=p if up else 1-p;f=lo*(hi/lo)**p
        o[i:i+B]=filt(x[max(0,i-B):i+B],[f*.6,min(f*1.7,20000)],'band')[-len(x[i:i+B]):]
    k=.78;t=np.linspace(0,1,len(x));e=np.where(t<k,(t/k)**2.2,((1-t)/(1-k))**1.3);return o*e*.9
def impact(f=70,d=1.0,br=1):
    a=filt(nz(.05),[900,9000],'band')*ex(.05,.008);b=np.tanh(2.2*sine(f*3,d,f,.035)*ex(d,.22));c=filt(nz(d),[90,1400],'band')*ex(d,.13)
    b=b.copy();b[:len(a)]+=a*br;return fade(b*.8+c*.55,.0005,.08)
def knock(v=0):       # balai contre plafond, accordé Do/Sol
    f=[130.8,130.8,196.][v%3]*(1+.01*R.standard_normal());d=.28
    return fade(sine(f*1.5,d,f,.012)*ex(d,.055)+.5*sine(f*2.76,d)*ex(d,.02)+.45*filt(nz(d),[500,2600],'band')*ex(d,.012),.0005,.03)
def snare(i):         # 47 presque identiques
    f=185*(1+.018*np.sin(i*2.1));d=.24
    return fade(np.tanh(1.6*(.7*sine(f*1.7,d,f,.012)*ex(d,.05)+.9*filt(nz(d),[1500+20*(i%9),9500],'band')*ex(d,.06+.002*(i%7)))),.0005,.03)
def tear(d=.4):
    n=int(d*SR);g=np.repeat(R.random(n//90+1)**3,90)[:n];return fade(filt(nz(d)[:n]*g,[1400,9000],'band')*1.6,.003,.05)
def ding(f=1046.5,d=1.1):return fade(sum(a*sine(f*r,d)*ex(d,t) for a,r,t in[(1,1,.35),(.5,2.76,.12),(.25,5.4,.05)]),.0005,.1)*.5
def pop(f=420):return fade(sine(f,.11,f*2.3,.03)*ex(.11,.03),.001,.02)
def boing(f=130,d=.55):t=T(d);return fade(np.tanh(2*np.sin(2*np.pi*np.cumsum(f*(1+.55*np.sin(2*np.pi*(13-9*t)*t)*np.exp(-t*4)))/SR))*ex(d,.16),.001,.05)*.5
def tick(v=0):return fade(filt(nz(.05),[2200+700*v,5200],'band')*ex(.05,.004)+.3*sine(1750+500*v,.05)*ex(.05,.007),.0003,.01)
def scrib(d=.35):t=T(d);return fade(filt(nz(d),[1800,6500],'band')*(.25+np.abs(np.sin(2*np.pi*11*t))**2),.01,.03)*.7
def glass(d=1.2):
    o=filt(nz(d),[3000,14000],'band')*ex(d,.09)
    for _ in range(38):
        i=int(R.random()**2*.7*d*SR);f=R.uniform(2200,9500);g=sine(f,.22)*ex(.22,.04)*R.uniform(.1,.4);e=min(len(o),i+len(g));o[i:e]+=g[:e-i]
    return fade(o,.0005,.1)*.7
def voice(syl,f0,f1=None,g=1):   # charabia : dent de scie + formants mobiles
    V={'a':(750,1250),'o':(450,850),'e':(500,1800),'i':(300,2200),'u':(320,750),'m':(250,900)};o=[]
    for k,(v,d,p) in enumerate(syl):
        t=T(d);f=f0*p*(1+.02*np.sin(2*np.pi*6*t))*(1-.10*t/d);ph=np.cumsum(f)/SR;src=2*(ph%1)-1+.08*nz(d);y=0
        for F,a in zip(V[v],(1,.6)):y=y+a*filt(src,[F*.82,F*1.2],'band')
        o.append(fade(y*np.minimum(1,t/.02),.005,.035));o.append(np.zeros(int(.018*SR)))
    x=np.concatenate(o);return g*np.tanh(x*2.2)*.6
def riser(d):
    t=T(d);p=t/d;x=whoosh(d,200,9000)*.0;f=130.8*2**(p*2);to=np.sign(np.sin(2*np.pi*np.cumsum(f)/SR))*.14
    n=filt(nz(d),[700,12000],'band')*p**2*.5;gate=.55+.45*np.sign(np.sin(2*np.pi*np.cumsum(2/BT*2**np.floor(p*3))/SR));return fade((filt(to,3000,'low')*p+n)*(gate),.01,.004)
def buzz(d=.5):t=T(d);return fade(np.tanh(3*(np.sign(np.sin(2*np.pi*98*t))+np.sign(np.sin(2*np.pi*103.8*t)))*.3),.002,.02)*.5
def fly(d):t=T(d);f=205+28*np.sin(2*np.pi*.9*t)+14*np.sin(2*np.pi*3.7*t);return fade(filt(2*((np.cumsum(f)/SR)%1)-1,[300,3600],'band')*(.5+.5*np.sin(2*np.pi*.55*t+1)),.2,.1)*.35
def rattle(d):
    o=np.zeros(int(d*SR))
    for b in np.arange(0,d-.06,.047):i=int((b+R.uniform(0,.012))*SR);g=filt(nz(.05),[2500,7500],'band')*ex(.05,.006)*R.uniform(.3,1);o[i:i+len(g)]+=g
    return o
def crickets(d):t=T(d);return sine(4350,d)*(np.sin(2*np.pi*27*t)>0)*np.clip(np.sin(2*np.pi*1.05*t)*4,0,1)*.5
def crowd(d):
    x=nz(d);return fade(sum(filt(x,[f*.85,f*1.15],'band') for f in(600,1100,2400)),.25,.5)
E=[]
LV=lambda b:.62 if 28<=b<40 else .55 if 77.9<=b<80 else .8 if 8<=b<12 else 1
def F(x,b,g,pan=0,rev=.0,off=0,n=''):put(fx,x,b,g*LV(b),pan,rev,off);E.append([round(b,3),n])
# accroche
F(impact(65),0,.55,n='impact titre');F(impact(98,.5),2,.22);F(impact(65,.7),3,.35);F(click(1200),4,.5)
F(scrib(.5),5,.45,.3,n='gribouillis');F(pop(300),5.9,.3)
rw=np.concatenate([tick(i%2)[:int(SR*max(.022,.05-i*.001))] for i in range(40)]);F(rw,6.05,.5,n='rembobinage');F(whoosh(.9,4000,300),6.1,.35)
F(impact(82,.5),8,.35,n='réveil');F(tick(),8.5,.3);F(tick(1),9,.3);F(whoosh(.25),8.7,.2);F(boing(220,.35),9,.2)
for b in(9.5,9.75,10.1):F(click(3800),b,.3,.2)
F(ding(1046.5),10.5,.35,.1,.4,n='ampoule');F(ding(1568),10.56,.25,.1,.4);F(voice([('o',.12,1),('o',.3,1.35)],150),10.75,.5)
F(tear(.42),11.35,.8,n='déchirure');F(whoosh(.4),11.3,.4)
# mélodie
F(impact(65,.5),12,.22)
for k,b in enumerate((14,16,20,22,24)):F(pop(523*[1.19,.89,1,1.19,.89][k]),b,.16,(k%3-1)*.4)
F(scrib(.25),13,.16);F(tear(.3),19.75,.6);F(whoosh(.35),19.5,.3)
for b in(20.5,21.1,21.6,22.0,22.3,22.6,22.9,23.2,23.5):F(pop(700+R.integers(300)),b,.16,R.uniform(-.5,.5),.3)
F(voice([('u',.35,1),('u',.25,1.15),('u',.5,.9)],175),21,.28);F(filt(whoosh(.9,200,900),1500,'low'),23.2,.7,n='larmes');F(fade(sine(900,.16,1300,.05)*ex(.16,.08)),24.5,.3)
def toc(bs,g=.62):
    for i,b in enumerate(bs):F(knock(i),b,g,0,.12,n='TOC')
F(whoosh(.3,300,3000),25.5,.4);toc((26,26.5,27));F(voice([('e',.1,1),('i',.12,1.25),('i',.28,1.5)],245),27.2,.6)
# caisses claires
F(impact(82,.5),28,.4,n='réveil');F(whoosh(.5),28.6,.3)
for i in range(24):F(click(1500+60*i),29+i/12,.16+.006*i,(i%5-2)*.25)
F(impact(65,.4),31,.0)
for i,b in enumerate((31.5,33.5,35.5)):F(snare(i*17),b,.62,0,.1,n='caisse claire');F(voice([('m',.16,[1,.95,.8][i]),('m',.24,[.85,1.1,.7][i])],130),b+.75,.4)
for i in range(10):F(snare(i*4),37.25+i/8,.34+.015*i,(i%2-.5)*.6)
F(scrib(.12),38.6,.2);F(ding(783.99,.8),39,.45,0,.3);F(voice([('a',.13,1),('a',.25,1.2)],140),39.3,.45)
F(tear(.35),39.5,.6)
# batterie
for b in(42,43,44,14,16,18):F(whoosh(.28),b,.16,off=-.2)
for b in(56,57):F(voice([('a',.2,1.2)],250),b,.3);F(boing(150,.35),b,.16)
F(impact(65,.6),40,.3);toc((45,45.5,46),.5);F(whoosh(.3),44.5,.25);F(whoosh(.25,300,4000),46.6,.25);F(voice([('o',.12,1),('o',.28,1.5)],150),47,.5)
# basse
F(whoosh(.3),47.8,.3);F(tick(1),49.5,.5);F(click(1900),50.5,.9,n='clic bouton')
F(impact(44,1.6),52,.5,n='808');F(glass(.9),52.1,.25,.4)
F(rattle(3.7),52,.2,-.2)
for b in(54,55.5,57,58.5):F(glass(.5),b,.1,R.uniform(-.8,.8));F(boing(98,.4),b,.14)
F(whoosh(.4),55.5,.3,off=-.3);F(scrib(1.2),57.9,.18,.3)
F(click(800),60,.5)
# dernier réglage
F(crickets(7.9*BT),60.1,.07,.4)
for b in range(60,68):F(tick(b%2),b,.28)
for i,b in enumerate((61,64,65,66)):F(impact(82,.25),b,.14);F(click(2600),b+.5,.55);F(voice([('u',.08,1),('e',.09,1),('o',.14,.9)],[140,125,112,95][i]),b+.05,.33)
# export
for i in range(16):F(tick(1),68+i/8,.1+.015*i)
F(ding(523.25,.3),70,.3,n='99 %');F(fly(4.6*BT),70.4,.55,.3,n='mouche')
F(boing(70,.5),72,.10);F(fade(sine(300,.3,160,.1)*ex(.3,.12)),73,.2);F(tick(),74.2,.25)
F(ding(1046.5,.9),75,.5,0,.3);F(ding(1568,.7),75.25,.35,0,.3)
F(buzz(.5),76,.5,n='erreur')
F(snare(3),77.25,.5,.2)
for i in range(44):F(snare(i),77.9+2.0*(i/44)**.75,.17+.004*i,R.uniform(-.9,.9))
F(impact(41,1.8),79.5,.7,0,.3,n='crash');F(glass(1.3),79.5,.6,0,.3);F(tear(.4),79.4,.5)
F(fade(sine(440,.7,40,.25)*ex(.7,.3)),79.75,.3)
# noir
F(pop(600),80.9,.12);F(pop(560),81.4,.12);F(voice([('a',.2,1),('a',.5,.75)],120),82.1,.35)
toc((84,84.5,85),0.68);toc((86,86.5,87),0.68);toc((87.25,87.5),.78)
r=riser(2.75*BT);F(r,85,.5,n='montée')
# drop
F(impact(43.65,2.2),88,.8,0,.15,n='DROP');F(glass(1.2),88,.35,0,.2)
F(crowd(6*BT),88.5,.16);F(crowd(8*BT),104,.2)
def cym(d=1.8):return fade(filt(nz(d),4500,'high')*ex(d,.5),.001,.2)
for b in(88,96,104):F(cym(),b,.28)
for b in(92,96,100,104):F(whoosh(.35),b,.30,(-1)**int(b/4)*.3,off=-.28)
for b in range(104,108):F(impact(87,.25),b,.16)
F(tear(.3),99.6,.3)
# fin
F(impact(41,1.5),112,.0);F(filt(whoosh(1.2,2000,200),2500,'low'),112,.2);F(tick(),112.9,.2);F(boing(160,.4),113.3,.12);F(pop(500),113.9,.15)
F(voice([('o',.14,1),('e',.1,1.1),('o',.34,.85)],235),114.5,.75,n='voisine')
F(ding(1046.5,.6),115.75,.3,0,.4);F(ding(1318.5,.6),116,.3,0,.4);F(voice([('u',.08,1),('e',.09,1),('o',.18,1.1)],140),117,.5)
F(tick(),118,.4);F(tick(1),118.5,.4);F(tick(),119,.4);F(click(1900),119.5,.9,n='clic final')
# ---------------- MIX ----------------
ir=R.standard_normal((int(1.1*SR),2))*np.exp(-np.arange(int(1.1*SR))/SR/.28)[:,None];ir=filt(ir,[250,6500],'band');ir/=np.sqrt((ir**2).sum(0))
rv=np.stack([fftconvolve(wet[:,c],ir[:,c])[:len(fx)] for c in(0,1)],1);fx+=rv*.5
duck=np.ones(N+SR*4)
def dk(a,b,g,r=.06):
    i,j=s(a),s(b);n=int(r*SR);duck[i:j]=np.minimum(duck[i:j],g);duck[i-n:i]=np.minimum(duck[i-n:i],np.linspace(1,g,n));duck[j:j+n]=np.minimum(duck[j:j+n],np.linspace(g,1,n))
dk(45,46.3,.6);dk(47,47.8,.6)
music*=duck[:,None]
fx=filt(fx,35,'high');music,fx=music[:N],fx[:N]
def limit(x,th):
    up=np.abs(resample_poly(x,4,1,axis=0)).max(1).reshape(-1,4).max(1);g=np.minimum(1,th/np.maximum(up,1e-9))
    from scipy.ndimage import minimum_filter1d,uniform_filter1d
    L=int(.004*SR);g=uniform_filter1d(minimum_filter1d(g,2*L+1),L);return g[:,None]
mix=music+fx;M=pyln.Meter(SR);gain=1
for _ in range(6):
    y=mix*gain;g=limit(y,10**(-1.6/20));gain*=10**((-14-M.integrated_loudness(y*g))/20)
g=limit(mix*gain,10**(-1.6/20))*gain
fin=mix*g
for n,x in(('mix',fin),('prod-seule',music*g),('bruitages-seuls',fx*g)):sf.write(f'{OUT}/{n}.wav',x,SR,subtype='PCM_24')
tp=20*np.log10(np.abs(resample_poly(fin,4,1,axis=0)).max());print('LUFS',round(M.integrated_loudness(fin),2),'TP',round(tp,2),'gain red max dB',round(20*np.log10((g/gain).min()),1))
for n,a,b in [('accroche',0,4),('idee',8,12),('melodie',12,25),('toc',26,28),('snares',31,39),('batterie',40,48),('basse',52,60),('dernier',60,68),('99%',70,75),('crash',77,80),('noir',80,84),('toc2',84,88),('drop',88,112),('fin',112,120)]:
    y=fin[s(a):s(b)];print(f'{n:9s} LUFS {M.integrated_loudness(y):6.1f}  musique {20*np.log10(np.sqrt(((music*g)[s(a):s(b)]**2).mean())+1e-6):6.1f}  fx {20*np.log10(np.sqrt(((fx*g)[s(a):s(b)]**2).mean())+1e-6):6.1f}')
json.dump(E,open(f'{OUT}/evenements.json','w'),ensure_ascii=False)
