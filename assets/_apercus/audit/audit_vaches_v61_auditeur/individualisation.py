import sys,itertools; sys.path.insert(0,'.')
from mk import *
rob=[f'r{i:02d}' for i in range(1,13)]; dirs=['N','NE','E','SE','S','SO','O','NO']
gab={r['id']:r['gabarit'] for r in json.load(open(D['v61']+'index.json'))['robes']}
def S(ver,r,row,pose='vache_debout',fr=0):
    a=np.asarray(Image.open(D[ver]+f'{pose}_{r}@2x.png').convert('RGBA'))[row*224:(row+1)*224,fr*288:(fr+1)*288,3]; return a
for ver in ('v42','v6','v61'):
    res={}
    for row in (1,2,3):
        M={r:S(ver,r,row)>128 for r in rob}
        v=[(M[a]&M[b]).sum()/(M[a]|M[b]).sum() for a,b in itertools.combinations(rob,2) if gab[a]==gab[b]]
        w=[(M[a]&M[b]).sum()/(M[a]|M[b]).sum() for a,b in itertools.combinations(rob,2)]
        res[dirs[row]]=(np.mean(v),min(v),np.mean(w))
    print(ver,'IoU meme gabarit moy/min, toutes paires :',{k:tuple(round(float(x),3) for x in v) for k,v in res.items()})
# centroides et pieds vs v42
print('decalage centroide v61 - v42 (px @2x) ; ligne la plus basse (pieds) v61-v42 ; surface ratio')
mx=0; rows=[]
for r in rob:
    d=[];dy=[];sr=[]
    for row in range(8):
        a=S('v42',r,row)>128; b=S('v61',r,row)>128
        ya,xa=np.nonzero(a); yb,xb=np.nonzero(b)
        d.append(np.hypot(xa.mean()-xb.mean(),ya.mean()-yb.mean())); dy.append(yb.max()-ya.max()); sr.append(b.sum()/a.sum())
    rows.append((r,gab[r],max(d),np.mean(d),max(abs(np.array(dy))),np.mean(sr)))
    print(r,gab[r],'centroide max %.2f moy %.2f | pieds dy max %d | aire v61/v42 %.3f'%(max(d),np.mean(d),max(abs(np.array(dy))),np.mean(sr)))
# v6 vs v42 meme calcul
print('v6 vs v42:'); 
for r in rob[:12]:
    d=[]
    for row in range(8):
        a=S('v42',r,row)>128; b=S('v6',r,row)>128
        ya,xa=np.nonzero(a); yb,xb=np.nonzero(b); d.append(np.hypot(xa.mean()-xb.mean(),ya.mean()-yb.mean()))
    print(r,'max %.2f'%max(d),end=' | ')
print()
