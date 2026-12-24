import sys; sys.path.insert(0,'.')
from marche import *
import numpy as np
def run(e,label,robe=None):
    e2,res=analyse(e); nf=e['frames']; out={}
    allmx=0; allslip=0; sh=[]; nsw=[]; zmax=0
    for dn,(st,zs) in res.items():
        mx=max(max(s) for s in st); allmx=max(allmx,mx)
        pl=[s for s_,z_ in zip(st,zs) for s,z,z2 in zip(s_,z_,z_[1:]+z_[:1]) if z<0.02 and z2<0.02]
        if pl: allslip=max(allslip,max(pl))
        for s_,z_ in zip(st,zs):
            sw=[s for s,z,z2 in zip(s_,z_,z_[1:]+z_[:1]) if z>=0.02 or z2>=0.02]
            if not sw: continue
            sw2=sorted(sw)[::-1]; sh.append(sum(sw2[:2])/sum(sw)); nsw.append(sum(1 for s in sw if s>=0.25*max(sw2)))
        zmax=max(zmax,max(max(z) for z in zs))
    return allmx,allslip,np.mean(sh),np.min(nsw),np.mean(nsw),zmax
if __name__=='__main__':
    for e in [x for x in IDX['entrees'] if x['espece']=='vache' and x['pose']=='marche']:
        r=e['robes'][0]; mx,sl,sh,nmin,nmean,z=run(e,r)
        print(r,e['gabarit'],'v %.2f m/s'%(e['avance_par_frame_m']*e['fps']),'| saut sabot max %.0f px@2x (%.2f m) | slip appui max %.1f px (%.3f m) | 2 plus grandes = %.0f%% | frames >=25%% du max : min %d moy %.1f | z %.2f'%(mx*56,mx,sl*56,sl,sh*100,nmin,nmean,z))
    e=ent('veau','marche'); mx,sl,sh,nmin,nmean,z=run(e)
    print('veau v %.2f m/s'%(e['avance_par_frame_m']*e['fps']),'| saut max %.0f px@2x (%.2f m) | slip %.1f px | 2 plus grandes %.0f%% | frames>=25%% min %d moy %.1f z %.2f'%(mx*56,mx,sl*56,sh*100,nmin,nmean,z))
