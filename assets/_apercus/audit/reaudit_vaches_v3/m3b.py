import sys, itertools, math, json; sys.path.insert(0,'.')
import numpy as np
PPM=56.003
VEC={'S':(1,-1),'E':(1,1),'N':(-1,1),'O':(-1,-1),'NE':(0,1),'SE':(1,0),'SO':(0,-1),'NO':(-1,0)}
def tracks(e,dn):
    nf=e['frames']; adv=e['avance_par_frame_m']; vx,vy=VEC[dn]; n=math.hypot(vx,vy); ex=(vx/n+vy/n)/math.sqrt(2)*PPM; ey=(vx/n-vy/n)/math.sqrt(2)*PPM*0.5
    P=[np.array(e['pieds_px_2x'][f'{f}_{dn}']) for f in range(nf)]
    W=[p+np.array([0,0,0]) for p in P]
    Wg=[np.c_[p[:,0]+f*adv*ex,p[:,1]+f*adv*ey,p[:,2]] for f,p in enumerate(P)]
    idx=[[i] for i in range(4)]; cur=list(range(4))
    seq=[[ (P[0][i]) ] for i in range(4)]; seqg=[[Wg[0][i]] for i in range(4)]
    for f in range(nf-1):
        best=None
        for pm in itertools.permutations(range(4)):
            c=sum(np.hypot(*(Wg[f+1][pm[i]][:2]-Wg[f][cur[i]][:2])) for i in range(4))
            if best is None or c<best[0]: best=(c,pm)
        # cur[i] -> pm index in frame f+1 : here pm maps slot i -> index in f+1 ; slots follow
        new=[best[1][i] for i in range(4)]
        # permutations are defined over indices of frame f ordering; since cur is permuted, remap
        # simpler: match frame f hooves (by index) to f+1 indexes, then compose
        cur=[None]*4
        break
    return P,Wg
def steps(e,dn):
    nf=e['frames']; P,Wg=tracks(e,dn)
    # build leg chains by successive matching over indices
    chain=[list(range(4))]
    for f in range(nf-1):
        best=None
        for pm in itertools.permutations(range(4)):
            c=sum(np.hypot(*(Wg[f+1][pm[i]][:2]-Wg[f][chain[-1][i]][:2])) for i in range(4))
            if best is None or c<best[0]: best=(c,pm)
        chain.append([best[1][i] for i in range(4)])
    # chain[f][i] = index in frame f of leg i
    out=[]
    for i in range(4):
        sp=[];gd=[];z=[]
        for f in range(nf-1):
            a=P[f][chain[f][i]]; b=P[f+1][chain[f+1][i]]
            sp.append(float(np.hypot(*(b[:2]-a[:2])))); 
            a2=Wg[f][chain[f][i]]; b2=Wg[f+1][chain[f+1][i]]; gd.append(float(np.hypot(*(b2[:2]-a2[:2])))); z.append(float(a[2]))
        out.append((sp,gd,z))
    return out
def report(e,label):
    nf=e['frames']; adv=e['avance_par_frame_m']*PPM
    res={}
    for dn in e['directions']:
        o=steps(e,dn); res[dn]=(max(max(s[0]) for s in o),max(max(s[1]) for s in o))
    print(label,'frames',nf,'avance/frame %.1f px'%adv,'| saut max dans la cellule (px@2x, sprite) par direction:',{k:round(v[0]) for k,v in res.items()},'| ground:',{k:round(v[1]) for k,v in res.items()})
if __name__=='__main__':
    sys.path.insert(0,'/tmp/claude-0/s/008671911035/scratchpad/v3')
    import lib
    for e in lib.IDX['entrees']:
        if e['espece']=='vache' and e['pose']=='marche' and e['robes'][0] in ('r01','r03','r05'): report(e,e['robes'][0])
    d2=json.load(open('/home/user/U2/wall-street-empire/assets/vaches_v2/index.json'))
    for e in d2['entrees']:
        if e['espece']=='vache' and e['pose']=='marche' and e['gabarit']=='g2': report(e,'v2 g2')
