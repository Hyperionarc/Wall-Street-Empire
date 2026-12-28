import sys, numpy as np, glob, os
from PIL import Image
tag=sys.argv[1]; T='/tmp/claude-0/s/008671911035/scratchpad/v/tmp/'
def comps(m):
    H,W=m.shape; lab=np.zeros((H,W),np.int32); n=0; sizes=[]
    ys,xs=np.nonzero(m)
    for y0,x0 in zip(ys,xs):
        if lab[y0,x0]: continue
        n+=1; st=[(y0,x0)]; lab[y0,x0]=n; c=0
        while st:
            y,x=st.pop(); c+=1
            for dy in (-1,0,1):
                for dx in (-1,0,1):
                    yy=y+dy; xx=x+dx
                    if 0<=yy<H and 0<=xx<W and m[yy,xx] and not lab[yy,xx]: lab[yy,xx]=n; st.append((yy,xx))
        sizes.append(c)
    return sizes
bad=0; tot=0
for f in sorted(glob.glob(f'{T}m_{tag}_*.png')):
    a=np.asarray(Image.open(f).convert('RGBA'))[...,3]>128; s=sorted(comps(a),reverse=True); tot+=1
    ex=[x for x in s[1:] if x>=8]
    if ex: bad+=1; print('DETACHE',os.path.basename(f),ex)
print('cellules',tot,'avec composante detachee',bad)
