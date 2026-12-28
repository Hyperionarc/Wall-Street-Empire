# usage: m61.py MODULE tag ids(csv|all) dirs(csv) [poil: 0|1|cartes]  -> renders debout frame0 cells @4x to tmp/m_<tag>_<id>_<dir>.png and prints auditor-metric grain
import sys,os,time,json; sys.path.insert(0,'/home/user/U2/tools/factory_ai')
import importlib, numpy as np
from PIL import Image
BV=importlib.import_module(sys.argv[1]); tag=sys.argv[2]; ids=sys.argv[3]; dirs=sys.argv[4].split(',')
poil={'0':False,'1':True,'cartes':'cartes'}[sys.argv[5] if len(sys.argv)>5 else '0']
tmp='/tmp/claude-0/s/008671911035/scratchpad/v/tmp'; os.makedirs(tmp,exist_ok=True)
def er(m,n):
    for _ in range(n): m=m&np.roll(m,1,0)&np.roll(m,-1,0)&np.roll(m,1,1)&np.roll(m,-1,1)
    return m
def metric(c2):
    a=np.asarray(c2.convert('RGBA')).astype(float); al=a[...,3]/255; mm=er(al>0.97,3)
    g=.3*a[...,0]+.59*a[...,1]+.11*a[...,2]; gy,gx=np.gradient(g); G_=np.hypot(gx,gy)[mm]
    L=np.abs(-4*g+np.roll(g,1,0)+np.roll(g,-1,0)+np.roll(g,1,1)+np.roll(g,-1,1))[mm]; return np.median(L[G_<np.percentile(G_,50)])
res={}
for R in BV.ROBES:
    if ids!='all' and R['id'] not in ids.split(','): continue
    rang=[q['id'] for q in BV.ROBES if q['gab']==R['gab']].index(R['id']); st=BV.Studio(samples=14)
    c=(BV.Cow(BV.profil_robe(R,rang),robe=R,poil=poil) if 'poil' in BV.Cow.__init__.__code__.co_varnames else BV.Cow(BV.profil_robe(R,rang),robe=R)); st.actors=[c]; c.pose(BV.pose_debout(0,2,{})); v=[]
    for d in dirs:
        st.set_dir(c.root,d); L=st.layers([c],tmp,samples=14,ssamples=4); cell=Image.fromarray(BV.compose(L),'RGBA'); cell.save(f'{tmp}/m_{tag}_{R["id"]}_{d}.png')
        v.append(metric(cell.resize((cell.width//2,cell.height//2),Image.LANCZOS)))
    res[R['id']]=float(np.mean(v)); print('GRAIN',R['id'],' '.join('%.2f'%x for x in v),'moy %.2f'%res[R['id']],flush=True)
print('MOYENNE %.2f'%np.mean(list(res.values())))
