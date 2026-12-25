import sys,json,itertools,math; sys.path.insert(0,'.')
import numpy as np
from mk import *
rob=[f'r{i:02d}' for i in range(1,13)]
def er(m,n):
    for _ in range(n): m=m&np.roll(m,1,0)&np.roll(m,-1,0)&np.roll(m,1,1)&np.roll(m,-1,1)
    return m
def stats(ver,robes):
    ew=[];pat=[];noise=[]
    for r in robes:
        a=np.asarray(Image.open(D[ver]+f'vache_debout_{r}@2x.png').convert('RGBA')).astype(float)
        for row in (2,3,4,6):
            c=a[row*224:(row+1)*224,0:288]; al=c[...,3]/255; mm=er(al>0.97,3)
            g=.3*c[...,0]+.59*c[...,1]+.11*c[...,2]
            gy,gx=np.gradient(g); G_=np.hypot(gx,gy)[mm]; pat.append(np.percentile(G_,98))
            L=np.abs(-4*g+np.roll(g,1,0)+np.roll(g,-1,0)+np.roll(g,1,1)+np.roll(g,-1,1))[mm]; noise.append(np.median(L[G_<np.percentile(G_,50)]))
    return np.mean(pat),np.mean(noise)
print('== grain (metrique v41: bruit zones lisses, @2x, 4 dir)')
for ver in ('v3','v4','v41','v42'):
    p,n=stats(ver,rob); print(ver,'12 robes: gradient taches p98 %.0f bruit %.2f'%(p,n))
for r in ('r03','r07','r10','r12','r05','r08'):
    print(r,' '.join('%s %.2f'%(v,stats(v,[r])[1]) for v in ('v3','v41','v42')))
print('== distinction a 100 % : distance couleur moyenne du corps (hors pattes: moitie haute du sprite)')
for ver in ('v3','v41','v42'):
    A={}
    for r in rob:
        c=np.asarray(Image.open(D[ver]+f'vache_debout_{r}@1x.png').convert('RGBA')).astype(float)[3*112:4*112,0:144]
        m=c[...,3]>200; ys=np.where(m.any(1))[0]; top=ys.min()+(ys.max()-ys.min())*0.55
        m[int(top):]=False; rgb=c[...,:3][m]; A[r]=rgb.mean(0)
    ds=sorted(((np.linalg.norm(A[a]-A[b]),a,b) for a,b in itertools.combinations(rob,2)))
    print(ver,'plus proches:',[(a,b,round(d)) for d,a,b in ds[:6]],'| paires<25:',sum(1 for d,_,_ in ds if d<25))
    if ver=='v42':
        for k in ('r04','r06','r09','r11','r05'): print('  ',k,A[k].round())
print('== paire tetee v42 / veau')
ents=[x for x in json.load(open(D['v42']+'index.json'))['entrees'] if x['espece']=='paire_biberon' and x['pose']=='tete_biberon']
worst={}
for e in ents:
    for dn in e['directions']:
        m=[e['machoire_px_2x'][f'{f}_{dn}'] for f in range(e['frames'])]; b=[e['bouche_px_2x'][f'{f}_{dn}'] for f in range(e['frames'])]
        aj=max(math.hypot(a[0]-c[0],a[1]-c[1]) for a in m for c in m)/2; ab=max(math.hypot(a[0]-c[0],a[1]-c[1]) for a in b for c in b)/2
        w=worst.setdefault(dn,[99,99]); w[0]=min(w[0],round(ab,1)); w[1]=min(w[1],round(aj,1))
print(len(ents),'robes paire; min (bouche, machoire):',worst)
