import sys; sys.path.insert(0,'.')
from lib import *
def stats(esp,pose,gab,rob,dirs=None,sc=2):
    e=entry(esp,pose,gab); nf=e['frames']; a=atlas(f'{esp}_{gab}_{pose}_{rob}' if esp=='vache' else f'{esp}_{pose}_{rob}',sc)
    W,H=(288//(3-sc)*1,224//(3-sc)) if sc==1 else (288,224)
    if sc==1: W,H=144,112
    out={}
    for dn in (dirs or e['directions']):
        d=e['directions'].index(dn); cs=[cell(a,f,d,W,H) for f in range(nf)]
        al=[c[...,3]>128 for c in cs]
        # pixel change between consecutive frames (loop): fraction of union silhouette whose rgb changes by >40 or alpha toggles
        ch=[];top=[];area=[]
        for f in range(nf):
            g=(f+1)%nf; dif=np.abs(grey(cs[f])-grey(cs[g])).max(axis=2); u=al[f]|al[g]
            ch.append(((dif>40)&u).sum()/max(1,u.sum()))
        for f in range(nf):
            ys,xs=np.where(al[f]); top.append(ys.min()); area.append(al[f].sum())
        out[dn]=(np.mean(ch),max(ch),max(top)-min(top),(max(area)-min(area))/np.mean(area))
    return out
if __name__=='__main__':
    for pose in ('debout','mange','boit','rumine','leche','couchee','traite'):
        for gab,rob in (('g2','r01'),('g1','r03')):
            try: s=stats('vache',pose,gab,rob,sc=1)
            except Exception as ex: print(pose,gab,ex); continue
            print(pose,gab,{k:'chg %.1f%% max %.1f%% top %dpx aire %.1f%%'%(v[0]*100,v[1]*100,v[2],v[3]*100) for k,v in list(s.items())[:4]})
