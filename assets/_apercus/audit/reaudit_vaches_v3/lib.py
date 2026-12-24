import numpy as np, json
from PIL import Image
D='/home/user/U2/wall-street-empire/assets/vaches_v3/'
IDX=json.load(open(D+'index.json'))
D8=IDX['directions8']
def atlas(name,sc=2):
    im=Image.open(D+f'{name}@{sc}x.png').convert('RGBA'); return np.asarray(im).astype(np.float32)
def cell(a,f,d,W=288,H=224):
    return a[d*H:(d+1)*H, f*W:(f+1)*W]
BG=np.array([60,64,72],np.float32)
def grey(c,bg=None):
    bg=BG if bg is None else bg
    al=c[...,3:4]/255.0; return (c[...,:3]*al+bg*(1-al))
def entry(esp,pose,gab):
    for e in IDX['entrees']:
        if e['espece']==esp and e['pose']==pose and e.get('gabarit','std')==gab: return e
def ent(esp,pose,robe=None,gab='std'):
    for e in IDX['entrees']:
        if e['espece']==esp and e['pose']==pose and (robe is None or robe in (e.get('robes') or [None])) and (esp!='veau' and esp!='eleveur_biberon' or True): 
            if robe is None and esp in('veau','eleveur_biberon') : return e
            if robe is not None: return e
def fich(e,robe=None,sc=2):
    f=e['fichier_%dx'%sc]; return f.replace('{robe}',robe) if robe else f
def at(e,robe=None,sc=2):
    im=Image.open(D+fich(e,robe,sc)).convert('RGBA'); return np.asarray(im).astype(np.float32)
