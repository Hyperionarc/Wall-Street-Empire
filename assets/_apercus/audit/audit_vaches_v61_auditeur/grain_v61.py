import sys,json,itertools; sys.path.insert(0,'.')
import numpy as np
from mk import *
rob=[f'r{i:02d}' for i in range(1,13)]
def er(m,n):
    for _ in range(n): m=m&np.roll(m,1,0)&np.roll(m,-1,0)&np.roll(m,1,1)&np.roll(m,-1,1)
    return m
def noise(ver,r,suf='@2x',cw=288,ch=224,e=3,pose='vache_debout'):
    a=np.asarray(Image.open(D[ver]+f'{pose}_{r}{suf}.png').convert('RGBA')).astype(float); out=[]
    for row in (2,3,4,6):
        c=a[row*ch:(row+1)*ch,0:cw]; al=c[...,3]/255; mm=er(al>0.97,e)
        g=.3*c[...,0]+.59*c[...,1]+.11*c[...,2]; gy,gx=np.gradient(g); G_=np.hypot(gx,gy)[mm]
        L=np.abs(-4*g+np.roll(g,1,0)+np.roll(g,-1,0)+np.roll(g,1,1)+np.roll(g,-1,1))[mm]; out.append(np.median(L[G_<np.percentile(G_,50)]))
    return np.mean(out)
V=('v42','v5','v6','v61'); T={v:[] for v in V}
print('grain @2x par robe v42|v5|v6|v61 | v61-v6')
for r in rob:
    x={v:noise(v,r) for v in V}
    for v in V: T[v].append(x[v])
    print(r,' | '.join('%.2f'%x[v] for v in V),'| %+.2f'%(x['v61']-x['v6']))
print('moy',{v:round(float(np.mean(T[v])),2) for v in V})
# gabarits
g6={r['id']:r['gabarit'] for r in json.load(open(D['v6']+'index.json'))['robes']}; g61={r['id']:r['gabarit'] for r in json.load(open(D['v61']+'index.json'))['robes']}
print('gabarits v6',g6); print('gabarits v61',g61)
