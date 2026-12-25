import sys,json,itertools; sys.path.insert(0,'.')
import numpy as np
from mk import *
rob=[f'r{i:02d}' for i in range(1,13)]
def er(m,n):
    for _ in range(n): m=m&np.roll(m,1,0)&np.roll(m,-1,0)&np.roll(m,1,1)&np.roll(m,-1,1)
    return m
print('== nettete @2x (4 directions x 12 robes) ; v41 @4x reduit via fichier @2x aussi')
for ver in ('v3','v4','v41'):
    ew=[];pat=[];noise=[]
    for r in rob:
        a=np.asarray(Image.open(D[ver]+f'vache_debout_{r}@2x.png').convert('RGBA')).astype(float)
        for row in (2,3,4,6):
            c=a[row*224:(row+1)*224,0:288]; al=c[...,3]/255; m=al>0.5
            per=(m[:,1:]!=m[:,:-1]).sum()+(m[1:]!=m[:-1]).sum()
            ew.append(((al>0.1)&(al<0.9)).sum()/max(per,1))
            g=.3*c[...,0]+.59*c[...,1]+.11*c[...,2]; mm=er(al>0.97,3)
            gy,gx=np.gradient(g); G_=np.hypot(gx,gy)[mm]; pat.append(np.percentile(G_,98))
            L=np.abs(-4*g+np.roll(g,1,0)+np.roll(g,-1,0)+np.roll(g,1,1)+np.roll(g,-1,1))[mm]; noise.append(np.median(L[G_<np.percentile(G_,50)]))
    print(ver,'alpha %.2f | gradient taches p98 %.0f | bruit lisse %.2f'%(np.mean(ew),np.mean(pat),np.mean(noise)))
print('== distinction des 12 robes a 100 % (@1x, SE, frame0), sur gabarit different aussi')
for ver in ('v3','v4','v41'):
    A={}
    for r in rob:
        c=np.asarray(Image.open(D[ver]+f'vache_debout_{r}@1x.png').convert('RGBA')).astype(float)[3*112:4*112,0:144]
        m=c[...,3]>200; rgb=c[...,:3][m]
        A[r]=(rgb.mean(0), np.percentile(rgb.mean(1),[10,90]))
    # distance entre robes = distance couleur moyenne (RGB) ; plus petite paire
    ds=sorted(((np.linalg.norm(A[a][0]-A[b][0]),a,b) for a,b in itertools.combinations(rob,2)))
    print(ver,'paires les plus proches (couleur moyenne, RGB):',[(a,b,round(d)) for d,a,b in ds[:5]])
    print('   nb de paires < 25 :',sum(1 for d,_,_ in ds if d<25))
for r in rob:
    c=np.asarray(Image.open(D['v41']+f'vache_debout_{r}@1x.png').convert('RGBA')).astype(float)[3*112:4*112,0:144]
    m=c[...,3]>200; rgb=c[...,:3][m]; print(r,'moyenne RGB',rgb.mean(0).round(),'blanc %.0f%% sombre %.0f%%'%(100*(rgb.mean(1)>170).mean(),100*(rgb.mean(1)<70).mean()))
