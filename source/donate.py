"""The cup of the block "Donate" on all the project pages, and the turning coins and buttons that it had before the tip jar (jar.py) took their place:
for c in bitcoin lightning ethereum zcash monero; do python3 coin.py $c; done; python3 donate.py [names, or all of them]
Each coin is one WebP with a real transparent edge, for light and dark pages, and one still picture for people who turned movement off.
The cup above "Buy me a coffee" is from Blender: see latte.py.
The coins and buttons, and the older coin-*.gif, coin-still.png and button.png, stay, because older releases of the projects still show them.
Needs numpy, scipy, Pillow, rsvg-convert and the typeface Inter. The marks *.svg are from Simple Icons (CC0); Lightning and Ethereum are the tip jar's signs, cut out of a disc like the others."""
import numpy as np,subprocess,os,io,sys,json; from PIL import Image,ImageDraw,ImageFont; from scipy import ndimage as nd; from multiprocessing import Pool
P=960; O=240; N=48; OUT='../images/donate'
yy,xx=np.mgrid[0:P,0:P].astype('f4'); R=P/2-20; sx=(xx-P/2+.5)/R; sy=(P/2-.5-yy)/R; TH=.085
a_=lambda x,c,w:np.exp(-((x-c)/w)**2)
def room(x,y): return .10+.16*np.clip(y,-1,1)+1.55*a_(x*.8+y*.6,.62,.24)+.85*a_(x*.8+y*.6,-.10,.10)+.75*a_(x*.8+y*.6,-.75,.20)
LV=np.array([0,.25,.65,1.05,1.7])
METAL={'gold':[[.035,.012,.004],[.36,.15,.022],[.86,.50,.11],[1.,.78,.34],[1.,.96,.80]],
 'black':[[.004,.004,.005],[.014,.015,.017],[.045,.047,.052],[.12,.125,.135],[.42,.43,.45]],
 'yellow':[[.045,.020,.003],[.46,.24,.020],[.96,.62,.09],[1.,.84,.30],[1.,.97,.80]],
 'violet':[[.010,.004,.030],[.070,.026,.220],[.200,.085,.560],[.44,.27,.86],[.90,.84,1.]],
 'blue':[[.006,.010,.032],[.040,.075,.240],[.130,.220,.620],[.38,.50,.92],[.88,.93,1.]],
 'copper':[[.035,.007,.003],[.33,.070,.014],[.84,.235,.055],[1.,.50,.22],[1.,.90,.78]],
 'silver':[[.020,.021,.024],[.20,.205,.22],[.60,.61,.64],[.88,.89,.91],[1.,1.,1.]]}
COINS={'bitcoin':('gold','gold'),'lightning':('violet','yellow'),'ethereum':('blue','silver'),'zcash':('black','yellow'),'monero':('copper','silver')}   # field, then sign, lettering and rim
metal=lambda L,m:np.stack([np.interp(L,LV,np.array(METAL[m])[:,k]) for k in range(3)],-1)
def setup(name):
    global H,NX,NY,cav,n,M,two
    H=np.load(f'r/{name}.npy')[::3,::3]; M=np.load(f'r/{name}-m.npy')[::3,::3]; n=H.shape[0]; H=nd.gaussian_filter(H,1.); gy,gx=np.gradient(H); K=n/2*.050; NX,NY=-gx*K,gy*K
    cav=np.clip((nd.gaussian_filter(H,9)-H)*2.4,0,1); two=COINS[name]
