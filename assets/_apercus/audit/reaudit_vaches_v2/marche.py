import sys, itertools, math; sys.path.insert(0,'.')
from lib import *
PPM=56.003
VEC={'S':(1,-1),'E':(1,1),'N':(-1,1),'O':(-1,-1),'NE':(0,1),'SE':(1,0),'SO':(0,-1),'NO':(-1,0)}
def gl(dx,dy):
    s=dx*math.sqrt(2)/PPM; d=2*dy*math.sqrt(2)/PPM; return math.sqrt((s*s+d*d)/2)
def analyse(esp,pose,gab):
    e=entry(esp,pose,gab); nf=e['frames']; adv=e['avance_par_frame_m']; res={}
    for dn in e['directions']:
        vx,vy=VEC[dn]; n=math.hypot(vx,vy); ex=(vx/n+vy/n)/math.sqrt(2)*PPM; ey=(vx/n-vy/n)/math.sqrt(2)*PPM*0.5
        P=[e['pieds_px_2x'][f'{f}_{dn}'] for f in range(nf)]
        # world positions (body advances adv*ex per frame)
        W=[[(p[0]+f*adv*ex,p[1]+f*adv*ey,p[2]) for p in P[f]] for f in range(nf)]
        # tracks via best permutation between consecutive frames
        perm=[list(range(4))]
        for f in range(nf):
            g=(f+1)%nf; shift=nf*adv if g==0 else 0
            best=None
            for pm in itertools.permutations(range(4)):
                c=sum(math.hypot(W[g][pm[i]][0]+(shift*ex)-W[f][i][0],W[g][pm[i]][1]+shift*ey-W[f][i][1]) for i in range(4))
                if best is None or c<best[0]: best=(c,pm)
            perm.append(best[1])
        # follow leg i across frames
        steps=[[] for _ in range(4)]; zs=[[] for _ in range(4)]
        for i in range(4):
            idx=i
            for f in range(nf):
                g=(f+1)%nf; shift=nf*adv if g==0 else 0
                pm=perm[f+1]; j=pm[idx]
                a=W[f][idx]; b=W[g][j]
                steps[i].append(gl(b[0]+shift*ex-a[0],b[1]+shift*ey-a[1])); zs[i].append(a[2]); idx=j
        res[dn]=(steps,zs)
    return e,res
if __name__=='__main__':
    for gab in ('g1','g2','g3','g4'):
        e,res=analyse('vache','marche',gab)
        print(gab,'adv/frame',e['avance_par_frame_m'],'fps',e['fps'],'vitesse corps %.2f m/s'%(e['avance_par_frame_m']*e['fps']))
        for dn,(st,zs) in res.items():
            mx=max(max(s) for s in st); planted=[s for s,z in zip(st,zs) for s,z in zip(s,z) if z<0.03]
            print('  ',dn,'plus grand pas d un sabot %.2f m (%.0f px)'%(mx,mx*PPM),'| pas des sabots au sol (patinage) max %.3f m'%max(planted),'| frames en l air (z>0.03) par patte',[sum(1 for z in zz if z>0.03) for zz in zs],'zmax %.2f'%max(max(z) for z in zs))
