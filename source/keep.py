"""Which moments of coins.json are worth a picture: those in which a coin moves: python3 keep.py"""
import json
T=json.load(open("coins.json"))["t"]; keep=[0]
for i in range(1,len(T)):
    a,b=T[keep[-1]],T[i]
    if max(abs(p-q) for u,v in zip(a,b) if v[2]<2.6 for p,q in zip(u[:3],v[:3]))>.004: keep.append(i)
json.dump(keep,open("keep.json","w")); print(*keep)