def coin(a):
    c,s=np.cos(a),np.sin(a); img=np.zeros((P,P,3),'f4'); al=np.zeros((P,P),'f4'); hw=np.sqrt(np.clip(1-sy**2,0,1))*abs(c); e=(np.abs(sx)<=hw+TH*abs(s))&(np.abs(sy)<1)
    ph=np.arcsin(np.clip(sy,-1,1)); g=np.sign(np.sin(ph*82))*np.abs(np.sin(ph*82))**.5; L=(room(np.full_like(sx,.3),sy*1.1)*.75+.16)*(.62+.38*g); img[e]=metal(L,two[1])[e]; al[e]=1
    if abs(c)>.02:
        f=1 if c>0 else -1; u=(sx-TH*s*f)/c; ok=u*u+sy*sy<.995; q=[(1-sy)*n/2-.5,(u*f+1)*n/2-.5]; G=lambda A:nd.map_coordinates(A,q,order=1,mode='nearest')
        nx,ny=G(NX)*f,G(NY); nz=1/np.sqrt(1+nx**2+ny**2); nx,ny=nx*nz,ny*nz; ca,sa=abs(c),s*f; wx=nx*ca+nz*sa; wz=-nx*sa+nz*ca
        vx,vy=-sx*.34,-sy*.34; d=wx*vx+ny*vy+wz; L=room(2*d*wx-vx,2*d*ny-vy); h=G(H); L=(L*.80+.20)*(1-.80*G(cav))*(.74+.36*np.clip(h,0,1)); m=np.clip(G(M),0,1)[...,None]; img[ok]=(metal(L,two[0])*(1-m)+metal(L,two[1])*m)[ok]; al[ok]=1
    return np.clip(img,0,1)**(1/2.0)*255,al
def one(i):
    t=np.clip(i/(N-12),0,1); im,al=coin(2*np.pi*t*t*t*(t*(6*t-15)+10)-.34); k=P//O; m=lambda A:A.reshape(O,k,O,k,-1).mean((1,3)); A=m(al[...,None]); im=m(im*al[...,None])/np.maximum(A,1e-3); return np.concatenate([im,A*255],-1).clip(0,255).astype('u1')
def webp(F,name,ms=60):
    F=[Image.fromarray(f) for f in F]; F[0].save(f'{OUT}/{name}.png',optimize=True); f=f'{OUT}/{name}.webp'
    F[0].save(f,save_all=True,append_images=F[1:],duration=ms,loop=0,quality=72,alpha_quality=85,method=6); print(name,os.path.getsize(f)//1024,'KB')
def latte(art,folder):      # the pictures of latte.py; the first is the finished tulip, which is also the still picture
    T=[t for t,_ in json.load(open(art+'/pour.json'))]; webp([np.array(Image.open(f'{folder}/{i:02d}.png').convert('RGBa').resize((O,O),Image.BOX).convert('RGBA')) for i in range(len(T))],'latte',T)
def button(name,color,ink,K=4):
    W,H_,z=300*K,84*K,56*K; mark=Image.open(io.BytesIO(subprocess.run(['rsvg-convert','-w',str(z-8*K),f'{name}.svg'],capture_output=True,check=True).stdout)).getchannel('A')
    f=Image.new('RGBA',(W,H_),color+(255,)); x,y=16*K,(H_-z)//2; ImageDraw.Draw(f).ellipse((x,y,x+z-1,y+z-1),fill=(255,255,255,255)); f.paste(ink+(255,),(x+4*K,y+4*K),mark)
    ImageDraw.Draw(f).text(((x+z+W-8*K)//2,H_//2),name.capitalize(),font=ImageFont.truetype(os.path.expanduser('~/Library/Fonts/Inter-SemiBold.otf'),42*K),fill=ink+(255,),anchor='mm')
    m=Image.new('L',(W,H_),0); ImageDraw.Draw(m).rounded_rectangle((0,0,W-1,H_-1),16*K,fill=255); f.putalpha(m); f.resize((300,84),Image.LANCZOS).save(f'{OUT}/{name}-button.png',optimize=True)
if __name__=='__main__':
    if sys.argv[1:2]==['latte']: sys.exit(latte(*sys.argv[2:4]))
    names=sys.argv[1:] or list(COINS)
    for name in names:
        with Pool(8,setup,(name,)) as po: webp(po.map(one,range(N)),name)
    B={'bitcoin':((247,147,26),(28,16,0)),'lightning':((157,123,234),(18,8,40)),'ethereum':((128,150,240),(10,16,44)),'zcash':((244,183,40),(22,25,26)),'monero':((242,104,34),(28,12,0))}
    for name in names: button(name,*B[name])
