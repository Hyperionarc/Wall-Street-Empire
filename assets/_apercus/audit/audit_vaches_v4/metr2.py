import numpy as np
from PIL import Image
V4='/home/user/U2/wall-street-empire/assets/vaches_v4/'; V3='/home/user/U2/wall-street-empire/assets/vaches_v3/'
rob=[f'r{i:02d}' for i in range(1,13)]
def grad(g):
    gy,gx=np.gradient(g); return np.hypot(gx,gy)
def er(m,n):
    for _ in range(n): m=m&np.roll(m,1,0)&np.roll(m,-1,0)&np.roll(m,1,1)&np.roll(m,-1,1)
    return m
res={}
for ver,D,files in (('v3',V3,'@2x'),('v4',V4,'@2x'),('v4@4x->2x via @4x',V4,'@4x')):
    cw,ch=(288,224) if files=='@2x' else (576,448)
    ew=[];pat=[];noise=[];soft=[]
    for r in rob:
        a=np.asarray(Image.open(D+f'vache_debout_{r}{files}.png').convert('RGBA')).astype(float)
        for row in (2,3,4,6):
            c=a[row*ch:(row+1)*ch,0:cw]; al=c[...,3]/255; m=al>0.5
            per=(m[:,1:]!=m[:,:-1]).sum()+(m[1:]!=m[:-1]).sum(); scale=cw/288
            ew.append(((al>0.1)&(al<0.9)).sum()/max(per,1)/scale)      # largeur de transition en px@2x
            g=.3*c[...,0]+.59*c[...,1]+.11*c[...,2]; mm=er(al>0.97,int(3*scale))
            G=grad(g)[mm]; pat.append(np.percentile(G,98)/scale*1.0)    # nettete des limites de taches (niveaux/px @2x equiv)
            L=np.abs(-4*g+np.roll(g,1,0)+np.roll(g,-1,0)+np.roll(g,1,1)+np.roll(g,-1,1))[mm]
            lo=G<np.percentile(G,50); noise.append(np.median(L[lo]))     # bruit dans les zones lisses
    print(ver,files,'transition alpha %.2f px@2x | gradient 98e pct taches %.0f | bruit zones lisses %.2f'%(np.mean(ew),np.mean(pat),np.mean(noise)))
