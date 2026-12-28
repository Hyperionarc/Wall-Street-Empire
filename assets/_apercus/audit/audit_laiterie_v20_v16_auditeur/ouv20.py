import sys,json,numpy as np
sys.path.insert(0,'/home/user/U2/tools/factory_ai')
import scenes_laiterie_axe as SA, inventaire_ouvertures_laiterie as IV
from PIL import Image, ImageDraw, ImageFilter
ci=SA.cam_int(); ce=SA._camera_ext(); att=IV.attendu()
def quad(cam,e):
    i,g,ax,p,a,b,h,z1,nom=e
    z0,z1=(0.0,h) if g=='porte' else (h,z1)
    pts=[(p,a,z0),(p,b,z0),(p,b,z1),(p,a,z1)] if ax=='v' else [(a,p,z0),(b,p,z0),(b,p,z1),(a,p,z1)]
    return [tuple(2*c for c in cam.p(*q)) for q in pts]
def pm(poly,shape):
    m=Image.new('L',(shape[1],shape[0]),0); ImageDraw.Draw(m).polygon([tuple(p) for p in poly],fill=255); return m
def measure(img,alpha,cam):
    a_full=np.asarray(img).astype(float); out={}
    for e in att:
        q=quad(cam,e); xs=[p[0] for p in q]; ys=[p[1] for p in q]
        pad=20; x0=int(max(0,min(xs)-pad)); x1=int(min(a_full.shape[1],max(xs)+pad)); y0=int(max(0,min(ys)-pad)); y1=int(min(a_full.shape[0],max(ys)+pad))
        if x1-x0<5 or y1-y0<5: out[e[0]]=None; continue
        a=a_full[y0:y1,x0:x1]; al=alpha[y0:y1,x0:x1]; q2=[(x-x0,y-y0) for x,y in q]
        m=pm(q2,a.shape[:2])
        mi=np.asarray(m.filter(ImageFilter.MinFilter(7)))>0
        ring=(np.asarray(m.filter(ImageFilter.MaxFilter(25)))>0)&~(np.asarray(m.filter(ImageFilter.MaxFilter(9)))>0)
        vis=al>200; ring&=vis
        if (mi&vis).sum()<20 or ring.sum()<20: out[e[0]]=None; continue
        d=np.linalg.norm(a[mi&vis].mean(0)-a[ring].mean(0)); sd=a[mi&vis].std(0).mean()
        out[e[0]]=(round(d,1),round(sd,1),int(mi.sum()),round(float((al[mi]<200).mean()),2))
    return out
P='/home/user/U2/assets/phase2_hd_cloud/pilote/'
res={}
for lab,(n,cam) in {'int_v20':('ferme_bovins_int_v20@2x',ci),'ext_v16':('ferme_bovins_ext_v16@2x',ce),'int_v18':('ferme_bovins_int_v18@2x',ci),'ext_v14':('ferme_bovins_ext_v14@2x',ce)}.items():
    im=Image.open(P+n+'.png').convert('RGBA'); al=np.asarray(im)[...,3]; bg=Image.new('RGBA',im.size,(60,64,72,255)); bg.alpha_composite(im)
    res[lab]=measure(bg.convert('RGB'),al,cam)
json.dump(res,open('ouv18.json','w'))

print('id | int20 d/sd | ext16 | int18 d | ext14 d | ecart')
mx=0
for e in att:
    k=e[0]; f=lambda r: ('%s/%s'%(r[k][0],r[k][1])) if r[k] else 'None'
    a=res['int_v20'][k]; b=res['int_v18'][k]; c=res['ext_v16'][k]; d=res['ext_v14'][k]
    di=abs(a[0]-b[0]) if a and b else 0; de=abs(c[0]-d[0]) if c and d else 0; mx=max(mx,di,de)
    print(k,'|',f(res['int_v20']),'|',f(res['ext_v16']),'|',b[0] if b else None,'|',d[0] if d else None,'| %.1f %.1f'%(di,de))
print('ecart max',mx)
