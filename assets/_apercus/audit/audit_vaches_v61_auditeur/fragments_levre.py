import sys; sys.path.insert(0,'.')
exec(open('cc.py').read().split("rob=[")[0])
rob=[f'r{i:02d}' for i in range(1,13)]; dirs=['N','NE','E','SE','S','SO','O','NO']
import time
for ver in ('v42','v6','v61'):
    cells=0; tot=0; ex=[]; t=time.time()
    for r in rob:
        a=np.asarray(Image.open(D[ver]+f'vache_debout_{r}@4x.png').convert('RGBA'))[...,3]
        for row in range(8):
            c=a[row*448:(row+1)*448,0:576]>128
            cs=comps(c); extra=[k for k in cs[1:] if k[0]>=8]
            if extra: cells+=1; tot+=len(extra); ex.append((r,dirs[row],[(k[0],round(k[1]),round(k[2])) for k in extra]))
    print(ver,'cellules avec fragment detache (alpha>128, >=8 px @2x):',cells,'/96 ; fragments',tot,'%.0fs'%(time.time()-t))
    print('  ',ex[:30])
