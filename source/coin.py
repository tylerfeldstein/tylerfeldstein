"""The relief of each coin as a height map, drawn here: the sign, a rim, a beaded ring, lettering, engraved lines: python3 coin.py [bitcoin|lightning|ethereum|usdc|tron|zcash|monero]
The signs of Ethereum, Zcash and Monero follow their official marks; the bolt is the one on the tip jar. r/<coin>-m.npy says which parts are the second metal."""
import numpy as np, math, sys
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as nd
N=3000; R=N/2; rng=np.random.default_rng(3)
yy,xx=np.mgrid[0:N,0:N].astype('f4'); X=(xx-R+.5)/R; Y=(R-.5-yy)/R; r=np.hypot(X,Y); th=np.arctan2(Y,X)
def sm(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def relief(mask,bev):            # raised shape with a rounded shoulder, bev in pixels
    d=nd.distance_transform_edt(mask); t=np.clip(d/bev,0,1); return np.sin(t*math.pi/2)
# the signs: a B turned 14 degrees clockwise, and two outlines in the 24-unit grid of the marks
def bitcoin():
    S=N; im=Image.new('L',(S,S),0); d=ImageDraw.Draw(im); c=S/2
    F=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Black.ttf',int(S*.52)); bb=d.textbbox((0,0),'B',font=F); w,h=bb[2]-bb[0],bb[3]-bb[1]
    x0,y0=c-w/2,c-h/2; d.text((x0-bb[0],y0-bb[1]),'B',font=F,fill=255)
    bw=S*.052;
    for bx in (x0+w*.30,x0+w*.56):
        for y1,y2 in ((y0-S*.062,y0+S*.05),(y0+h-S*.05,y0+h+S*.062)): d.rectangle((bx-bw/2,y1,bx+bw/2,y2),fill=255)
    d.rectangle((x0-S*.045,y0,x0+w*.2,y0+S*.072),fill=255); d.rectangle((x0-S*.045,y0+h-S*.072,x0+w*.2,y0+h),fill=255)
    im=im.rotate(-14,Image.BICUBIC); return np.array(im)>127
def outline(points,scale):
    im=Image.new('L',(N,N),0); ImageDraw.Draw(im).polygon([(R+(x-12)*scale*R,R+(y-12)*scale*R) for x,y in points],fill=255); return np.array(im)>127
def lightning(): return outline([(13.875,3),(6,13.5),(10.875,13.5),(9.75,21),(18,10.125),(12.75,10.125)],.0665)
def ethereum(): return outline([(12.056,0),(4.69,12.223),(12.056,16.577),(19.421,12.227)],.0475)|outline([(11.944,17.97),(4.58,13.62),(11.944,24),(19.313,13.62)],.0475)
def zcash(): return outline([(10.992,4.418),(13.006,4.418),(13.006,6.432),(16.281,6.43),(16.281,8.256),(11.201,15.145),(16.281,15.145),(16.281,17.568),(13.006,17.568),(13.006,19.574),(10.994,19.574),(10.994,17.568),(7.72,17.568),(7.72,15.742),(12.794,8.854),(7.719,8.854),(7.719,6.432),(10.992,6.432)],.077)
def monero(): return outline([(4.195,5.729),(12,13.545),(19.805,5.73),(19.805,15.825),(23.382,15.825),(22.245,18.236),(17.205,18.236),(17.205,11.885),(13.819,15.306),(12.031,17.096),(10.217,15.306),(6.795,11.886),(6.795,18.237),(1.758,18.237),(.618,15.825),(4.195,15.825)],.0535)
def strokes(lines,w,scale):
    im=Image.new('L',(N,N),0); d=ImageDraw.Draw(im); q=lambda p:(R+(p[0]-12)*scale*R,R+(p[1]-12)*scale*R); k=w*scale*R
    for l in lines:
        d.line([q(p) for p in l],fill=255,width=int(k),joint='curve')
        for p in l: x,y=q(p); d.ellipse((x-k/2,y-k/2,x+k/2,y+k/2),fill=255)
    return np.array(im)>127
def tron(): A,B_,C,D,E=(3.2,3.4),(17.0,5.8),(21.0,9.6),(10.4,21.4),(12.0,10.6); return strokes([[A,B_,C,D,A],[A,E,D],[B_,E,C]],1.15,.052)
def usdc():
    im=Image.new('L',(N,N),0); d=ImageDraw.Draw(im); F=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf',int(N*.44)); d.text((R,R),'$',font=F,fill=255,anchor='mm')
    q=.60*R; w=int(.085*R)
    for a in (118,-62): d.arc((R-q,R-q,R+q,R+q),a,a+124,fill=255,width=w)
    return np.array(im)>127
COINS={'usdc':(usdc,('DIGITAL DOLLARS',.112),('ONE EQUALS ONE',.112)),'tron':(tron,('DECENTRALIZE THE WEB',.085),('PROOF OF STAKE',.112)),'bitcoin':(bitcoin,('VIRES IN NUMERIS',.112),('TWENTY-ONE MILLION',.098)),'lightning':(lightning,('INSTANT BITCOIN',.112),('TWENTY-ONE MILLION',.098)),'ethereum':(ethereum,('WORLD COMPUTER',.112),('PROOF OF STAKE',.112)),'zcash':(zcash,('ZERO KNOWLEDGE',.112),('TWENTY-ONE MILLION',.098)),'monero':(monero,('PRIVATE BY DEFAULT',.098),('ONE EQUALS ONE',.112))}
name=sys.argv[1] if len(sys.argv)>1 else 'bitcoin'; sign,top,low=COINS[name]; B=sign()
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
T=arc(top[0],math.pi/2,.80,top[1])|arc(low[0],-math.pi/2,.80,low[1])
H+=.34*relief(nd.binary_dilation(T,iterations=4),11)
H+=.72*sm(.930,.952,r)-.35*sm(.985,1.0,r)
# life: dents, bag marks, hairlines
sc=Image.new('L',(N,N),0); q=ImageDraw.Draw(sc)
for i in range(420):
    x,y=rng.uniform(0,N,2); a=rng.normal(.6,.7); l=rng.exponential(130)+20; k=rng.normal(0,.12); p=[(x+t*l*math.cos(a+k*t),y+t*l*math.sin(a+k*t)) for t in np.linspace(0,1,9)]; q.line(p,fill=int(rng.uniform(40,220)),width=int(rng.choice([1,1,2,3])))
S_=nd.gaussian_filter(np.array(sc).astype('f4')/255,.8); H-=.022*S_
for i in range(46):
    x,y=rng.uniform(.05,.95,2)*N; s=rng.uniform(4,16); x0_,y0_=int(x),int(y); w_=60; sl=(slice(max(0,y0_-w_),y0_+w_),slice(max(0,x0_-w_),x0_+w_)); g=np.exp(-(((xx[sl]-x)/s)**2+((yy[sl]-y)/(s*rng.uniform(.4,1)))**2)); H[sl]-=rng.uniform(.03,.10)*g
H=nd.gaussian_filter(H,1.6)
np.save(f'r/{name}.npy',H.astype('f4')); np.save(f'r/{name}-m.npy',nd.gaussian_filter((B|nd.binary_dilation(T,iterations=4)|(r>.93)).astype('f4'),1.5))
