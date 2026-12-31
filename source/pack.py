"""The animated picture, the still and the button from the pictures of jar.py: python3 pack.py"""
import json,os; import numpy as np; from scipy import ndimage as nd; from PIL import Image,ImageDraw,ImageFont
K=json.load(open('keep.json')); O=240; load=lambda i:np.array(Image.open(f'frames/{i:03d}.png').convert('RGBa').crop((24,30,456,462)).resize((O,O),Image.LANCZOS)).astype('f4')
F=[load(i) for i in K]; T=[round((b-a)*1000/16) for a,b in zip(K,K[1:])]+[2600]; T[0]=max(T[0],500)
for j in range(1,7): u=j/7; u=u*u*(3-2*u); F.append(F[len(K)-1]*(1-u)+F[0]*u); T.append(60)
F=F[len(K)-1:]+F[:len(K)-1]; T=T[len(K)-1:]+T[:len(K)-1]      # starts on the full jar, which is also the still picture
for a,b in zip(F,F[1:]): q=nd.maximum_filter(np.abs(a-b).max(-1),5)<14; b[q]=a[q]      # what stands still stays the same, which keeps the file small
F=[Image.frombuffer('RGBa',(O,O),f.clip(0,255).astype('u1').tobytes(),'raw','RGBa',0,1).convert('RGBA') for f in F]
OUT='../images/donate/'
F[0].save(OUT+'tipjar.png',optimize=True); F[0].save(OUT+'tipjar.webp',save_all=True,append_images=F[1:],duration=T,loop=0,quality=int(os.environ.get('Q',60)),alpha_quality=85,method=6,kmin=998,kmax=999)
k=4; W,H=300*k,84*k; f=Image.new('RGBA',(W,H),(247,147,26,255)); ImageDraw.Draw(f).text((W//2,H//2),'Donate crypto',font=ImageFont.truetype(os.path.expanduser('~/Library/Fonts/Inter-SemiBold.otf'),38*k),fill=(28,16,0,255),anchor='mm')
m=Image.new('L',(W,H),0); ImageDraw.Draw(m).rounded_rectangle((0,0,W-1,H-1),16*k,fill=255); f.putalpha(m); f.resize((300,84),Image.LANCZOS).save(OUT+'tipjar-button.png',optimize=True)
print(len(F),'pictures',sum(T)/1000,'s',os.path.getsize(OUT+'tipjar.webp')//1024,'KB',os.path.getsize(OUT+'tipjar.png')//1024,'KB')
