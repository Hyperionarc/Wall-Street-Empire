import json,numpy as np,itertools
from PIL import Image
V4='/home/user/U2/wall-street-empire/assets/vaches_v4/'; V3='/home/user/U2/wall-street-empire/assets/vaches_v3/'
def cells(path,cw,ch,rows,cols=1):
    a=np.asarray(Image.open(path).convert('RGBA')).astype(float)
    return [[a[r*ch:(r+1)*ch,c*cw:(c+1)*cw] for c in range(a.shape[1]//cw)] for r in range(a.shape[0]//ch)]
def edge_width(c):
    # largeur de transition d alpha (pixels avec 0.1<alpha<0.9) / perimetre
    al=c[...,3]/255; m=al>0.5
    per=(m[:,1:]!=m[:,:-1]).sum()+(m[1:]!=m[:-1]).sum()
    soft=((al>0.1)&(al<0.9)).sum(); return soft/max(per,1)
def lap_var(c):
    al=c[...,3]/255; g=(.3*c[...,0]+.59*c[...,1]+.11*c[...,2]); m=al>0.97
    from numpy import roll
    L=-4*g+roll(g,1,0)+roll(g,-1,0)+roll(g,1,1)+roll(g,-1,1)
    mm=m&roll(m,1,0)&roll(m,-1,0)&roll(m,1,1)&roll(m,-1,1)
    # erode 2 px more pour ignorer le bord
    for _ in range(2): mm=mm&roll(mm,1,0)&roll(mm,-1,0)&roll(mm,1,1)&roll(mm,-1,1)
    return L[mm].var() if mm.sum()>50 else np.nan, mm.sum()
rob=[f'r{i:02d}' for i in range(1,13)]
out={}
for ver,D,cw,ch,suf in (('v3',V3,144,112,'@1x'),('v4',V4,144,112,'@1x')):
    ew=[];lv=[]
    for r in rob:
        R=cells(D+f'vache_debout_{r}{suf}.png',cw,ch,8)
        for row in range(8):
            c=R[row][0]; ew.append(edge_width(c)); lv.append(lap_var(c)[0])
    print(ver,'@1x edge transition px/perimetre moyen %.3f'%np.nanmean(ew),'| variance Laplacien interieur (nettete/bruit) moyenne %.1f'%np.nanmean(lv))
# robes distinctes : meme direction SE ligne 3, @1x
for ver,D in (('v3',V3),('v4',V4)):
    S={};A={}
    for r in rob:
        c=cells(D+f'vache_debout_{r}@2x.png',288,224,8)[3][0]; S[r]=c[...,3]>128; A[r]=c
    gab={r['id']:r['gabarit'] for r in json.load(open(D+'index.json'))['robes']}
    ious=[];dif=[];allpairs=[]
    for a,b in itertools.combinations(rob,2):
        iou=(S[a]&S[b]).sum()/(S[a]|S[b]).sum(); m=S[a]&S[b]
        d=np.abs(A[a][...,:3]-A[b][...,:3]).mean(axis=2)[m].mean()
        allpairs.append((a,b,iou,d))
        if gab[a]==gab[b]: ious.append(iou); dif.append(d)
    print(ver,'meme gabarit: IoU silhouette moy %.3f min %.3f ; difference couleur moyenne (niveaux/255) moy %.1f min %.1f'%(np.mean(ious),min(ious),np.mean(dif),min(dif)))
    dd=sorted(allpairs,key=lambda t:t[3])[:4]; print('   paires les plus proches (diff couleur):',[(a,b,round(d,1)) for a,b,i,d in dd])
    # statistique de robe : fraction blanc / sombre / rouge sur le corps
    for r in rob:
        c=A[r]; m=S[r]; rgb=c[...,:3][m]; lum=rgb.mean(1); red=(rgb[:,0]-rgb[:,2])>35
        print('   ',r,gab[r],'blanc %.0f%% sombre %.0f%% roux %.0f%%'%(100*(lum>170).mean(),100*(lum<70).mean(),100*red.mean()))
