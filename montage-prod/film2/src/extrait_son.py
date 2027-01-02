"""Son de l'extrait 5.70 → 10.867 : voix avec effets mot par mot, vrais bruitages CC0, prod. usage : extrait_son.py dossier_f2 sortie.wav [dossier packs si 1re fois]"""
import json,sys,os,glob,shutil,subprocess,numpy as np,soundfile as sf,pyloudnorm as pyln
from scipy.signal import butter,sosfilt,fftconvolve,resample_poly
from scipy.ndimage import uniform_filter1d
SR=48000;BT=60/124;FILM=bool(os.environ.get('FILM'));A,B=(0,59.7667) if FILM else (5.70,10.8667);N=int((B-A)*SR);H=os.path.dirname(os.path.abspath(__file__));SD=H+'/../assets/son/';os.makedirs(SD,exist_ok=True)
D2,OUT=sys.argv[1:3];R=np.random.default_rng(3);M=pyln.Meter(SR)
filt=lambda x,f,k,o=2:sosfilt(butter(o,f,k,fs=SR,output='sos'),x,axis=0)
tE,tM,tV,tL,tD=6.38,7.44,8.08,8.66,8.9259;tY=tD+1.38*BT;tR=tD+2*BT;tP=tD+3.5*BT;BUL=[6.9,7.03,7.16]
v=sf.read(D2+'/voix-seule.wav')[0][int(A*SR):int(A*SR)+N].mean(1);mus=sf.read(D2+'/prod-seule.wav')[0][int(A*SR):int(A*SR)+N]
i_=lambda t:int(round((t-A)*SR))
def fen(t0,t1,a=.015,r=.03):
    e=np.zeros(N);i,j=max(0,i_(t0)),min(N,i_(t1));e[i:j]=1;n,m=int(a*SR),int(r*SR);e[i:i+n]*=np.linspace(0,1,n);e[j-m:j]*=np.linspace(1,0,m);return e
def ton(x,st):   # change la hauteur sans changer la durée
    sf.write('/tmp/_t.wav',x,SR);k=2**(st/12);subprocess.run(['ffmpeg','-v','error','-y','-i','/tmp/_t.wav','-af',f'asetrate={int(SR*k)},aresample={SR},'+(f'atempo={1/k}' if .5<=1/k<=2 else ''),'/tmp/_u.wav'],check=True);y=sf.read('/tmp/_u.wav')[0];return np.pad(y,(0,max(0,len(x)-len(y))))[:len(x)]
def salle(d,tau,lo=250,hi=7000,pre=.0):
    n=int(d*SR);r=R.standard_normal((n,2))*np.exp(-np.arange(n)/SR/tau)[:,None];r=filt(r,[lo,hi],'band');r/=np.sqrt((r**2).sum(0));return np.vstack([np.zeros((int(pre*SR),2)),r])
conv=lambda x,ir:np.stack([fftconvolve(x if x.ndim==1 else x[:,c],ir[:,c])[:N] for c in(0,1)],1)
st=lambda x:np.stack([x,x],1)
# ---------- VOIX : sec partout, un effet par mot qui le mérite
voix=st(v.copy());ef=np.zeros((N,2))
e=fen(6.33,6.76);x=v*e;sat=np.tanh(x*7)*.16;ef+=st(filt(sat,[250,5000],'band'))*.6                       # « enc*le » : ça sature un peu
e=fen(6.86,7.26);x=v*e;ef+=st(filt(ton(x,-12),900,'low'))*.75+st(filt(np.tanh(x*5)*.15,[700,2800],'band'))*.7  # « oreilles » : sa voix passe par le câble, doublée une octave dessous
e=fen(7.40,8.05,.02,.06);x=v*e;ir=salle(1.1,.42,500,9000);sh=conv(ton(x,12),ir)*.30+conv(ton(x,7),ir)*.10+conv(x,ir)*.20;k=int(.011*SR);ch=np.stack([np.roll(ton(x,.18),k),np.roll(ton(x,-.18),int(k*1.6))],1)*.28
magie=.8*(sh+ch)*fen(7.3,8.075,.01,.02)[:,None];ef+=magie                                                     # « magique » : halo large… coupé net avant « vraiment »
e=fen(8.63,8.925,.01,.02);x=v*e;ech=np.zeros((N,2));y=x.copy()                                              # « loin » : écho calé sur le tempo qui s'éloigne, puis réverb
for n in range(1,5):
    y=filt(ton(y,-.55),[260,5200/n**.55],'band');d=int(n*BT/2*SR);p=.75*(-1)**n;g=.62*.72**(n-1);z=np.zeros(N);z[d:]=y[:N-d];ech+=np.stack([z*np.cos((p+1)*np.pi/4),z*np.sin((p+1)*np.pi/4)],1)*1.41*g
