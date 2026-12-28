import sys,json,itertools,math,os; sys.path.insert(0,'.')
import numpy as np
from mk import *
rob=[f'r{i:02d}' for i in range(1,13)]
def er(m,n):
    for _ in range(n): m=m&np.roll(m,1,0)&np.roll(m,-1,0)&np.roll(m,1,1)&np.roll(m,-1,1)
    return m
def noise(ver,r,suf='@2x',cw=288,ch=224,e=3):
    a=np.asarray(Image.open(D[ver]+f'vache_debout_{r}{suf}.png').convert('RGBA')).astype(float); out=[]
    for row in (2,3,4,6):
        c=a[row*ch:(row+1)*ch,0:cw]; al=c[...,3]/255; mm=er(al>0.97,e)
        g=.3*c[...,0]+.59*c[...,1]+.11*c[...,2]; gy,gx=np.gradient(g); G_=np.hypot(gx,gy)[mm]
        L=np.abs(-4*g+np.roll(g,1,0)+np.roll(g,-1,0)+np.roll(g,1,1)+np.roll(g,-1,1))[mm]; out.append(np.median(L[G_<np.percentile(G_,50)]))
    return np.mean(out)
print('grain par robe (metrique v41/v5, @2x) v42 | v5 | v6 | v6-v42')
T={v:[] for v in ('v42','v5','v6')}
for r in rob:
    x={v:noise(v,r) for v in T}
    for v in T: T[v].append(x[v])
    print(r,'%.2f | %.2f | %.2f | %+.2f'%(x['v42'],x['v5'],x['v6'],x['v6']-x['v42']))
print('moyenne',{v:round(float(np.mean(T[v])),2) for v in T})
print('robes ou v6 > v42 : ',[r for r,a,b in zip(rob,T['v42'],T['v6']) if b>a+0.02])
# silhouettes: IoU v42/v6 et v5/v6 (debout SE, E, NE) -> variation de silhouette
for pair in (('v42','v6'),('v5','v6'),('v42','v5')):
    ious=[]
    for r in rob:
        for row in (2,3,1):
            a=np.asarray(Image.open(D[pair[0]]+f'vache_debout_{r}@2x.png').convert('RGBA'))[row*224:(row+1)*224,0:288,3]>128; b=np.asarray(Image.open(D[pair[1]]+f'vache_debout_{r}@2x.png').convert('RGBA'))[row*224:(row+1)*224,0:288,3]>128
            ious.append((a&b).sum()/(a|b).sum())
    print('IoU silhouette',pair,'min %.3f moy %.3f'%(min(ious),np.mean(ious)))
# individualisation : IoU silhouette entre robes d un meme gabarit (v42 vs v6) debout E
gab={r['id']:r['gabarit'] for r in json.load(open(D['v6']+'index.json'))['robes']}
for ver in ('v42','v6'):
    S={r:np.asarray(Image.open(D[ver]+f'vache_debout_{r}@2x.png').convert('RGBA'))[2*224:3*224,0:288,3]>128 for r in rob}
    v=[(S[a]&S[b]).sum()/(S[a]|S[b]).sum() for a,b in itertools.combinations(rob,2) if gab[a]==gab[b]]
    w=[(S[a]&S[b]).sum()/(S[a]|S[b]).sum() for a,b in itertools.combinations(rob,2)]
    print(ver,'IoU silhouette E meme gabarit: moy %.3f min %.3f | toutes paires moy %.3f'%(np.mean(v),min(v),np.mean(w)))
# distinction a 100 %
for ver in ('v42','v6'):
    A={}
    for r in rob:
        c=np.asarray(Image.open(D[ver]+f'vache_debout_{r}@1x.png').convert('RGBA')).astype(float)[3*112:4*112,0:144]
        m=c[...,3]>200; ys=np.where(m.any(1))[0]; m[int(ys.min()+(ys.max()-ys.min())*.55):]=False; A[r]=c[...,:3][m].mean(0)
    ds=sorted(((np.linalg.norm(A[a]-A[b]),a,b) for a,b in itertools.combinations(rob,2)))
    print(ver,'plus proches',[(a,b,round(d)) for d,a,b in ds[:5]],'paires<25:',sum(1 for d,_,_ in ds if d<25))
