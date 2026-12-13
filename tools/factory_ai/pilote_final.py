#!/usr/bin/env python3
"""Finalisation du pilote aligné : brut FLUX -> sprite conforme au contrat (détourage géométrique, sol à épaisseur nulle, défrange), puis contrôle.
    /root/imggen/venv/bin/python pilote_final.py fpig_6x6:42 [--sortie assets/phase2_hd_cloud/pilote]
Le détourage ne dépend d'AUCUNE segmentation par réseau : le sol = le losange exact du contrat (tout ce qui dépasse sous les arêtes basses est supprimé),
les volumes = fond blanc connecté au bord retiré, borné à la silhouette du gabarit dilatée. Les mesures AVANT correction sont gardées (flanc brut, IoU)."""
import json, os, sys
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import contrat as K
import scenes_pilote as SP
RACINE = os.path.normpath(os.path.join(ICI, '..', '..'))
T = os.path.join(ICI, 'travail', 'pilote')
SORTIE = os.path.join(RACINE, 'assets', 'phase2_hd_cloud', 'pilote')


def nom_jeu(type_jeu):
    return K.C['types_sprites'].get(type_jeu)


def finalise(nom, seed, sortie=SORTIE, brut=None, suffixe='', post=None, palette=True):
    sc, meta = SP.SCENES[nom]()
    cam = sc.cam
    gab = sc.rendu().convert('RGB')
    br = Image.open(brut or os.path.join(T, f'{nom}_brut_{seed}.png')).convert('RGB')
    if br.size != gab.size:
        br = br.resize(gab.size, Image.LANCZOS)
    a = np.asarray(br).astype(int)
    # fond du rendu : couleur médiane des 4 coins (le modèle ne garde pas exactement le fond du gabarit) ; ombre portée sur le fond = même teinte, plus sombre
    dia = np.asarray(sc.masque_losange()) > 127
    vol = np.asarray(sc.masque_volumes()) > 40
    ext = 10
    # fond estimé par lissage des pixels loin du sujet (le modèle fait des dégradés de fond) ; ombre portée sur le fond = même teinte, plus sombre
    valide = ~ndi.binary_dilation(vol | dia, iterations=25)
    ok_bg = valide & ~(np.abs(a - np.median(a[valide], axis=0)).max(axis=2) > 60)
    w = ndi.gaussian_filter(ok_bg.astype(float), 45) + 1e-6
    bg = np.dstack([ndi.gaussian_filter(a[..., c] * ok_bg, 45) / w for c in range(3)])
    proche = (np.abs(a - bg).max(axis=2) <= 20)
    chroma = a / np.maximum(1, a.sum(axis=2, keepdims=True)); cbg = bg / np.maximum(1, bg.sum(axis=2, keepdims=True))
    ombre_fond = (np.abs(chroma - cbg).sum(axis=2) < 0.14) & (a.sum(axis=2) < bg.sum(axis=2) - 25)
    flot = (proche | (ombre_fond & ~ndi.binary_dilation(vol | dia, iterations=3))) & ~ndi.binary_erosion(dia, iterations=2)     # le sol du losange n'est jamais du fond
    lab, n = ndi.label(flot)
    bord = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    fond = np.isin(lab, list(bord))
    fg = ~fond
    permis = dia | ndi.binary_dilation(vol, iterations=ext)
    # (b) pixels de la parcelle brute sous les arêtes basses / hors silhouette permise = « flanc » ou débordement
    H_, W_ = fg.shape; yy, xx = np.mgrid[0:H_, 0:W_]
    (xt, yt), (xr_, yr_), (xb, yb), (xl_, yl_) = cam.losange()
    demi = (xr_ - xl_) / 2; cx_, cy_ = (xr_ + xl_) / 2, (yr_ + yl_) / 2
    interdit = (xx < xl_ - 2) | (xx > xr_ + 2) | (yy > cy_ + (demi - np.abs(xx - cx_)) * K.PENTE + 2)      # sous les arêtes basses ou au-delà des pointes
    flanc_brut = int((fg & interdit & ~permis & ~(ombre_fond | proche)).sum()); tot_fg = int(fg.sum())
    # (c) trous de fond dans le losange (le modèle a rétréci la parcelle) : comblés par la couleur voisine
    trou_dia = int((dia & fond).sum())
    rgb = a.copy().astype('float')
    if trou_dia:
        idx = ndi.distance_transform_edt(fond | ~dia, return_indices=True)[1]
        for c in range(3):
            rgb[..., c] = np.where(dia & fond, rgb[idx[0], idx[1], c][...], rgb[..., c])
    alpha = ((fg & permis) | dia)
    alpha = ndi.binary_fill_holes(alpha) & permis
    alpha |= dia
    alpha &= ~((yy > cy_ + (demi - np.abs(xx - cx_)) * K.PENTE + 1.0) & (xx >= xl_ - 1) & (xx <= xr_ + 1))      # rien ne dépasse sous les arêtes basses (sol à épaisseur nulle) : clôtures, rampes posées au bord
    # défrange : couleur des pixels du bord de la parcelle (hors volumes) recopiée de l'intérieur
    noyau = ndi.binary_erosion(alpha, iterations=3)
    bordp = alpha & ~noyau & ~ndi.binary_dilation(vol, iterations=2)
    idx = ndi.distance_transform_edt(~(noyau | vol), return_indices=True)[1]
    for c in range(3):
        rgb[..., c] = np.where(bordp, rgb[idx[0], idx[1], c], rgb[..., c])
    # alpha doux : losange antialiassé (sol), volumes durs
    al = np.where(dia, 1.0, 0.0)
    ad = np.asarray(sc.masque_losange()).astype(float) / 255
    al = np.maximum(ad, ((alpha & ~dia) * 1.0))
    al = ndi.gaussian_filter(al, 0.6) if False else al
    out = np.dstack([np.clip(rgb, 0, 255), al * 255]).astype('uint8')
    im = Image.fromarray(out, 'RGBA')
    if post:
        im = post(im, sc, meta)       # corrections après détourage (couleur du sol du jeu, véhicules posés), avant la palette
    miroir = K.C['miroir_build']['sprites'] and nom_jeu(meta['type']) in K.C['miroir_build']['sprites']
    if miroir:      # le build retourne ce nom de sprite : on livre le miroir pour que la lumière reste haut-gauche dans le jeu
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
    # palette 256 couleurs (contrat) ; l'alpha est conservé par quantification RGBA
    q = im.quantize(colors=256, method=Image.FASTOCTREE, dither=Image.NONE) if palette else im      # palette=False : PNG RGBA pleine qualité (phase créative, aucune contrainte de poids)
    os.makedirs(os.path.join(sortie), exist_ok=True)
    fich = os.path.join(sortie, nom + suffixe + '.png')
    q.save(fich, optimize=False, compress_level=3) if not palette else q.save(fich, optimize=True)
    # ancres + meta
    kx = cam.kx
    fx = (lambda x: im.width - x) if miroir else (lambda x: x)
    A = dict(largeur=im.width, hauteur=im.height, ancre_x=round(fx(cam.p(cam.Lu, cam.Lv)[0])), ancre_y=round(cam.p(cam.Lu, cam.Lv)[1]),
             ancre_centre_x=round(fx(cam.p(cam.Lu / 2, cam.Lv / 2)[0])), ancre_centre_y=round(cam.p(cam.Lu / 2, cam.Lv / 2)[1]),
             px_par_case=cam.wc, emprise_cases=list(meta['emprise']), px_par_m_haut=cam.kz, source='pilote aligné (gabarit à la projection du jeu + FLUX.2 klein, détourage géométrique)')
    ancf = os.path.join(sortie, 'ancres.json')
    anc = json.load(open(ancf)) if os.path.exists(ancf) else {}
    anc[nom + suffixe + '.png'] = A; json.dump(anc, open(ancf, 'w'), indent=1, ensure_ascii=False)
    m = dict(scene=nom, seed=seed, type_jeu=meta['type'], emprise=list(meta['emprise']), wc=cam.wc, canvas=[cam.W, cam.H], hauteur_max_m=meta['hauteur_max_m'],
             kz=cam.kz, sommet_haut_y=cam.p(0, 0)[1], sommet_gabarit_y=int(min(np.nonzero(vol.any(axis=1))[0].min(), cam.p(0, 0)[1])) if vol.any() else None, flanc_brut_px=flanc_brut, fg_brut_px=tot_fg, trou_losange_px=trou_dia, losange_px=int(dia.sum()),
             fond=list(sc.fond), miroir_build=bool(miroir), gabarit=os.path.relpath(os.path.join(T, f'{nom}_gabarit.png'), RACINE), face_l=meta.get('face_l'), face_r=meta.get('face_r'))
    mp = os.path.join(sortie, '_meta'); os.makedirs(mp, exist_ok=True)
    json.dump(m, open(os.path.join(mp, nom + suffixe + '.json'), 'w'), indent=1, ensure_ascii=False)
    gab.save(os.path.join(T, f'{nom}_gabarit.png'))
    return fich, m


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    for a in args:
        nom, seed = a.split(':'); print(finalise(nom, int(seed)))
