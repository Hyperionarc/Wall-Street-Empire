import sys; sys.path.insert(0,'.')
from lib import *
def hooves(c):
    al=c[...,3]>200; lum=c[...,:3].mean(axis=2)
    ys,xs=np.where(al); y1=ys.max()
    m=al&(lum<85)
    band=m[y1-9:y1+1]
    cols=np.where(band.any(axis=0))[0]
    cl=[]; 
    for x in cols:
        if cl and x-cl[-1][-1]<=5: cl[-1].append(x)
        else: cl.append([x])
    return [(np.mean(c_), len(c_)) for c_ in cl if len(c_)>=2], y1
for gab,rob in (('g1','r03'),('g2','r01'),('g3','r04'),('g4','r02')):
    a=atlas(f'vache_{gab}_marche_{rob}')
    for dname in ('E','O'):
        d=D8.index(dname); print(gab,dname)
        for f in range(8):
            h,y1=hooves(cell(a,f,d)); print('  f%d y1=%d'%(f,y1),[round(x,1) for x,_ in h])
