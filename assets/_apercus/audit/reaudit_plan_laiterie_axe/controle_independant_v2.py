import sys, math, numpy as np
sys.path.insert(0,'/home/user/U2/tools/factory_ai')
import scenes_laiterie_axe as S
from collections import deque
PAS=S.PAS
Z=S.zones()
def rect(G,r,val=True): S._rect(G,r,val)
def disk_erode(G,rad):
    k=int(round(rad/PAS)); out=np.ones_like(G)
    H,W=G.shape; P=np.pad(G,k,constant_values=False)
    for dy in range(-k,k+1):
        for dx in range(-k,k+1):
            if dy*dy+dx*dx<=k*k+0.5: out&=P[k+dy:k+dy+H,k+dx:k+dx+W]
    return out
def fill4(E,seed):
    H,W=E.shape; s=(int(seed[1]/PAS),int(seed[0]/PAS))
    if not E[s]: return None
    seen=np.zeros_like(E); seen[s]=True; q=deque([s])
    while q:
        y,x=q.popleft()
        for dy,dx in ((1,0),(-1,0),(0,1),(0,-1)):
            ny,nx=y+dy,x+dx
            if 0<=ny<H and 0<=nx<W and E[ny,nx] and not seen[ny,nx]: seen[ny,nx]=True; q.append((ny,nx))
    return seen
def build(comp,extra=()):
    G=np.zeros((S.NV,S.NU),bool)
    for c in comp: G|=Z[c]
    for r in S.ABREUVOIRS_INT+[S.LOCAL_VETO]+S.SOINS+list(extra): rect(G,r,False)
    return G
def test(rad,extra=(),starts='allee'):
    Ga=build(('A','passages','bout','funnel','carrousel'),extra)
    Gr=build(('A','passages','bout','exit','ouest','sud','lane','paddock','p2','soins_lane'),extra)
    Ea=disk_erode(Ga,rad); Er=disk_erode(Gr,rad)
    fa=fill4(Ea,S.point_entree_carrousel()); fr=fill4(Er,S.point_sortie_carrousel())
    res={}
    bad=[]
    for l in S.logettes():
        al=S.BU[l['allee']]
        pts={'allee':((al[0]+al[1])/2,l['v']),'arriere':S.point_arriere(l)}
        p=pts[starts]; k=(int(p[1]/PAS),int(p[0]/PAS))
        a=bool(fa is not None and fa[k]); r=bool(fr is not None and fr[k])
        res[l['bloc']]=res.get(l['bloc'],[0,0,0]); res[l['bloc']][0]+=1; res[l['bloc']][1]+=a; res[l['bloc']][2]+=r
        if not (a and r): bad.append((l['rang'],l['bloc'],l['i']))
    return res,bad,fa,fr
for rad in (0.3,0.4,0.5):
    for st in ('allee','arriere'):
        res,bad,fa,fr=test(rad,starts=st)
        print('rayon',rad,'depart',st,{k:tuple(v) for k,v in res.items()},'ruptures',len(bad))
# contre-epreuve : bloquer A1 a la sortie nord du bloc 1
res,bad,_,_=test(0.3,extra=[(S.BU['A1'][0],S.CP[0][0],S.BU['A1'][1],S.CP[0][0]+0.7)])
print('contre-epreuve (auge sur A1) ruptures',len(bad))
# paddock
Gp=build(('exit','ouest','sud','lane','paddock')); Ep=disk_erode(Gp,0.3); f=fill4(Ep,S.point_sortie_carrousel())
pp=(S.PADDOCK[0]+2.0,35.0); print('sortie->paddock par couloirs propres:', bool(f[int(pp[1]/PAS),int(pp[0]/PAS)]))
# surface commune entree/paddock
Zin=Z['A']|Z['passages']|Z['bout']|Z['funnel']|Z['carrousel']; Zpad=Z['exit']|Z['ouest']|Z['sud']|Z['lane']
print('surface commune aller / chemin paddock (zones):', round((Zin&Zpad).sum()*PAS*PAS,2),'m2')
# equipement dans un couloir
cor=np.zeros_like(Z['A'])
for c in ('A','passages','bout','funnel','exit','ouest','sud','lane','soins_lane','p2'): cor|=Z[c]
for nom,rs in (('abreuvoirs',S.ABREUVOIRS_INT),('local_veto',[S.LOCAL_VETO]),('soins',S.SOINS)):
    G=np.zeros_like(cor)
    for r in rs: rect(G,r)
    print(nom,'recouvrement avec couloirs',round((G&cor).sum()*PAS*PAS,2),'m2')