# paire tetee, veau
ents=[x for x in json.load(open(D['v6']+'index.json'))['entrees'] if x['espece']=='paire_biberon' and x['pose']=='tete_biberon']
worst={}
for e in ents:
    for dn in e['directions']:
        m=[e['machoire_px_2x'][f'{f}_{dn}'] for f in range(e['frames'])]; b=[e['bouche_px_2x'][f'{f}_{dn}'] for f in range(e['frames'])]
        aj=max(math.hypot(a[0]-c[0],a[1]-c[1]) for a in m for c in m)/2; ab=max(math.hypot(a[0]-c[0],a[1]-c[1]) for a in b for c in b)/2
        w=worst.setdefault(dn,[99,99]); w[0]=min(w[0],round(ab,1)); w[1]=min(w[1],round(aj,1))
print('paire v6',len(ents),'robes ; min (bouche,machoire)',worst)
print('veau debout robes v6:',len([f for f in os.listdir(D['v6']) if f.startswith('veau_debout_r') and f.endswith('@1x.png') and 'ombre' not in f]))
poses=['debout','mange','boit','rumine','marche','recule','couchee','traite','leche']
def bb(ver,pose,robe,e):
    a=np.asarray(Image.open(D[ver]+f'vache_{pose}_{robe}@2x.png').convert('RGBA'))[...,3]>128; out={}
    for i,dn in enumerate(e['directions']):
        for f in range(e['frames']):
            m=a[i*224:(i+1)*224,f*288:(f+1)*288]; ys,xs=np.where(m); out[(dn,f)]=(xs.min(),xs.max(),ys.min(),ys.max(),xs.mean(),ys.mean())
    return out
import subprocess
for pose in poses:
    e=idx('v6','vache',pose)
    p42=D['v42']+f'vache_{pose}_r01@2x.png'
    if not os.path.exists(p42): print(pose,'(v42 absent de ma copie)'); continue
    a=bb('v42',pose,'r01',idx('v42','vache',pose)); b=bb('v6',pose,'r01',e)
    d=[(abs(a[k][4]-b[k][4]),abs(a[k][5]-b[k][5]),abs(a[k][3]-b[k][3])) for k in a]
    clip=sum(1 for v in b.values() if v[0]<=0 or v[1]>=287 or v[2]<=0 or v[3]>=223)
    print(pose,'centroide max (%.1f,%.1f) pied %.1f coupees %d/%d'%(max(x[0] for x in d),max(x[1] for x in d),max(x[2] for x in d),clip,len(b)))
for ver in ('v42','v6'):
    ok=[]
    for r in ('r01','r05','r12'):
        a=np.asarray(Image.open(D[ver]+f'vache_marche_{r}@2x.png').convert('RGBA'))
        for row in (2,3,4):
            fr=[a[row*224:(row+1)*224,f*288:(f+1)*288] for f in range(12)]
            m=[f[...,3]>128 for f in fr]; io=min((m[i]&m[(i+1)%12]).sum()/(m[i]|m[(i+1)%12]).sum() for i in range(12))
            c=[np.array(np.where(x)).mean(1) for x in m]; j=max(np.hypot(*(c[i]-c[(i+1)%12])) for i in range(12))
            col=[(f[...,:3].astype(float)*(f[...,3:]/255)).sum((0,1))/(f[...,3]/255).sum() for f in fr]; fl=max(np.abs(col[i]-col[(i+1)%12]).max() for i in range(12))
            ok.append((io,j,fl))
    print(ver,'marche IoU min %.3f saut %.1f scint %.1f'%(min(o[0] for o in ok),max(o[1] for o in ok),max(o[2] for o in ok)))
