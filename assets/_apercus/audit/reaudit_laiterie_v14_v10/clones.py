import sys,json,math,collections
sys.path.insert(0,'/home/user/U2/tools/factory_ai')
import vaches_sprites as V
m=json.load(open('/home/user/U2/assets/phase2_hd_cloud/pilote/_meta/ferme_bovins_int_v14_meta.json'))
cows=m['vaches']; CY=V.CYCLE_ROBES
idx=V.index()
ro=[CY[i%20] for i in range(len(cows))]
gab={r['id']:r['gabarit'] for r in idx['robes']}
# direction & ligne par vache (comme composer)
import random
info=[]
for i,(u,v,th,pose,z0) in enumerate(cows):
    esp,pl=V.POSES[pose]; e=idx['_e'][(esp,pl)]; d,s=V.direction(e,th)
    if pose=='traite' and s<0.93: esp,pl=V.POSES['debout']; e=idx['_e'][(esp,pl)]; d,s=V.direction(e,th)
    info.append((ro[i],gab.get(ro[i]),pl,d))
print('poses->planches',collections.Counter(i[2] for i in info))
print('robes',collections.Counter(ro)); print('gabarits',collections.Counter(i[1] for i in info))
# voisins : meme rangee (|du|<0.3) distance v<3.0
cl=0;tot=0;pairs=[]
for i in range(len(cows)):
    for j in range(i+1,len(cows)):
        a,b=cows[i],cows[j]
        if abs(a[0]-b[0])<0.3 and abs(a[1]-b[1])<3.0 and a[3] not in('veau','paire','veau_couche','traite'):
            tot+=1
            if info[i]==info[j]: cl+=1; pairs.append((i,j,info[i],a[:2],b[:2]))
print('voisins de rangee (<3 m):',tot,'paires identiques (robe,planche,dir):',cl)
for p in pairs: print(p)
# meme robe a moins de 2 voisins
cl2=sum(1 for i in range(len(cows)) for j in range(i+1,len(cows)) if math.hypot(cows[i][0]-cows[j][0],cows[i][1]-cows[j][1])<3.2 and ro[i]==ro[j] and cows[i][3] not in('veau','paire','veau_couche'))
print('paires meme robe a < 3,2 m (toute orientation):',cl2)