# largeurs independantes : demi-largeur libre le long des axes (erosion croissante)
Gall=np.zeros_like(cor)
for c in Z: Gall|=Z[c]
for r in S.ABREUVOIRS_INT+[S.LOCAL_VETO]+S.SOINS: rect(Gall,r,False)
def larg(pts):
    # plus grande largeur w (pas 0.1) telle que tous les points sont survivants a une erosion w/2
    for w in np.arange(5.0,0.5,-0.1):
        E=disk_erode(Gall,w/2-1e-6)
        if all(E[int(p[1]/PAS),int(p[0]/PAS)] for p in pts): return round(float(w),1)
    return 0
def seg(a,b,n=12): return [(a[0]+(b[0]-a[0])*t/n,a[1]+(b[1]-a[1])*t/n) for t in range(n+1)]
tests={'A1':seg((27.4,5),(27.4,34)),'A2':seg((39.4,5),(39.4,34)),'passage1':seg((22,13.3),(45,13.3)),'passage2':seg((22,24.9),(45,24.9)),
 'allee_bout':seg((22,36.5),(45,36.5)),'couloir_ouest':seg((22,39),(22,54)),'couloir_sud':seg((22,53.7),(46,53.7)),'sortie':seg((24.5,47.2),(29.3,47.2)),
 'lane_sud_est':seg((46,53.7),(48.4,53.7))+seg((48.4,53.7),(48.4,46)),'portail_paddock':seg((48.8,46.4),(51.2,46.4)),'passage2_paddock':seg((45,24.9),(50.6,24.9)),'goulot':seg((33.4,41.6),(33.4,42.9),4),
 'soins_lane':seg((40.1,44.5),(40.1,51.5))}
for n,p in tests.items(): print('largeur',n,larg(p),'m')
# ruban A1/A2 : largeur le long de l'axe diagonal
print('ruban A1 diag',larg(seg((27.4,39.3),(32.0,41.2),8)),'ruban A2 diag',larg(seg((39.4,39.3),(34.8,41.2),8)))
# aires d'attente : plus grand disque, aire de funnel
Gf=Z['funnel'].copy()
for r in S.ABREUVOIRS_INT+[S.LOCAL_VETO]+S.SOINS: rect(Gf,r,False)
# restreindre a v>=38.1 (hors etable)
Gf[:int(38.1/PAS),:]=False
print('aire des couloirs d\'entree (sous la cloison) m2',round(Gf.sum()*PAS*PAS,1))
for w in np.arange(2.0,5.0,0.1):
    if not disk_erode(Gf,w/2).any(): print('plus grand disque inscrit dans les couloirs d entree ~',round(w-0.1,1),'m de diametre'); break

print('--- diagnostic largeur point par point')
Es={}
def E_(w):
    k=round(w,1)
    if k not in Es: Es[k]=disk_erode(Gall,k/2-1e-6)
    return Es[k]
def wpt(p):
    for w in np.arange(4.0,0.5,-0.1):
        if E_(w)[int(p[1]/PAS),int(p[0]/PAS)]: return round(float(w),1)
    return 0
for n in ('passage1','allee_bout','couloir_ouest','lane_sud_est','soins_lane'):
    pts=tests[n]; ws=[wpt(p) for p in pts]; i=int(np.argmin(ws)); print(n,'min',ws[i],'au point',tuple(round(x,1) for x in pts[i]),'valeurs',ws)

print('--- ruban axe exact')
def onseg(a,b,t): return (a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t)
for nm,(a,b) in (('A1',((27.4,38.9),(33.4,41.3))),('A2',((39.4,38.9),(33.4,41.3)))):
    ws=[(round(t,2),wpt(onseg(a,b,t))) for t in (0,0.1,0.2,0.3,0.4,0.5,0.6,0.7)]
    print(nm,ws)
print('coude A1 vertical',[wpt((27.4,v)) for v in (38.0,38.4,38.8)])

print('--- fusion rubans')
g1=np.zeros_like(Z['A']); g2=np.zeros_like(Z['A']); S._poly(g1,S.ruban(S.A1S)); S._poly(g2,S.ruban(S.A2S))
ov=g1&g2; print('recouvrement rubans A1/A2',round(ov.sum()*PAS*PAS,2),'m2 ; aire A1',round(g1.sum()*PAS*PAS,1),'A2',round(g2.sum()*PAS*PAS,1))
yy,xx=np.where(g1[int(38.1/PAS):]); 
print('ruban A1 etendue u',xx.min()*PAS,xx.max()*PAS,'v',(yy.min()+int(38.1/PAS))*PAS,(yy.max()+int(38.1/PAS))*PAS)
# longueur de file : axe A1 : 1.0 + 6.46 m
print('longueur axe ruban',1.0+math.hypot(6,2.4),'m ; capacite file (2 vaches de front a 2,6 m chacune) ~',round(2*(1.0+math.hypot(6,2.4))/2.6*2,0))
