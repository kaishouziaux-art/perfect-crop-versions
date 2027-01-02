"""Contrôle : synchro image/son aux impacts, texte noir, niveaux. usage: verif.py video.mp4"""
import subprocess,sys,numpy as np
f=sys.argv[1];BT=60/124
v=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-vf','scale=54:96,format=gray','-f','rawvideo','-'],capture_output=True).stdout,np.uint8).reshape(-1,96*54).astype(float)
a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar','48000','-f','f32le','-'],capture_output=True).stdout,np.float32)
d=np.abs(np.diff(v,axis=0)).mean(1);e=np.sqrt(np.array([(a[i:i+96]**2).mean() for i in range(0,len(a)-96,96)])+1e-10)
print('images',len(v),'audio s',len(a)/48000)
bad=0
for n,b in [('idée',10.5),('TOC',26),('réveil',28),('TAC 1',31.5),('TAC 2',33.5),('basse',52),('100%',75),('erreur',76),('noir',79.5),('TOC noir',84),('TOC',86.5),('DROP',88),('zoom',96),('titre',100.5),('coupe',105),('coupe',106),('MONTE',114.5)]:
    t=b*BT;k=int(t*60);w=range(k-3,k+5);vi=(max(w,key=lambda i:d[i])+1)/60
    j=int(t*500);lo=max(0,j-25);s=np.log(e[lo+3:j+25])-np.log(e[lo:j+22]);ai=(lo+int(np.argmax(s))+2)/500
    dv=(vi-t)*60;da=(ai-t)*60;bad+=abs(dv-da)>1.5;print(f'{n:9s} image {dv:+.1f}  son {da:+.1f}  (images à 60 i/s)')
print('écarts > 1 image :',bad,'| luminosité moyenne min/max hors noir',round(v.mean(1)[:2290].min(),1),round(v.mean(1).max(),1))
