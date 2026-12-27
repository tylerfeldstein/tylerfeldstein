"""The relief of the coin as a height map, drawn here: a tilted B with its four strokes, a rim, a beaded ring, lettering, engraved lines."""
import numpy as np, math
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as nd
N=3000; R=N/2; rng=np.random.default_rng(3)
yy,xx=np.mgrid[0:N,0:N].astype('f4'); X=(xx-R+.5)/R; Y=(R-.5-yy)/R; r=np.hypot(X,Y); th=np.arctan2(Y,X)
def sm(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def relief(mask,bev):            # raised shape with a rounded shoulder, bev in pixels
    d=nd.distance_transform_edt(mask); t=np.clip(d/bev,0,1); return np.sin(t*math.pi/2)
# the letter, upright, then turned 14 degrees clockwise
S=N; im=Image.new('L',(S,S),0); d=ImageDraw.Draw(im); c=S/2
F=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Black.ttf',int(S*.52)); bb=d.textbbox((0,0),'B',font=F); w,h=bb[2]-bb[0],bb[3]-bb[1]
x0,y0=c-w/2,c-h/2; d.text((x0-bb[0],y0-bb[1]),'B',font=F,fill=255)
bw=S*.052; 
for bx in (x0+w*.30,x0+w*.56):
    for y1,y2 in ((y0-S*.062,y0+S*.05),(y0+h-S*.05,y0+h+S*.062)): d.rectangle((bx-bw/2,y1,bx+bw/2,y2),fill=255)
d.rectangle((x0-S*.045,y0,x0+w*.2,y0+S*.072),fill=255); d.rectangle((x0-S*.045,y0+h-S*.072,x0+w*.2,y0+h),fill=255)
im=im.rotate(-14,Image.BICUBIC); B=np.array(im)>127
H=np.zeros((N,N),'f4')
# field, slightly dished, with fine engraved sun lines that stop short of the letter
near=nd.distance_transform_edt(~B)/R
H+=.16*r**2
lines=.5+.5*np.cos(th*260+4*np.sin(r*9)); H-=.030*lines*sm(.05,.11,near)*sm(.70,.66,r)*sm(.12,.2,r)
H+=.74*relief(B,40)
# ring line, beads, lettering, rim
H+=.16*np.exp(-((r-.705)/.006)**2)
nb=150; ph=(th/(2*math.pi)*nb)%1-.5; bd=np.hypot(ph*2*math.pi*.905/nb,r-.905)/.0145; H+=.26*np.sqrt(np.clip(1-bd**2,0,1))
G=ImageFont.truetype('/System/Library/Fonts/Supplemental/Copperplate.ttc',int(N*.066),index=1)
def arc(text,mid,rad,step):
    L=Image.new('L',(N,N),0)
    for i,ch in enumerate(text):
        a=mid-(i-(len(text)-1)/2)*step; t=Image.new('L',(300,300),0); q=ImageDraw.Draw(t); q.text((150,150),ch,font=G,fill=255,anchor='mm')
        t=t.rotate(math.degrees(a)-90,Image.BICUBIC); px,py=R+rad*R*math.cos(a),R-rad*R*math.sin(a); L.paste(255,(int(px-150),int(py-150)),t)
    return np.array(L)>127
T=arc('VIRES IN NUMERIS',math.pi/2,.80,.112)|arc('TWENTY-ONE MILLION',-math.pi/2,.80,.098)
H+=.34*relief(nd.binary_dilation(T,iterations=4),11)
H+=.72*sm(.930,.952,r)-.35*sm(.985,1.0,r)
# life: dents, bag marks, hairlines
cav=nd.gaussian_filter(H,10)-H
wear=np.zeros((N,N),'f4')
sc=Image.new('L',(N,N),0); q=ImageDraw.Draw(sc)
for i in range(420):
    x,y=rng.uniform(0,N,2); a=rng.normal(.6,.7); l=rng.exponential(130)+20; k=rng.normal(0,.12); p=[(x+t*l*math.cos(a+k*t),y+t*l*math.sin(a+k*t)) for t in np.linspace(0,1,9)]; q.line(p,fill=int(rng.uniform(40,220)),width=int(rng.choice([1,1,2,3])))
S_=nd.gaussian_filter(np.array(sc).astype('f4')/255,.8); H-=.022*S_
for i in range(46):
    x,y=rng.uniform(.05,.95,2)*N; s=rng.uniform(4,16); x0_,y0_=int(x),int(y); w_=60; sl=(slice(max(0,y0_-w_),y0_+w_),slice(max(0,x0_-w_),x0_+w_)); g=np.exp(-(((xx[sl]-x)/s)**2+((yy[sl]-y)/(s*rng.uniform(.4,1)))**2)); H[sl]-=rng.uniform(.03,.10)*g
H=nd.gaussian_filter(H,1.6)
np.save('r/h.npy',H.astype('f4'))
grime=np.clip(cav*5.5,0,1)*.9+.35*sm(.4,1.8,nd.zoom(nd.gaussian_filter(rng.normal(size=(60,60)),2.2),N/60,order=1)*6); high=nd.gaussian_filter(np.maximum(np.maximum(relief(B,40),relief(nd.binary_dilation(T,iterations=4),11)),sm(.930,.952,r)),2)
Image.merge('RGB',[Image.fromarray((np.clip(a,0,1)*255).astype('u1')) for a in (grime,high,S_)]).save('r/m.png')
v=np.clip((H-H.min())/np.ptp(H),0,1); Image.fromarray((v*255).astype('u1')).resize((900,900)).save('r/h.png')
