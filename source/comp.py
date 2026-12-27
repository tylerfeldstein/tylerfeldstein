import numpy as np,sys
from PIL import Image
from scipy import ndimage as nd
t=sys.argv[1]; Z=np.load(f'r/{t}.npz'); c=Z['rgb'].astype('f8'); h,w,_=c.shape; u=w/1692 if 'phone' not in t else w/924
def fr(seed,s0,ani=2.5):
    g=np.random.default_rng(seed); o=np.zeros((h,w))
    for k in range(4): s=w*s0/2**k; n=nd.gaussian_filter(g.normal(size=(int(h/s*4)+9,int(w/s/ani*4)+9)),2); n=nd.zoom(n/n.std(),(h/(n.shape[0]-4),w/(n.shape[1]-4)),order=1)[:h,:w]; o+=n*.5**k
    return o/o.std()
def bl(x,s):
    f=max(1,int(s/3)); y=x[:h//f*f,:w//f*f].reshape(h//f,f,w//f,f,3).mean((1,3)); y=np.stack([nd.gaussian_filter(y[...,k],s/f) for k in range(3)],-1)
    return np.stack([nd.zoom(y[...,k],(h/y.shape[0],w/y.shape[1]),order=1)[:h,:w] for k in range(3)],-1)
b=np.minimum(c,14); smoke=np.clip(1+.38*fr(7,.30),.2,2)[...,None]
o=c+.050*bl(b,5*u)+.060*bl(b,18*u)+(.085*bl(b,60*u)+.10*bl(b,170*u))*smoke       # the haze in front of the wall catches the light of the signs
U,V=np.meshgrid(np.linspace(-1,1,w),np.linspace(-1,1,h)); o*=(1-.38*np.clip(np.hypot(U*.85,V*.8)-.45,0,1)**1.3)[...,None]
enc=lambda x:np.where(x<=.0031308,12.92*x,1.055*np.clip(x,0,None)**(1/2.4)-.055)
E=1.35; l=(o*[.25,.65,.1]).sum(-1,keepdims=True); ch=1-np.exp(-o*E); lu=np.clip(o/np.maximum(l,1e-6)*(1-np.exp(-l*E)),0,1); y=enc(.62*ch+.38*lu); y=y+.28*(y*y*(3-2*y)-y)
g=np.random.default_rng(1).normal(size=(h,w)); g=(g+nd.gaussian_filter(g,.8)*1.2)[...,None]; y=np.clip(y+.007*g*(1.1-y.mean(-1,keepdims=True)),0,1)
Image.fromarray((y*255+.5).astype('u1')).save(f'r/{t}.png')
