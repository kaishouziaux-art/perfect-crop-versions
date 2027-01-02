"""Montage de la voix (coupes serrées, vitesse x1,05 sans changer la hauteur) + plan de musique. -> voix.wav, plan.json"""
import numpy as np,soundfile as sf,json,sys,subprocess
from scipy.signal import butter,sosfilt
SR=48000;BT=60/124;BAR=4*BT;SP=1.07;rec,_=sf.read(sys.argv[1]);W=json.load(open(sys.argv[2]));OUT=sys.argv[3]
v=rec.mean(1)
# (nom, début, fin) dans la capture ; '*' = musique seule pendant n temps
EDL=[('v',4.66,7.74),('v',7.84,14.30),('*drums',4),('v',29.34,32.42),('v',32.82,34.30),('*lead',4),('v',43.26,44.45),('v',44.84,47.75),('v',49.20,51.78),('v',52.12,55.36),('v',55.62,58.28),('*peace',4),('v',73.30,79.37),('v',79.62,82.16),('v',82.42,84.48),('v',85.16,88.12),('v',90.00,93.88),('v',94.20,95.98),('v',97.82,100.86),('*drop',16)]
def sp(x):
    sf.write(OUT+'/_a.wav',x,SR);subprocess.run(['ffmpeg','-v','error','-y','-i',OUT+'/_a.wav','-af',f'atempo={SP}',OUT+'/_b.wav'],check=True);return sf.read(OUT+'/_b.wav')[0]
t=0;out=np.zeros(SR*75);words=[];vu=set();mus=[];segs=[]
for e in EDL:
    if e[0]=='v':
        x=v[int(e[1]*SR):int(e[2]*SR)].copy();n=int(.012*SR);x[:n]*=np.linspace(0,1,n);x[-n:]*=np.linspace(1,0,n);x=sp(x);i=int(t*SR);out[i:i+len(x)]+=x
        for a,b,w,p in W:
            if b>e[1]+.04 and a<e[2]-.02 and (a,w) not in vu:
                vu.add((a,w));words.append([round(t+max(0,a-e[1])/SP,3),round(t+(min(b,e[2])-e[1])/SP,3),w.strip()])
        segs.append([round(t,3),round(t+len(x)/SR,3),e[1]]);t+=len(x)/SR
    else:mus.append([e[0][1:],round(t,4),e[1]]);t+=e[1]*BT
out=out[:int((t+.35)*SR)]
f=lambda x,c,k,o=2:sosfilt(butter(o,c,k,fs=SR,output='sos'),x)
x=f(out,95,'high',4);x=x+.5*f(x,[2500,6500],'band')-.25*f(x,[250,450],'band')
env=np.sqrt(f(x**2,12,'low',1).clip(1e-12));th=10**(-30/20);g=np.where(env>th,(env/th)**(-.62),1);gate=np.clip((20*np.log10(env+1e-9)+62)/10,.05,1);x=x*g*gate
x/=np.abs(x).max()/.7;sf.write(OUT+'/voix.wav',x,SR)
e=np.sqrt(f(x**2,14,'low',1).clip(0));a=e[::SR//60];a=np.clip(a/np.percentile(a,95),0,1)
json.dump(dict(duree=round(t+.35,3),mots=words,musique=mus,segs=segs,amp=[round(float(q),3) for q in a]),open(OUT+'/plan.json','w'),ensure_ascii=False)
print('durée',t+.35);print(mus);print(' '.join(f'{w[2]}@{w[0]}' for w in words))
