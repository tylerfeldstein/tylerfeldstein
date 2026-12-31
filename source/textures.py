"""Color and normal pictures of each coin for jar.py, from the relief of coin.py: python3 textures.py"""
import numpy as np; from PIL import Image; from scipy import ndimage as nd
C={'gold':(.86,.36,.03),'light':(1.,.78,.36),'black':(.035,.037,.042),'yellow':(1.,.66,.12),'violet':(.24,.10,.66),'blue':(.17,.28,.76),'copper':(.90,.27,.07),'silver':(.80,.81,.84),'azure':(.03,.27,.72),'red':(.74,.025,.035)}
COINS={'bitcoin':('gold','light'),'lightning':('violet','yellow'),'ethereum':('blue','silver'),'usdc':('azure','silver'),'tron':('red','silver'),'zcash':('black','yellow'),'monero':('copper','silver')}
if __name__=='__main__':
    for n,(f,s) in COINS.items():
        H=nd.zoom(nd.gaussian_filter(np.load(f'r/{n}.npy'),2),1/3,order=1); M=np.clip(nd.zoom(np.load(f'r/{n}-m.npy'),1/3,order=1),0,1)[...,None]
        cav=np.clip((nd.gaussian_filter(H,9)-H)*2.4,0,1)[...,None]; c=(np.array(C[f])*(1-M)+np.array(C[s])*M)*(1-.80*cav)
        Image.fromarray((np.clip(c,0,1)**(1/2.2)*255).astype('u1')).save(f'tex/{n}.png')
        gy,gx=np.gradient(H); k=H.shape[0]/2*.045; v=np.stack([-gx*k,gy*k,np.ones_like(H)],-1); v/=np.linalg.norm(v,axis=-1,keepdims=True); Image.fromarray(((v*.5+.5)*255).astype('u1')).save(f'tex/{n}-n.png')
