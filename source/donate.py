"""The gold coin and the button of the block "Donate" on all the project pages, without Blender: python3 coin.py && python3 donate.py
One GIF has its edge mixed for dark pages, one for light pages, and the still picture is for people who turned movement off.
Needs numpy, scipy, Pillow, ffmpeg, rsvg-convert and the typeface Inter. bitcoin.svg is from Simple Icons (CC0)."""
import numpy as np,subprocess,os,io; from PIL import Image,ImageDraw,ImageFont; from scipy import ndimage as nd; from multiprocessing import Pool
P=960; O=240; N=48
H=np.load('r/h.npy')[::3,::3]; n=H.shape[0]; H=nd.gaussian_filter(H,1.); gy,gx=np.gradient(H); K=n/2*.050; NX,NY=-gx*K,gy*K
cav=np.clip((nd.gaussian_filter(H,9)-H)*2.4,0,1); yy,xx=np.mgrid[0:P,0:P].astype('f4'); R=P/2-20; sx=(xx-P/2+.5)/R; sy=(P/2-.5-yy)/R; TH=.085
a_=lambda x,c,w:np.exp(-((x-c)/w)**2)
def room(x,y): return .10+.16*np.clip(y,-1,1)+1.55*a_(x*.8+y*.6,.62,.24)+.85*a_(x*.8+y*.6,-.10,.10)+.75*a_(x*.8+y*.6,-.75,.20)
RAMP=np.array([[.035,.012,.004],[.36,.15,.022],[.86,.50,.11],[1.,.78,.34],[1.,.96,.80]]); LV=np.array([0,.25,.65,1.05,1.7])
gold=lambda L:np.stack([np.interp(L,LV,RAMP[:,k]) for k in range(3)],-1)
def coin(a):
    c,s=np.cos(a),np.sin(a); img=np.zeros((P,P,3),'f4'); al=np.zeros((P,P),'f4'); hw=np.sqrt(np.clip(1-sy**2,0,1))*abs(c); e=(np.abs(sx)<=hw+TH*abs(s))&(np.abs(sy)<1)
    ph=np.arcsin(np.clip(sy,-1,1)); g=np.sign(np.sin(ph*82))*np.abs(np.sin(ph*82))**.5; L=(room(np.full_like(sx,.3),sy*1.1)*.75+.16)*(.62+.38*g); img[e]=gold(L)[e]; al[e]=1
    if abs(c)>.02:
        f=1 if c>0 else -1; u=(sx-TH*s*f)/c; ok=u*u+sy*sy<.995; q=[(1-sy)*n/2-.5,(u*f+1)*n/2-.5]; G=lambda A:nd.map_coordinates(A,q,order=1,mode='nearest')
        nx,ny=G(NX)*f,G(NY); nz=1/np.sqrt(1+nx**2+ny**2); nx,ny=nx*nz,ny*nz; ca,sa=abs(c),s*f; wx=nx*ca+nz*sa; wz=-nx*sa+nz*ca
        vx,vy=-sx*.34,-sy*.34; d=wx*vx+ny*vy+wz; L=room(2*d*wx-vx,2*d*ny-vy); h=G(H); L=(L*.80+.20)*(1-.80*G(cav))*(.74+.36*np.clip(h,0,1)); img[ok]=gold(L)[ok]; al[ok]=1
    return np.clip(img,0,1)**(1/2.0)*255,al
def one(i):
    t=np.clip(i/(N-12),0,1); im,al=coin(2*np.pi*t*t*t*(t*(6*t-15)+10)-.34); k=P//O; m=lambda A:A.reshape(O,k,O,k,-1).mean((1,3)); A=m(al[...,None]); return m(im*al[...,None]),A
def gif(F,name,bg):
    p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgba','-s',f'{O}x{O}','-r','16.67','-i','-','-filter_complex','split[a][b];[a]palettegen=max_colors=96:reserve_transparent=1:stats_mode=full[p];[b][p]paletteuse=dither=bayer:bayer_scale=5:alpha_threshold=128','-loop','0',f'../images/donate/{name}.gif'],stdin=subprocess.PIPE)
    for im,A in F: p.stdin.write(np.concatenate([np.clip(im+np.array(bg)*(1-A),0,255),(A>.12)*255.],-1).astype('u1').tobytes())
    p.stdin.close(); assert p.wait()==0; print(name,os.path.getsize(f'../images/donate/{name}.gif')//1024,'KB')
def button(K=4):
    mark=Image.open(io.BytesIO(subprocess.run(['rsvg-convert','-w','1200','bitcoin.svg'],capture_output=True,check=True).stdout)).getchannel('A'); OR=(247,147,26); n=1200; W,H,z=440*K,96*K,60*K
    c=Image.new('RGBA',(n,n)); ImageDraw.Draw(c).ellipse((8,8,n-8,n-8),fill=OR+(255,)); c.paste((255,255,255,255),(0,0),mark); f=Image.new('RGBA',(W,H),OR+(255,)); f.alpha_composite(c.resize((z,z),Image.LANCZOS),(26*K,(H-z)//2))
    ImageDraw.Draw(f).text((106*K,H//2),'Donate Bitcoin',font=ImageFont.truetype(os.path.expanduser('~/Library/Fonts/Inter-SemiBold.otf'),34*K),fill=(28,16,0,255),anchor='lm')
    m=Image.new('L',(W,H),0); ImageDraw.Draw(m).rounded_rectangle((0,0,W-1,H-1),18*K,fill=255); f.putalpha(m); f.resize((440,96),Image.LANCZOS).save('../images/donate/button.png',optimize=True)
if __name__=='__main__':
    with Pool(8) as po: F=po.map(one,range(N))
    gif(F,'coin-dark',(13,17,23)); gif(F,'coin-light',(255,255,255)); im,A=F[0]; Image.fromarray(np.concatenate([im/np.maximum(A,1e-3),A*255],-1).clip(0,255).astype('u1')).save('../images/donate/coin-still.png',optimize=True)
    button()
