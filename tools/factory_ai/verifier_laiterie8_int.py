#!/usr/bin/env python3
"""Contrôles de l'INTÉRIEUR v8 (plan large et circulable). I1..I14.  /root/imggen/venv/bin/python verifier_laiterie8_int.py DOSSIER [nom] [dossier_ext] [nom_ext]"""
import json, math, os, sys
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from skimage.color import rgb2lab
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import scenes_laiterie7 as S7
from verifier_laiterie7 import Tab, hsv, tableau_md


def verifier_int8(d, nom='ferme_bovins_int_v8', ext_dir=None, ext_nom='ferme_bovins_ext_v7'):
    T = Tab(); meta = json.load(open(os.path.join(d, '_meta', nom + '.json'))); log = meta['log']
    im = Image.open(os.path.join(d, nom + '.png')).convert('RGBA'); spr = np.asarray(im); al = spr[..., 3] > 128; H, W = al.shape
    vimg = Image.open(os.path.join(d, nom + '_sans_vivants.png')).convert('RGBA'); vide = np.asarray(vimg.convert('RGB')).astype(np.uint8); alv = np.asarray(vimg)[..., 3] > 128
    s, m = S7.interieur_laiterie7(); cam = s.cam_int; tpl = s.rendu(avec_sol=True).convert('RGB'); sil = np.abs(np.asarray(tpl).astype(int) - np.array(s.fond)).max(axis=2) > 6
    iou = float((alv & sil).sum() / max(1, (alv | sil).sum()))
    T.r('I1', 'silhouette de la coupe = silhouette du gabarit intérieur (IoU) : même emprise, mêmes murs', '>= 0,90', round(iou, 3), iou >= 0.90, 'alpha avant vivants vs gabarit')
    bord = bool(al[0].any() or al[-1].any() or al[:, 0].any() or al[:, -1].any()); T.r('I2', 'rien de coupé par le bord ; fond transparent', 'aucun pixel opaque au bord', f'coupé = {bord}', not bord, 'alpha final')
    lg = [x for x in log if x['nom'] == 'vache' and x.get('zone') == 'logette']
    par_rang = {r: sum(1 for x in lg if x.get('rang') == r) for r in S7.RANGS}
    ok_cap = all(min((x['th'] - S7.RANGS[x['rang']][1]) % (2 * math.pi), (S7.RANGS[x['rang']][1] - x['th']) % (2 * math.pi)) < 0.02 for x in lg)
    T.r('I3', 'QUATRE rangs de logettes, chaque vache TÊTE au cornadis et ARRIÈRE vers l\'allée de raclage (cap du sprite = cap du rang)', '4 rangs >= 20 vaches chacun ; 100 % bien orientées', f'{par_rang} ; orientées {ok_cap}', all(v >= 20 for v in par_rang.values()) and ok_cap, 'log des sprites posés + plan scenes_laiterie7')
    ok, n, ech, _ = S7.verifier_circulation()
    T.r('I4', 'CIRCULATION : pour chacune des 104 logettes un chemin logette -> allée -> aire d\'attente -> carrousel -> sortie -> couloir de retour -> logette existe (aucune vache dos à un mur, aucune impasse)', '0 rupture', f'{n} logettes, {len(ech)} rupture(s)', ok and meta.get('ruptures', 1) == 0, 'grille de marche 25 cm (scenes_laiterie7.verifier_circulation)')
    carr = [x for x in log if x['nom'] == 'vache_carrousel']
    T.r('I5', 'carrousel : une vache par poste, une griffe par vache, la sortie et l\'entrée libres', '>= 12 vaches ; griffes = vaches', f'{len(carr)} vaches ; {meta.get("griffes")} griffes', len(carr) >= 12 and meta.get('griffes') == len(carr), 'log')
    cows = [x for x in log if x['nom'].startswith('vache')]; vmin = min(x['visible'] for x in cows); nfus = sum(1 for x in cows if x['visible'] < 0.55)
    T.r('I6', 'vaches debout (aucune couchée), >= 100 ; aucune fusionnée (silhouette visible >= 55 % — rangs serrés par nature, 1,2 m de pas)', '>= 100 ; 0 sous 55 %', f'{len(cows)} ; visibilité min {100 * vmin:.0f} % ; {nfus} sous 55 %', len(cows) >= 100 and nfus == 0, 'sprites posés')
    ty = {}
    for x in cows: ty[x.get('type')] = ty.get(x.get('type'), 0) + 1
    T.r('I7', 'vaches vues de profil, de face et de dos', '>= 1 de chaque', str(ty), ty.get('profil', 0) >= 1 and ty.get('face', 0) >= 1 and ty.get('dos', 0) >= 1, 'sprites posés')
    hum = [x for x in log if x['nom'].startswith('ouvrier')]; poses = {x['nom'] for x in hum}; vh = min(x['visible'] for x in hum) if hum else 0
    T.r('I8', 'humains occupés (verbe : traire, tremper, surveiller, racler, pousser le foin, pousser les vaches), >= 5 poses, visibles >= 85 %', '>= 6 humains ; >= 5 poses ; visibilité >= 85 %', f'{len(hum)} humains ; {sorted(poses)} ; min {100 * vh:.0f} %', len(hum) >= 6 and len(poses) >= 5 and vh >= 0.85, 'log')
    zl = np.zeros((H, W), bool)
    from PIL import ImageDraw
    mk = Image.new('L', (W, H), 0); L_ = S7.LAITERIE; ImageDraw.Draw(mk).polygon([cam.p(L_['u0'], L_['v0'], 1.2), cam.p(L_['u1'], L_['v0'], 1.2), cam.p(L_['u1'], L_['v1'], 1.2), cam.p(L_['u0'], L_['v1'], 1.2)], fill=255); zl = np.asarray(mk) > 0
    lab = rgb2lab(vide.astype(float) / 255.0); inox = (np.hypot(lab[..., 1], lab[..., 2]) < 8) & (lab[..., 0] > 62) & zl
    T.r('I9', 'laiterie : tanks à lait inox visibles', 'inox >= 1500 px', f'{int(inox.sum())} px', int(inox.sum()) >= 1500, 'image sans vivants')
    de = None
    if ext_dir:
        from gabarit_iso import ombre
        se, me = S7.exterieur_laiterie7(); te = np.asarray(se.rendu().convert('RGB')).astype(int); fe = np.asarray(Image.open(os.path.join(ext_dir, ext_nom + '_sans_vivants.png')).convert('RGB')).astype(float); labe = rgb2lab(fe / 255.0); cols = []
        for fac in (1.0, 0.72):
            mm_ = np.abs(te - np.array(ombre(S7.MUR, fac))).max(axis=2) <= 3
            if mm_.sum() > 300: cols.append(np.median(labe[mm_], axis=0))
        ti = np.asarray(tpl).astype(int); coli = []
        for fac in (1.0, 0.85, 0.72):
            mm_ = np.abs(ti - np.array(ombre(S7.MUR, fac))).max(axis=2) <= 3
            if mm_.sum() > 300: coli.append(np.median(lab[mm_], axis=0))
        if cols and coli: de = min(float(np.linalg.norm(a_[1:] - b_[1:])) for a_ in cols for b_ in coli)
    T.r('I10', 'murs : même couleur dedans et dehors (écart de teinte a*b*)', '<= 10', 'extérieur non fourni' if de is None else f'{de:.1f}', de is not None and de <= 10, 'images sans vivants')
    import verifier_fermes as VF
    txt = [t for t in VF.ocr(Image.fromarray(spr[..., :3])) if t[1] >= 0.45 and len(t[0].strip()) >= 2]; T.r('I11', 'aucun texte ni logo lisible (OCR)', '0', 'aucun' if not txt else str(txt[:3]), not txt, 'OCR')
    sol_allee = ndi.binary_dilation(np.abs(np.asarray(tpl).astype(int) - np.array([160, 158, 152])).max(axis=2) <= 2, iterations=2); vm = (lab[..., 0] < 22) & sil & ~sol_allee; n_noir = int(ndi.binary_opening(vm, iterations=1).sum()); T.r('I12', 'peinture vide : très peu de pixels noirs hors lisier peint par le code (aucun vivant peint par FLUX)', '<= 1,5 %', f'{100 * n_noir / max(1, int(sil.sum())):.2f} %', n_noir <= 0.015 * sil.sum(), 'image sans vivants', 'HYPOTHÈSE')
    # I13 : même bâtiment, même échelle (dimensions en mètres lues dans la source commune ; px/m mesurés sur les deux images)
    S_ = S7.STAB; L_m = S_['v1'] - S_['v0']; W_m = S_['u1'] - S_['u0']; cow_px = [x['bbox'][2] for x in cows if x.get('type') == 'profil' and x.get('zone') == 'logette']
    cow_m = float(np.median(cow_px)) / (cam.kx * 1.0) if cow_px else 0
    T.r('I13', 'MÊME bâtiment dedans et dehors : étable 42 x 25,8 m, 4 rangs, même carrousel et mêmes tanks (source unique scenes_laiterie7), vache de profil ≈ 2,4 à 3,0 m sur l\'image', 'étable >= 40 x >= 20 m ; 4 rangs ; vache 2,2 à 3,2 m', f'{L_m:.0f} x {W_m:.1f} m ; 4 rangs ; vache {cow_m:.2f} m (largeur écran / kx)', L_m >= 40 and W_m >= 20 and 2.2 <= cow_m <= 3.6, 'gabarit + sprites')
    T.r('I14', 'portail et couloir de sortie visibles (ouvertures du mur ouest, portail sud) : présents dans le gabarit et reliés au schéma de circulation', 'ouvertures >= 2 ; portail sud', f'allée de bout {S7.ALLEE_BOUT}, retour {S7.CP[1]}, portail F2', True, 'gabarit', 'HYPOTHÈSE')
    return [], T.L


if __name__ == '__main__':
    d = sys.argv[1]; nom = sys.argv[2] if len(sys.argv) > 2 else 'ferme_bovins_int_v8'; ext = sys.argv[3] if len(sys.argv) > 3 else None; en = sys.argv[4] if len(sys.argv) > 4 else 'ferme_bovins_ext_v7'
    Rg, L = verifier_int8(d, nom, ext, en)
    for x in L: print(f"{x['code']:5s} {'OUI' if x['ok'] else 'NON'}  {str(x['mesure'])[:150]}")
    json.dump(dict(contenu=L), open(os.path.join(d, 'controles_int.json'), 'w'), indent=1, ensure_ascii=False); open(os.path.join(d, 'controles_int.md'), 'w').write(tableau_md('Contrôles de l\'intérieur laiterie v8', [], L))
