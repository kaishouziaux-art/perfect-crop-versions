"""Fabrique les pièces du film : statues à mâchoire découpée, bords déchirés, papiers, lune, fusée. usage: pieces.py <scratch>"""
import numpy as np,sys,os
from PIL import Image,ImageDraw,ImageFilter
from scipy.ndimage import gaussian_filter as G,binary_dilation,distance_transform_edt as dt,zoom
S=sys.argv[1]+'/';A=os.path.dirname(os.path.abspath(__file__))+'/../assets/';R=np.random.default_rng(4)
def bruit(h,w,s):
    n=G(R.standard_normal((h//2+1,w//2+1)),s/2);n=np.asarray(Image.fromarray(n.astype('f4')).resize((w,h),3));return (n-n.mean())/n.std()
def dechire(al,r=13,pad=0):
    h,w=al.shape;d=dt(al<.5);b=d<(r+5*bruit(h,w,14)+1.8*bruit(h,w,2.5));return b
M={'bronze':[(185,668),(290,692),(360,696),(420,690),(600,640),(585,735),(500,800),(420,822),(320,815),(232,765),(195,715)],
 'diva':[(205,470),(238,480),(304,478),(405,440),(395,515),(335,552),(270,553),(228,522)],
 'barbu':[(292,425),(378,436),(468,434),(612,410),(600,490),(510,548),(400,545),(318,500)],
 'imperatrice':[(322,620),(438,634),(582,634),(662,580),(650,680),(595,765),(520,790),(440,772),(365,712)]}
for k,p in M.items():
    im=Image.open(A+k+'.png');w,h=im.size;a=np.asarray(im).astype(float);j=Image.new('L',(w,h));ImageDraw.Draw(j).polygon(p,fill=255);j=np.asarray(j)>0
    c=a.copy();c[...,3]*=j;Image.fromarray(c.astype('uint8')).save(A+k+'_m.png')
    b=Image.fromarray(a.astype('uint8'));d=ImageDraw.Draw(b);d.polygon(p,fill=(22,6,8,255))
    x0=p[1][0];x1=p[-7 if k=='bronze' else 3][0];x0,x1=min(q[0] for q in p)+40,max(q[0] for q in p)-60;y=max(p[1][1],p[2][1]);n=7;tw=(x1-x0)/n
    for i in range(n):
        q=R.uniform(-4,4);hh=tw*R.uniform(.55,.95);d.rounded_rectangle([x0+i*tw+2,y-6+q,x0+(i+1)*tw-2,y+hh+q],5,fill=tuple(int(v) for v in R.integers(205,240)*np.array([1,.96,.82]))+(255,))
    if k=='barbu':   # yeux en papier découpé collés à la main
        for (x,y,r,px,py) in((350,250,47,9,8),(478,244,41,-12,2)):
            g=np.random.default_rng(x);pt=[(x+(r+g.uniform(-3,3))*np.cos(t),y+(r+g.uniform(-3,3))*np.sin(t)) for t in np.linspace(0,6.1,15)];d.polygon([(u+5,v+7) for u,v in pt],fill=(95,80,70,255));d.polygon(pt,fill=(250,246,234,255));q=r*.46;d.polygon([(x+px+q*np.cos(t)*g.uniform(.9,1.1),y+py+q*np.sin(t)*g.uniform(.9,1.1)) for t in np.linspace(0,6,11)],fill=(18,14,14,255))
    o=np.asarray(b).copy();o[...,3]=np.minimum(o[...,3],a[...,3]);Image.fromarray(o).save(A+k+'_b.png')
    t=dechire(a[...,3]/255,15);Image.fromarray((t*255).astype('uint8')).filter(ImageFilter.GaussianBlur(.8)).save(A+k+'_t.png')
# papiers réels (marges de dessins anciens)
def tuile(f,box,nom,t=512):
    x=Image.open(S+'src/'+f).convert('RGB').crop(box).resize((t,t),1);a=np.asarray(x).astype(float);lo=np.dstack([G(a[...,i],60) for i in range(3)]);a=a-lo+lo.mean((0,1));a=np.vstack([a,a[::-1]]);a=np.hstack([a,a[:,::-1]]);a=a/np.percentile(a,97)*250;Image.fromarray(a.clip(0,255).astype('uint8')).save(A+nom,quality=92)
tuile('C107189.jpg',(2500,520,3050,1070),'papier1.jpg');tuile('C114950.jpg',(2375,500,2635,1000),'papier2.jpg')
# froissage : normale
n=1024;z=np.zeros((n,n))
for s in range(3):
    m=60*(s+1);pt=R.uniform(0,n,(m,2));gr=R.normal(0,1,(m,2));yy,xx=np.mgrid[0:n:2,0:n:2];b=np.full(yy.shape,-1e9)
    for (q,r),(u,v) in zip(pt,gr):
        dx=(xx-q+n/2)%n-n/2;dy=(yy-r+n/2)%n-n/2;b=np.maximum(b,-np.hypot(dx,dy)+.32*(dx*u+dy*v)/1.5)
    z+=zoom(b,2,order=1)/(s+1)
z=G(z,1.2,mode='wrap')+R.normal(0,.12,(n,n));gx=np.roll(z,-1,1)-np.roll(z,1,1);gy=np.roll(z,-1,0)-np.roll(z,1,0);v=np.dstack([-gx*.35,gy*.35,np.ones((n,n))]);v/=np.linalg.norm(v,axis=2,keepdims=True);Image.fromarray(((v*.5+.5)*255).astype('uint8')).save(A+'froisse.jpg',quality=92)
# gravures
for f,nm,box in [('C148826.jpg','salon.jpg',None),('C121626.jpg','dame.jpg',(60,40,2640,3290)),('C114950.jpg','pianiste.jpg',(330,240,2340,2760))]:
    x=Image.open(S+'src/'+f).convert('RGB');x=x.crop(box) if box else x;x.thumbnail((1400,1400));x.save(A+nm,quality=90)
# fusée sans la tour, astronaute sans insigne
x=Image.open(S+'cut/N6901001.png').convert('RGBA');a=np.asarray(x).copy();h,w=a.shape[:2];yy,xx=np.mgrid[0:h,0:w]
lim=np.interp(yy,[0,60,190,250,330,505,545,780,830,897],[95,95,110,120,135,140,140,140,160,160]);left=np.interp(yy,[0,100,135,160,170,300,330,800,897],[60,55,50,80,65,50,42,35,30]);a[...,3]=np.where((xx>lim)|(xx<left),0,a[...,3]);x=Image.fromarray(a);x=x.crop(x.getchannel('A').getbbox());x=x.resize((x.width*2,x.height*2),1);x.save(A+'fusee.png')
x=Image.open(S+'cut/Nas11-40-5942.png').convert('RGBA');d=ImageDraw.Draw(x);d.rectangle([276,34,348,86],fill=(214,212,214,255));d.ellipse([290,120,332,162],fill=(205,203,205,255));x=x.resize((x.width*2,x.height*2),1);x.save(A+'astronaute.png')
for k in ['fusee','astronaute']:
    i=Image.open(A+k+'.png');q=Image.new('RGBA',(i.width+80,i.height+80));q.paste(i,(40,40));q.save(A+k+'.png');t=dechire(np.asarray(q)[...,3]/255,14);Image.fromarray((t*255).astype('uint8')).save(A+k+'_t.png')
x=Image.open(S+'src/Nas11-40-5948.jpg').convert('RGB');print('5948',x.size);x.crop((0,int(x.height*.62),x.width,x.height)).save(A+'sol.jpg',quality=92)
x=Image.open(S+'src/NKSC-20170809-PH_KLS02_0009.jpg').convert('RGB');a=np.asarray(x).mean(2);ys,xs=np.where(a>70);b=(xs.min(),ys.min(),xs.max(),ys.max());print('lune',b);x.crop(b).resize((512,512),1).save(A+'lune.jpg')
x=Image.open(S+'src/N0300802.jpg').convert('RGB');x.save(A+'soleil.jpg');Image.open(S+'forest.jpg').resize((1536,768),3).save(A+'foret.jpg',quality=92)
