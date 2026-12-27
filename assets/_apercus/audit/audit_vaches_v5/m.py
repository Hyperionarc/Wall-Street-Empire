import sys,json,itertools,math; sys.path.insert(0,'.')
import numpy as np
from mk import *
rob=[f'r{i:02d}' for i in range(1,13)]
def er(m,n):
    for _ in range(n): m=m&np.roll(m,1,0)&np.roll(m,-1,0)&np.roll(m,1,1)&np.roll(m,-1,1)
    return m
def stats(ver,robes,suf='@2x',cw=288,ch=224,e=3):
    pat=[];noise=[];hf=[]
    for r in robes:
        a=np.asarray(Image.open(D[ver]+f'vache_debout_{r}{suf}.png').convert('RGBA')).astype(float)
        for row in (2,3,4,6):
            c=a[row*ch:(row+1)*ch,0:cw]; al=c[...,3]/255; mm=er(al>0.97,e)
            g=.3*c[...,0]+.59*c[...,1]+.11*c[...,2]
            gy,gx=np.gradient(g); G_=np.hypot(gx,gy)[mm]; pat.append(np.percentile(G_,98))
            L=np.abs(-4*g+np.roll(g,1,0)+np.roll(g,-1,0)+np.roll(g,1,1)+np.roll(g,-1,1))[mm]; noise.append(np.median(L[G_<np.percentile(G_,50)]))
            hf.append(L.var())
    return np.mean(pat),np.mean(noise),np.mean(hf)
print('== @2x (metrique v41: bruit zones lisses)')
for ver in ('v3','v42','v5'):
    p,n,h=stats(ver,rob); print(ver,'gradient taches p98 %.0f | bruit lisse %.2f | var Laplacien corps %.0f'%(p,n,h))
print('== @4x natif (bruit lisse, var Laplacien)')
for ver in ('v42','v5'):
    p,n,h=stats(ver,rob,'@4x',576,448,6); print(ver,'p98 %.0f bruit %.2f varLap %.0f'%(p,n,h))
print('== par robe @2x bruit v42 -> v5')
for r in rob: print(r,'%.2f -> %.2f'%(stats('v42',[r])[1],stats('v5',[r])[1]),end=' ; ')
print()
print('== flanc: ecart-type local de luminance (fenetre 9x9 @4x, zone flanc E robe uniforme r12, r10, r07) = relief de pelage')
for r in ('r12','r10','r07','r03'):
    out=[]
    for ver in ('v42','v5'):
        a=np.asarray(Image.open(D[ver]+f'vache_debout_{r}@4x.png').convert('RGBA')).astype(float)
        c=a[2*448:3*448,0:576]; al=c[...,3]/255; mm=er(al>0.99,14); g=.3*c[...,0]+.59*c[...,1]+.11*c[...,2]
        # hautes frequences : g - flou 7x7
        from PIL import ImageFilter
        gi=Image.fromarray(np.clip(g,0,255).astype('uint8')); bl=np.asarray(gi.filter(ImageFilter.BoxBlur(3))).astype(float)
        d=(g-bl)[mm]; out.append('%s HF sd %.2f'%(ver,d.std()))
    print(r,' | '.join(out))