loin=ech+conv(x,salle(1.9,.6,300,6500,.02))*.42+conv(ech,salle(1.2,.4,400,5000))*.25;loin*=(1-fen(tR-.05,B+1,.05,.01)[:,None]*.97)*.45
i0,i1=i_(tD+.0),i_(tR-.30);asp=loin[i0:i0+int(.42*SR)][::-1].copy();asp*=np.linspace(0,1,len(asp))[:,None]**1.6;j=i_(tR-.02)-len(asp);loin[j:j+len(asp)]+=asp*1.5  # l'écho revient à l'envers quand la tête est rappelée
ef+=loin
# ---------- BRUITAGES
fx=np.zeros((N+SR*3,2));wet=fx.copy();JR=[]
PK=sys.argv[3] if len(sys.argv)>3 else None
def son(n):
    f=glob.glob(SD+n+'.*')
    if not f:
        g=[q for q in glob.glob(PK+'/**/'+n+'.*',recursive=True)];assert g,n;shutil.copy(g[0],SD);f=glob.glob(SD+n+'.*')
    r=subprocess.run(['ffmpeg','-v','error','-i',f[0],'-f','f32le','-ac','1','-ar',str(SR),'-'],capture_output=True).stdout;x=np.frombuffer(r,np.float32).astype(float)
    e=np.sqrt(np.convolve(x**2,np.ones(480)/480,'same'));return x*(10**(-12/20)/e.max()),int(e.argmax())
