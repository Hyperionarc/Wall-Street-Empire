import sys,json,math
sys.path.insert(0,'/home/user/U2/tools/factory_ai')
import scenes_laiterie_axe as SA, inventaire_ouvertures_laiterie as IV
from PIL import Image, ImageDraw
ci=SA.cam_int(); ce=SA._camera_ext()
II=Image.open('ferme_bovins_int_v15@2x_g.png').convert('RGB'); EI=Image.open('ferme_bovins_ext_v11@2x_g.png').convert('RGB')
att=IV.attendu()
def quad(cam,e):
    i,g,ax,p,a,b,h,z1,nom=e
    z0,z1=(0.0,h) if g=='porte' else (h,z1)
    if ax=='v': pts=[(p,a,z0),(p,b,z0),(p,b,z1),(p,a,z1)]
    else: pts=[(a,p,z0),(b,p,z0),(b,p,z1),(a,p,z1)]
    return [tuple(2*c for c in cam.p(*q)) for q in pts]
def sheet(im,cam,sc,name):
    W=300;H=230; tiles=[]
    for e in att:
        q=quad(cam,e); xs=[x for x,y in q]; ys=[y for x,y in q]; cx=(min(xs)+max(xs))/2; cy=(min(ys)+max(ys))/2
        box=(int(cx-W/2),int(cy-H/2),int(cx+W/2),int(cy+H/2))
        t=Image.new('RGB',(W,H),(0,0,0)); t.paste(im.crop(box),(0,0)); d=ImageDraw.Draw(t)
        d.polygon([(x-box[0],y-box[1]) for x,y in q],outline=(255,0,255))
        d.text((4,2),e[0],fill=(255,255,0)); tiles.append(t)
    cols=6; rows=(len(tiles)+cols-1)//cols
    S=Image.new('RGB',(cols*W,rows*H))
    for k,t in enumerate(tiles): S.paste(t,((k%cols)*W,(k//cols)*H))
    S.save(name)
sheet(II,ci,2,'sheet_int.png'); sheet(EI,ce,2,'sheet_ext.png')
json.dump({e[0]:[quad(ci,e),quad(ce,e)] for e in att},open('quads.json','w'))
print('ok')
