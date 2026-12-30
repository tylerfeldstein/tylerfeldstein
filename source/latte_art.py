"""The latte art, as a picture for latte.py: python3 latte_art.py ART.png"""
import numpy as np,sys
from scipy import ndimage as nd
from PIL import Image
def art(W=1024):
    """Latte art as it is poured: every wiggle of the jug is a drop that pushes the ones before it outward, and one stroke pulls the leaf together."""
    S=W*2; y,x=np.mgrid[0:S,0:S].astype('f4'); x=(x+.5)/S*2-1; y=1-(y+.5)/S*2; X,Y=x.copy(),y.copy()
    n=6; ops=[]
    for i in range(n):
        t=i/(n-1); cy=-.26+.68*t; ops+=[(cy,.225-.055*t,1),(cy+.03,.170-.035*t,0)]
    ops[-1]=(.45,.235,1)
    # the stroke from the heart down to the stem, undone first
    Y=Y+.30*np.exp(-(np.abs(X)/.075)**1.15)
    m=np.zeros_like(x); done=np.zeros(x.shape,bool)
    for cy,r,c in ops[::-1]:
        dx,dy=X/1.12,Y-cy; d=np.hypot(dx,dy); hit=(d<r)&~done; m[hit]=c; done|=hit; k=np.sqrt(np.clip(1-(r/np.maximum(d,1e-4))**2,0,1)); X=np.where(done,X,X*k); Y=np.where(done,Y,cy+dy*k)
    m=nd.zoom(nd.gaussian_filter(m,1.6*W/512),.5,order=1); x=x[::2,::2]; y=y[::2,::2]; r=np.hypot(x,y); g=np.random.default_rng(4)
    noise=lambda s:(lambda a:a/a.std())(nd.gaussian_filter(g.normal(size=(W,W)),s*W/1024))
    near=nd.gaussian_filter(m,14*W/1024); t=np.clip(.46+.05*noise(30)+.035*noise(5)+.03*noise(1.2)-.30*np.clip((r-.70)/.3,0,1)**1.5+.42*near*(1-m),0,1)[...,None]
    crema=np.array([.17,.050,.010])*(1-t)+np.array([.58,.255,.075])*t; milk=np.array([.84,.72,.55])*(1+.012*noise(8))[...,None]
    return np.clip(crema*(1-m[...,None])+milk*m[...,None],0,1),m
if __name__=='__main__': Image.fromarray((art()[0]**(1/2.2)*255).astype('u1')).save(sys.argv[1])