def S(n,t,db,pan=0,rev=.08,st_=0,cale='pic',d=None,lp=None,hp=None,pan2=None,rv=False):
    x,k=son(n)
    if rv:x=x[::-1];k=len(x)-k
    if st_:q=2**(st_/12);x=np.interp(np.arange(0,len(x)-1,q),np.arange(len(x)),x);k=int(k/q)
    if d:x=x[:int(d*SR)]
    if lp:x=filt(x,lp,'low')
    if hp:x=filt(x,hp,'high')
    m=min(len(x)//3,int(.012*SR));x=x.copy();x[-m:]*=np.linspace(1,0,m);o=i_(t)-(k if cale=='pic' else 0)
    if o<0:x=x[-o:];o=0
    p=np.linspace(pan,pan if pan2 is None else pan2,len(x));y=np.stack([x*np.cos((p+1)*np.pi/4),x*np.sin((p+1)*np.pi/4)],1)*1.41*10**(db/20);y=y[:len(fx)-o];fx[o:o+len(y)]+=y;wet[o:o+len(y)]+=y*rev;JR.append((round(t,3),n))
def syn(x,t,db,pan=0,rev=.05,n='synthèse'):
    x=x*10**(db/20);o=max(0,i_(t));y=np.stack([x*np.cos((pan+1)*np.pi/4),x*np.sin((pan+1)*np.pi/4)],1)*1.41;y=y[:len(fx)-o];fx[o:o+len(y)]+=y;wet[o:o+len(y)]+=y*rev;JR.append((round(t,3),n))
T=lambda d:np.arange(int(d*SR))/SR;env=lambda x,a,r:x*np.minimum(1,np.minimum(np.arange(len(x))/SR/a,(len(x)-np.arange(len(x)))/SR/r))
# le jack rampe, regarde, recule, plonge
S('foley-plastic-slide',5.86,-15,.7,pan2=.4);S('creak1',6.06,-17,.5,st_=5);S('mechanical-ratchet-light',6.16,-19,.5,st_=4);S('transform-stretch',6.27,-13,.5,st_=3)
S('whoosh-fast-hard',tE-.03,-9,.6,pan2=.1);S('impactPlank_medium_000',tE,-9,.15);S('squish-1',tE+.01,-9,.25,st_=-3);S('mechanical-latch-heavy',tE+.02,-5,.2);S('boom-hit-soft',tE,-5);S('pop-large-out',tE+.05,-9,-.3,st_=5);S('pop-large-out',tE+.085,-9,.3,st_=9);S('spring-1',tE+.13,-17,-.2,st_=-2)
# ronflette de câble branché : le vrai « bzzz » que tout beatmaker connaît
def ronfle(d):t=T(d);return env(sum(a*np.sin(2*np.pi*50*h*t+h) for h,a in((1,.7),(2,.6),(3,.4),(5,.3),(7,.2),(11,.12),(17,.08)))*.35*(1+.25*np.sin(2*np.pi*9*t)),.01,.05)
syn(ronfle(.62),tE+.04,-19,.3,n='ronflette');S('digital-static',tE+.04,-21,.3,cale='debut',d=.3)
# trois bosses avalées : glou glou glou, de droite à gauche, chaque fois plus grave
for n,b in enumerate(BUL):S('pop-large-bubble',b-.05,-10,.7-.1*n,st_=4-2*n);S('pop-large-bubble',b+.06,-5,.25,st_=-3-3*n);S('boom-hit-soft',b+.06,-6,st_=n*-1.5);S('spring-5',b+.08,-19,-.1,st_=-4+2*n,d=.14)
# apesanteur
S('transform-inflate',tM+.18,-13,0,.35);S('shimmer-long-soft',tM,-13,-.2,.5);S('reverse-whoosh-short-soft',tM-.01,-13);[S('porcelain-1',tM+.12+.13*i,-22-i,(-.6,.6,-.3,.4)[i],.5,st_=(5,9,12,7)[i]) for i in range(4)]
# tout retombe d'un coup, puis le silence
S('whoosh-fast-soft',tV-.05,-15,st_=-4)
for i,(n,db,p) in enumerate((('props-book-close',-5,-.5),('porcelain-5',-10,-.6),('impactPlank_medium_002',-8,.1),('clang-4',-17,.5),('foley-plastic-touch',-8,.3))):S(n,tV+.02+.022*i,db,p)
S('porcelain-3',tV+.26,-25,-.6,st_=3)
# compression, départ, écran traversé
S('creak2',8.53,-17,.1,st_=-3);S('transform-stretch',8.60,-10,0,st_=-4);S('boom-hit-strong',tL,-4);S('pop-large-out',tL,-5,st_=-5);S('whoosh-medium-hard',tL+.13,-7,0,.3);S('faller-1s-strong',tL+.02,-15,0,.3)
S('impactGlass_heavy_001',tD-.01,-5,-.2,.3);S('impactGlass_heavy_003',tD+.05,-10,.5,.3);S('porcelain-3',tD+.22,-17,.4,.3);S('cinematic-metal-big',tD,-9,d=.8);S('whoosh-slow-medium',tD+.3,-14,-.6,pan2=.6)
# câble tendu : dzoing, puis rappel
def corde(d,f):t=T(d);return env(np.tanh(2.2*np.sin(2*np.pi*np.cumsum(f*(1+.35*np.exp(-t*14)+.03*np.sin(2*np.pi*23*t)))/SR))*np.exp(-t*7)*(1+.4*np.sin(2*np.pi*23*t)),.001,.05)
syn(corde(.34,92),tY,-10,.25,.2,'câble tendu');S('spring-4',tY,-12,.3,st_=-5);S('mechanical-latch-heavy',tY,-9,.3)
S('reverse-whoosh-medium-strong',tR-.04,-8,.3,pan2=0);S('move-zoom-in',tR-.03,-13)
# atterrissage : le bronze sonne comme une cloche
S('boom-hit-strong',tR,-3);S('clang-1',tR,-7,0,.35,st_=-3);S('impactBell_heavy_002',tR+.005,-11,.1,.3);S('impactPlank_medium_003',tR,-6);S('porcelain-2',tR+.1,-16,.6);S('porcelain-5',tR+.16,-15,-.6);S('pop-large-out',tR+.05,-11,-.3,st_=7);S('pop-large-out',tR+.08,-11,.3,st_=3);S('digital-power-up',tR+.1,-16,0,d=.45)
for k in range(3):S('clang-4',tR+.24+.11*k*(1-.12*k),-17-4*k,.2,st_=-5)
# le jack ressort : ploc
S('transform-stretch',tP-.07,-14,.3,st_=7);S('pop-large-out',tP,-3,.4);S('pop-3',tP+.005,-9,.4);S('spring-5',tP+.06,-15,.6,st_=2);syn(ronfle(.16),tP,-17,.5);S('foley-plastic-touch',tP+.2,-10,.7)
if FILM:exec(open(H+'/suite_son.py').read())
w=wet[:N];fx=fx[:N]+conv(w,salle(.7,.16,300,8000))*.9;fx=filt(fx,32,'high')
# ---------- MIXAGE : la voix garde son niveau, les bruits s'effacent sous elle
def limit(x,th):
    from scipy.ndimage import minimum_filter1d
    up=np.abs(resample_poly(x,4,1,axis=0)).max(1).reshape(-1,4).max(1);g=np.minimum(1,th/np.maximum(up,1e-9));L=int(.004*SR);return uniform_filter1d(minimum_filter1d(g,2*L+1),L)[:,None]
ev=np.sqrt(np.maximum(filt(v**2,12,'low',1),0));p=np.clip(ev/np.percentile(ev[:i_(tD)],80),0,1);p=uniform_filter1d(p,int(.03*SR));p[i_(tD):i_(tD)+int(1.9*SR)]=0
cr=filt(fx,[600,4500],'band');fx=fx-cr*(.5*p)[:,None];fx*=(1-.38*p)[:,None];fx*=.62
j=i_(tD);duk=np.ones(N);duk[j:j+int(1.93*SR)]=.8;ef*=duk[:,None]
if len(sys.argv)>4:ef*=0
if FILM:mus=mus.copy();z=i_(tF);mus[z:]=0;mus[z-96:z]*=np.linspace(1,0,96)[:,None]
mix=voix*limit(voix,.7)+ef+fx+mus*.97
for _ in range(5):q=limit(mix,10**(-1.6/20))
fin=mix*q
if FILM:
    for n,x in(('voix',(voix+ef)*q),('prod',mus*.97*q),('bruitages',fx*q)):sf.write(OUT[:-4]+f'-{n}-seule.wav',x,SR,subtype='PCM_24')
n=int(.004*SR);fin[:n]*=np.linspace(0,1,n)[:,None];n=int(.03*SR);fin[-n:]*=np.linspace(1,0,n)[:,None]
sf.write(OUT,fin,SR,subtype='PCM_24')
db=lambda x:20*np.log10(np.sqrt((x**2).mean())+1e-7);b=lambda x:filt(x,[300,4000],'band')
print('LUFS',round(M.integrated_loudness(fin),1),'crête',round(20*np.log10(np.abs(resample_poly(fin,4,1,axis=0)).max()),2),'limiteur',round(20*np.log10(q.min()),1))
for n,a,c in(('on a envie',5.72,6.33),('enc*le',6.33,6.75),('oreilles',6.86,7.24),('que ce soit',7.22,7.42),('magique',7.42,8.05),('vraiment',8.08,8.25),('on veut',8.25,8.63),('loin',8.64,8.92)):
    s=slice(i_(a),i_(c));print(f'{n:12s} voix devant bruits {db(b(voix)[s])-db(b(fx+mus)[s]):5.1f} dB, effet de voix {db(b(ef)[s])-db(b(voix)[s]):6.1f} dB')
if FILM:
    PLS=json.load(open(H+'/../plan.json'));d=[(round(db(b(voix)[int(x*SR):int(y*SR)])-db(b(fx+mus)[int(x*SR):int(y*SR)]),1),x) for x,y,_ in PLS['segs']];print('voix devant, par phrase',d);print({n:round(M.integrated_loudness(fin[int(t*SR):int((t+l*BT)*SR)]),1) for n,t,l in PLS['musique']})
print('solo',round(M.integrated_loudness(fin[i_(tD):i_(tR)]),1),round(M.integrated_loudness(fin[i_(tR):]),1),' echo/prod',round(db(b(ef)[i_(tD):i_(tR)])-db(b(mus)[i_(tD):i_(tR)]),1),' fx/prod',round(db(fx[i_(tD):])-db(mus[i_(tD):]),1));print(len(JR),'sons')
