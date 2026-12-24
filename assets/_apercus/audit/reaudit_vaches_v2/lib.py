import numpy as np, json
from PIL import Image
D='/home/user/U2/wall-street-empire/assets/vaches_v2/'
IDX=json.load(open(D+'index.json'))
D8=IDX['directions8']
def atlas(name,sc=2):
    im=Image.open(D+f'{name}@{sc}x.png').convert('RGBA'); return np.asarray(im).astype(np.float32)
def cell(a,f,d,W=288,H=224):
    return a[d*H:(d+1)*H, f*W:(f+1)*W]
def grey(c,bg=226):
    al=c[...,3:4]/255.0; return (c[...,:3]*al+bg*(1-al))
def entry(esp,pose,gab):
    for e in IDX['entrees']:
        if e['espece']==esp and e['pose']==pose and e.get('gabarit','std')==gab: return e
