import sys,itertools; sys.path.insert(0,'.')
from lib import *
rob={r['id']:r['gabarit'] for r in IDX['robes']}
res={}
poses=[('debout',[0,1],'E'),('debout',[0],'SE'),('debout',[0],'N'),('marche',[0,6],'E'),('mange',[0,2],'SE'),('boit',[0,3],'E'),('rumine',[0],'NE'),('couchee',[0,2],'SO'),('traite',[0],'NE'),('leche',[0],'SO'),('recule',[0],'E')]
cache={}
def sil(r,pose,f,dn):
    k=(r,pose)
    if k not in cache:
        e=ent('vache',pose,r); cache[k]=(at(e,r),e)
    a,e=cache[k]; d=e['directions'].index(dn); return cell(a,f,d)[...,3]>128
def iou(a,b): return (a&b).sum()/max(1,(a|b).sum())
worst=[]
allv=[]; cross=[]
for pose,fr,dn in poses:
    for f in fr:
        S={r:sil(r,pose,f,dn) for r in rob}
        for a,b in itertools.combinations(sorted(S),2):
            v=iou(S[a],S[b]); (allv if rob[a]==rob[b] else cross).append(v)
            if rob[a]==rob[b]: worst.append((round(v,3),a,b,pose,f,dn))
worst.sort(reverse=True)
print('paires intra-gabarit : n',len(allv),'IoU max %.3f moyenne %.3f min %.3f'%(max(allv),np.mean(allv),min(allv)))
print('pires:',worst[:8]); print('part >= 0,985 :',sum(v>=0.985 for v in allv),'/',len(allv),'; >=0,95 :',sum(v>=0.95 for v in allv))
print('paires inter-gabarit : moyenne %.3f max %.3f'%(np.mean(cross),max(cross)))
# par pose max
for pose,fr,dn in poses:
    m=[w for w in worst if w[3]==pose]; print(pose,'IoU max intra',m[0][0] if m else None)
