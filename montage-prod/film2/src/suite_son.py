# Bruitages du film entier, calés sur suite.js (exécuté par extrait_son.py avec FILM=1). L'extrait 5.70 → 10.87 est déjà dans extrait_son.py.
PLN=json.load(open(H+'/../plan.json'));w_=lambda i:PLN['mots'][i][0];mu_={a:t for a,t,_ in PLN['musique']};tX=mu_['drop'];tPm=mu_['peace'];tLd=mu_['lead'];tF=tX+15.25*BT;bb=lambda x:tX+x*BT
def voixfx(t0,t1,gain,st_=0,rev=(1.4,.45),dl=0,dst=0,a=.01,r=.04,coupe=None):
    global ef
    x=v*fen(t0,t1,a,r);y=ton(x[i_(t0):i_(t1)+SR//5],st_) if st_ else x[i_(t0):i_(t1)+SR//5]
    y=y.copy();o=i_(t0);n=int((rev[0]+1.5)*SR);buf=np.zeros(n);buf[:len(y)]=y;ir=salle(rev[0],rev[1],280,7500,.015);z=np.stack([fftconvolve(buf,ir[:,c])[:n] for c in(0,1)],1)*gain
    for k in range(1,dl+1):
        d=int(k*BT/2*SR);e=filt(buf,[260,5000/k**.5],'band')*.5*.65**(k-1);q_=.7*(-1)**k;z[d:]+=np.stack([e[:n-d]*np.cos((q_+1)*np.pi/4),e[:n-d]*np.sin((q_+1)*np.pi/4)],1)*1.41
    if dst:z[:len(y)]+=st(filt(np.tanh(y*6)*.15,[250,5000],'band'))*dst
    if coupe:m=int((coupe-t0)*SR);z[m:]=0;z[m-480:m]*=np.linspace(1,0,480)[:,None]
    z=z[:N-o];ef[o:o+len(z)]+=z
voixfx(w_(7),w_(8),.35,-12,(.8,.25),0,.45)          # p*** : grave et sale
voixfx(w_(23),w_(24),.34,0,(1.0,.3))                 # drums : grande pièce
voixfx(w_(60),w_(61),.3,0,(1.1,.35),1)
voixfx(w_(66),w_(67),.34,-5,(1.5,.5));voixfx(w_(68),w_(69),.36,-7,(1.6,.55));voixfx(w_(69),20.3,.4,-12,(1.2,.4),0,0,.01,.04,21.15) # de plus en plus « charmeur »… coupé net
voixfx(w_(80),w_(81)-.03,.34,0,(1.9,.6),3)          # envoie loin
voixfx(w_(94),w_(95),.3,7,(1.7,.55));voixfx(w_(115),w_(116),.28,0,(1.2,.4),1)
voixfx(w_(153),w_(154),.36,12,(1.6,.5));voixfx(w_(162),w_(164),.26,9,(.7,.2))
voixfx(w_(177),w_(178)-.05,.3,0,(.9,.3),3,0,.01,.03,w_(178)-.03);voixfx(w_(178),w_(180),.3,0,(.9,.3))
voixfx(w_(193),tX-.02,.45,0,(1.5,.5),0,0,.01,.03,tX)
# accroche
S('faller-1s-strong',.02,-15,0,.1,cale='debut',d=.17);S('boom-hit-strong',.17,-3);S('clang-1',.17,-8,0,.3,st_=-2);S('impactPlank_medium_003',.17,-7);[S('porcelain-5',.22+.07*i,-15-3*i,(-.5,.6,.2)[i],st_=i*3) for i in range(3)]
S('boom-hit-soft',w_(7),-8);S('pop-large-out',w_(7)+.02,-10,-.3,st_=4);S('pop-large-out',w_(7)+.05,-10,.3,st_=8)
h1=w_(9)+.11;S('whoosh-fast-medium',h1-.06,-14,-.4);S('props-book-close',h1,-5,-.3);S('porcelain-5',h1,-11,-.3,st_=5);S('spring-1',h1+.05,-18,-.3);[S('mechanical-latch-light',h1+.18+.13*i,-15,-.3,st_=6-3*(i%2)) for i in range(4)]
S('impactPlank_medium_000',w_(13)+.05,-11);S('whoosh-slow-medium',3.25,-17,.3,pan2=-.3)
for j,t in enumerate((w_(22)-.02,w_(23),w_(23)+.14,w_(23)+.27)):S('clang-1',t,-12+(j==3)*3,(-.4,.4)[j%2],.2,st_=(7,7,9,2)[j],d=.5);S('foley-plastic-touch',t,-8,(-.4,.4)[j%2],st_=5)
S('whoosh-fast-medium',5.2,-14,-.5,pan2=-.9);S('porcelain-3',5.42,-22,-.8)
# mélodie
S('spring-5',11.0,-17,.5,st_=3);S('whoosh-slow-medium',12.45,-15,-.5,pan2=.5)
for i,t in enumerate((w_(54)-.02,w_(55),w_(55)+.17)):S('foley-plastic-touch',t,-8,(-.2,.1,.3)[i]);S('clang-4',t,-20,st_=-4+i*3)
S('boom-hit-soft',w_(60),-7);S('pop-large-out',w_(60)+.03,-10,st_=6);S('transform-stretch',tLd-.12,-15)
for i,q_ in enumerate((0,1,2,2.5,3,3.5)):S('move-spring',tLd+q_*BT,-15,(-.5,0,.4,.1,.5,-.2)[i],st_=(0,2,4,5,7,9)[i],d=.3);S('foley-plastic-touch',tLd+q_*BT,-11,(-.5,0,.4,.1,.5,-.2)[i])
S('impactPlank_medium_002',17.03,-10)
# séduction puis malaise
S('whoosh-fast-soft',w_(63)+.18,-15);S('click-clip-firm',w_(63)+.27,-7,0);S('shimmer-medium-sparkle',w_(63)+.3,-22,.2,.3)
for i in range(4):S('creak1',18.0+.42*i,-20,.7-.08*i,st_=7-i,lp=5000)
S('bass-sub-drop-short',18.0,-12);S('foley-plastic-slide',19.3,-17,.5);S('creak3',20.28,-22,0,st_=4)
[S('opengrillon' if 0 else 'clock-tick',20.0+.36*i,-17,.3) if 0 else S('mechanical-latch-light',20.05+.36*i,-20,.3,.4,st_=8-4*(i%2)) for i in range(3)]
S('mechanical-switch-heavy',21.17,-4);S('foley-plastic-slide',21.3,-12,.6,pan2=.95,st_=4);S('spring-4',21.24,-16,.6)
S('click-clip-firm',w_(74)+.15,-9)
E5=w_(80);S('transform-inflate',E5-.12,-15);S('boom-hit-strong',E5,-3);S('pop-large-out',E5,-6,st_=-6);S('whoosh-fast-hard',E5+.05,-7,0,.2);S('porcelain-3',E5+.25,-13,-.6);S('props-book-close',E5+.13,-11,.5);S('porcelain-5',E5+.62,-21,-.9,.8,lp=2500);S('spring-1',E5+.1,-18,.3)
# Peace Melody
S('click-clip-firm',24.55,-11);S('reverse-whoosh-medium-soft',24.55,-15);S('shimmer-long-soft',24.58,-15,0,.4)
for i in range(2):S('transform-grow',25.5+.35*i,-17,(-.7,.7)[i])
for i in range(4):S('pop-large-bubble',w_(94)+.05+i*.11,-12,(-.6,.5,-.4,.6)[i],st_=2+i*3)
hc=w_(100)-.05;S('faller-1s-soft',hc-.24,-19,cale='debut',d=.24);S('porcelain-5',hc,-7,st_=2);S('clang-4',hc,-14,st_=-3);S('spring-2',hc+.12,-20)
S('transform-inflate',tPm+.2,-22,0,.4);S('porcelain-1',tPm+1.0,-28,.6,.6,st_=9)
# prix, téléphone
S('whoosh-fast-medium',w_(111)-.02,-14,.4);S('spring-3',w_(111)+.2,-17,.4);S('whoosh-fast-soft',w_(115)+.06,-13,.4,st_=4);S('tone-ding-high',w_(115)+.18,-12,.3,.3);S('pop-large-out',w_(115)+.1,-11,-.1,st_=6);S('swish-hard',33.28,-16,.3)
S('whoosh-fast-medium',33.55,-13,.8,pan2=.3);S('mechanical-latch-light',33.75,-10,.4);S('writing-marker-draw',w_(131)+.15,-13,.1,d=.5);S('foley-plastic-touch',w_(131)+.37,-13)
k0=w_(136);k1=w_(137)+.3
for i in range(6):t=k0+(k1-k0)*(i+.06)/6;S('keyboard-letter-firm',t,-7,.3,st_=i*.5);S('clang-4',t,-15,.2,st_=-6+i);S('impactPlank_medium_000',t,-17,.2,st_=5)
for i,n in enumerate((141,144,146)):S('notification-message-in-clear',w_(n),-13,.3,st_=i*2);S('pop-large-in',w_(n)+.05,-11,.1)
S('swish-hard',40.6,-15,.7)
# exceptionnel, petits beatmakers
S('boom-hit-soft',w_(149),-9);S('move-spin',w_(152)+.15,-10);S('whoosh-slow-medium',w_(152)+.25,-14,-.7,pan2=.7);S('clang-1',w_(152)+.68,-12,0,.2,st_=1);S('impactPlank_medium_003',w_(152)+.68,-9)
for base,off in((w_(160),.1),(w_(188),.1)):
    for i in range(7):S('pop-medium-bubble',base+off*i+.02,-12,(-.7,-.4,.4,.7,-.6,.6,0)[i],st_=(0,3,5,7,2,9,12)[i]);S('clang-4',base+off*i+.14,-19,(-.7,-.4,.4,.7,-.6,.6,0)[i],st_=4+i)
S('boom-hit-soft',w_(170),-10)
S('digital-glitch-clear',47.95,-15,d=.4);S('digital-power-down',48.1,-15,cale='debut',d=.75);syn(ronfle(.7),48.1,-27,n='ronflette')
hh=w_(178)+.05;S('whoosh-medium-hard',hh+.08,-6,.8,pan2=-.8)
for i in range(7):S('pop-4' if 0 else 'foley-plastic-touch',hh+.03+.045*i,-10,.7-.22*i,st_=6-i);S('clang-4',hh+.04+.045*i,-17,.7-.22*i,st_=6-i)
S('porcelain-3',hh+.75,-17,-.9,.4);S('impactPlank_medium_002',hh+.46,-9);S('whoosh-fast-medium',hh+.65,-15,-.5,pan2=.7)
# montée, drop, fin
S('riser-1s-strong',tX,-11,0,.1,cale='debut') if 0 else S('reverse-whoosh-long-strong',tX-.05,-9);S('foley-plastic-slide',51.25,-15,.6);S('squish-1',tX,-9,.3,st_=-3);S('mechanical-latch-heavy',tX,-6,.3);S('boom-hit-strong',tX,-5);S('impactGlass_heavy_003',bb(7.95),-13,.3,.3);S('whoosh-medium-hard',bb(7.9),-10);S('reverse-whoosh-medium-strong',bb(11.95),-10);S('whoosh-fast-hard',bb(3.95),-11,-.6,pan2=.6)
S('props-book-close',bb(12)+.16,-5,-.3);S('porcelain-5',bb(12)+.16,-9,-.3,st_=5);[S('mechanical-latch-light',bb(13)+.03*i,-10,-.3,st_=i) for i in range(5)];S('tone-ding-high',bb(13)+.2,-13,-.2)
S('pop-large-out',tF,-1,.4);S('pop-3',tF+.005,-8,.4);S('spring-5',tF+.06,-14,.6,st_=2);syn(ronfle(.14),tF,-17,.5);S('creak3',tF+.16,-22,0,st_=5)
