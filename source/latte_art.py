"""A tulip poured into a latte, one picture for each moment of the pour, for latte.py: python3 latte_art.py ART_DIR
Milk is poured four times. Every pour pushes the ones before it outward, and one stroke pulls them together into a tulip.
pour.json says how long each picture stays and where the stream of milk lands."""
import numpy as np,sys,json
from scipy import ndimage as nd
from PIL import Image
from multiprocessing import Pool
W=800; S=W*2
POURS=[(-.12,.360,0),(.10,.300,.180),(.29,.250,.155),(.47,.215,.130)]      # where on the middle line, how wide, and the ring of crema it pushes ahead
ease=lambda t:t*t*(3-2*t)
def sm(a,b,q): t=np.clip((q-a)/(b-a),0,1); return t*t*(3-2*t)
def noise(s,seed): a=nd.gaussian_filter(np.random.default_rng(seed).normal(size=(W,W)),s*W/1024); return a/a.std()
def art(grow,pull):              # grow: how far each pour is, 0 to 1; pull: how far the stroke is
    y,x=np.mgrid[0:S,0:S].astype('f4'); x=(x+.5)/S*2-1; y=1-(y+.5)/S*2; X,Y=x.copy(),y.copy()
    if pull>0: front=.85-1.75*pull; Y=Y+.25*np.exp(-(np.abs(X)/.070)**1.15)*sm(front-.12,front+.22,Y)
    ops=[]
    for (cy,r,c),g in zip(POURS,grow):
        if g>0: ops+=[(cy,c*g**.5,0)]*(c>0)+[(cy,r*g**.5,1)]
    m=np.zeros_like(x); done=np.zeros(x.shape,bool)
    for cy,r,c in ops[::-1]:
        dx,dy=X/1.22,Y-cy; d=np.hypot(dx,dy); hit=(d<r)&~done; m[hit]=c; done|=hit; k=np.sqrt(np.clip(1-(r/np.maximum(d,1e-4))**2,0,1)); X=np.where(done,X,X*k); Y=np.where(done,Y,cy+dy*k)
    m=nd.zoom(nd.gaussian_filter(m,2.*W/512),.5,order=1); r=np.hypot(x[::2,::2],y[::2,::2]); near=nd.gaussian_filter(m,14*W/1024)
    t=np.clip(.46+.03*noise(30,4)+.035*noise(5,5)+.03*noise(1.2,6)-.30*np.clip((r-.70)/.3,0,1)**1.5+.42*near*(1-m),0,1)[...,None]
    crema=np.array([.17,.050,.010])*(1-t)+np.array([.58,.255,.075])*t; milk=np.array([.84,.72,.55])*(1+.012*noise(8,7))[...,None]
    return np.clip(crema*(1-m[...,None])+milk*m[...,None],0,1)
def script():                    # (picture, milliseconds, stream: place on the middle line and strength)
    full=[1]*4; F=[(full,1,0,2200,None)]+[(full,1,(i+1)/7,60,None) for i in range(6)]+[([0]*4,0,0,300,None)]
    for k,(cy,r,c) in enumerate(POURS):
        n=(15,12,11,10)[k]
        for i in range(n): F.append(([1]*k+[ease((i+1)/n)]+[0]*(3-k),0,0,60,(cy,min(1,(i+1)/3,(n-i)/3))))
        F.append(([1]*(k+1)+[0]*(3-k),0,0,120,None))
    for i in range(12): p=ease((i+1)/12); F.append((full,p,0,60,(.62-1.30*p,.45)))
    return F
def one(a):
    i,(grow,pull,fade,ms,st)=a; p=art(grow,pull)
    if fade: p=p*(1-fade)+art([0]*4,0)*fade
    Image.fromarray((p**(1/2.2)*255).astype('u1')).save(f'{sys.argv[1]}/{i:02d}.png')
if __name__=='__main__':
    F=script(); json.dump([[f[3],f[4]] for f in F],open(sys.argv[1]+'/pour.json','w'))
    with Pool(8) as po: po.map(one,list(enumerate(F)))
