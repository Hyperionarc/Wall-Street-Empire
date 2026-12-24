import sys,io,contextlib,json,math
sys.path.insert(0,'/home/user/U2/tools/factory_ai')
src=open('/home/user/U2/assets/_apercus/audit/reaudit_plan_laiterie_axe/controle_independant_v2.py').read()
cut=src.index("for rad in (0.3,0.4,0.5):")
g={'__name__':'x'}
with contextlib.redirect_stdout(io.StringIO()): exec(src[:cut],g)
S=g['S']; Z=g['Z']; PAS=S.PAS
m=json.load(open('/home/user/U2/assets/phase2_hd_cloud/pilote/_meta/ferme_bovins_int_v14_meta.json'))
print('zones',list(Z.keys()))
print('BU',S.BU); 
for n in dir(S):
    if n.isupper() and n in ('CP','HAY','FOIN','CORNADIS','TABLES','TABLES_FOIN','ABREUVOIRS_INT','LOCAL_VETO','SOINS','NURSERIE','CARROUSEL','CAR','BU','BLOCS','LOGETTES'): print(n,getattr(S,n))
def zon(x,y):
    k=(int(y/PAS),int(x/PAS)); return [c for c,G in Z.items() if 0<=k[0]<G.shape[0] and 0<=k[1]<G.shape[1] and G[k]]
from collections import defaultdict
agg=defaultdict(list)
for v in m['vaches']:
    agg[v[3]].append((round(v[0],2),round(v[1],2),round(v[2],2),zon(v[0],v[1])))
for k,L in agg.items():
    print(k,len(L))
    for e in L: print('   ',e)
