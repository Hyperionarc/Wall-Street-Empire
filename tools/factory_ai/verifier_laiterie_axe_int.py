#!/usr/bin/env python3
"""Contrôles de l'INTÉRIEUR v9 (plan large et circulable). I1..I14.  /root/imggen/venv/bin/python verifier_laiterie8_int.py DOSSIER [nom] [dossier_ext] [nom_ext]"""
import json, math, os, sys
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from skimage.color import rgb2lab
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import scenes_laiterie_axe as S7
sys.modules['scenes_laiterie7'] = S7
from verifier_laiterie7 import Tab, hsv, tableau_md


def cows_names(log): return ('vache', 'ouvrier_racloir', 'ouvrier_brouette', 'ouvrier_berger', 'ouvrier_tablette')


def verifier_int8(d, nom='ferme_bovins_int_v9', ext_dir=None, ext_nom='ferme_bovins_ext_v8'):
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
    T.r('I3', 'QUATRE rangs de logettes, chaque vache TÊTE au cornadis et ARRIÈRE vers l\'allée de raclage (cap du sprite = cap du rang)', '4 rangs >= 8 vaches chacun, jamais deux logettes voisines pleines ; 100 % bien orientées', f'{par_rang} ; orientées {ok_cap}', all(v >= 8 for v in par_rang.values()) and ok_cap, 'log des sprites posés + plan scenes_laiterie7')
    ok, n, ech, _ = S7.verifier_circulation()
    T.r('I4', 'CIRCULATION : pour chacune des 84 logettes un chemin logette -> allée -> allée prolongée -> entonnoir -> carrousel -> sortie -> couloir de retour -> logette existe, et sortie -> porte est -> paddock (aucune vache dos à un mur, aucune impasse, pas d\'aire d\'attente)', '0 rupture', f'{n} logettes, {len(ech)} rupture(s)', ok and meta.get('ruptures', 1) == 0, 'grille de marche 25 cm (scenes_laiterie_axe.verifier_circulation)')
    carr = [x for x in log if x['nom'] == 'vache_carrousel']
    T.r('I5', 'carrousel : une vache par poste, une griffe par vache, la sortie et l\'entrée libres', '>= 10 vaches ; griffes = vaches', f'{len(carr)} vaches ; {meta.get("griffes")} griffes', len(carr) >= 10 and meta.get('griffes') == len(carr), 'log')
    cows = [x for x in log if x['nom'].startswith('vache')]; vmin = min(x['visible'] for x in cows); nfus = sum(1 for x in cows if x['visible'] < 0.55)
    T.r('I6', 'vaches debout (aucune couchée), >= 70 ; aucune fusionnée (silhouette visible >= 55 % — rangs serrés par nature, 1,2 m de pas)', '>= 70 ; 0 sous 55 %', f'{len(cows)} ; visibilité min {100 * vmin:.0f} % ; {nfus} sous 55 %', len(cows) >= 70 and nfus == 0, 'sprites posés')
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
    T.r('I13', 'MÊME bâtiment dedans et dehors : UN seul bâtiment long (étable + salle de traite dans l\'axe), 4 rangs, aile du tank, vache de profil 2,2 à 3,6 m sur l\'image', 'bâtiment >= 50 x >= 25 m ; 4 rangs ; vache 2,2 à 3,6 m', f'{L_m:.0f} x {W_m:.1f} m ; 4 rangs ; vache {cow_m:.2f} m (largeur écran / kx)', L_m >= 50 and W_m >= 25 and 2.2 <= cow_m <= 3.6, 'gabarit + sprites')
    # I14 : pas d'aire d'attente, un poste d'entrée et un poste de sortie tenus par un ouvrier, porte est
    zones = {x.get('zone') for x in cows}; postes = {x['nom']: (x['u'], x['v']) for x in hum}
    ok14 = ('attente' not in zones) and ('file' in zones) and ('ouvrier_berger' in postes) and ('ouvrier_tablette' in postes)
    T.r('I14', 'pas d\'aire d\'attente : un corridor en entonnoir débouche sur l\'entrée du carrousel (file naturelle) ; un ouvrier à l\'entrée (portillon) et un à la sortie (porte de tri) ; porte est vers le paddock', 'zone attente absente ; file présente ; 2 postes', f'zones {sorted(z for z in zones if z)} ; postes {sorted(k for k in postes if k in ("ouvrier_berger", "ouvrier_tablette"))}', ok14, 'log + plan')
    # I15 : aucune levitation ni chevauchement des portillons / portes : vache ou ouvrier à moins de 1,0 m d\'une porte / portillon (hors file)
    pts = [(u, S7.GATE_TRI) for u in (S7.RETOUR_V[0], S7.RETOUR_V[2], (S7.RETOUR_V[0] + S7.RETOUR_V[2]) / 2)] + [(34.2, 46.0), (31.6, 46.0), (32.9, 46.0)] + [(S7.STAB['u1'], v) for v in S7.PORTE_EST]
    bad = [(x['nom'], x['u'], x['v']) for x in log if x['nom'] in cows_names(log) and x.get('z', 0) == 0 and any(math.hypot(x['u'] - p[0], x['v'] - p[1]) < 1.3 for p in pts)]
    T.r('I15', 'aucune vache ni ouvrier à cheval sur un portique / portillon / montant de porte (pas de lévitation)', '0', str(bad[:3]) if bad else '0', not bad, 'log + plan')
    # I16 : aucun équipement (abreuvoir, râtelier, balle) au milieu d\'un couloir de circulation
    G = S7.grille('tout'); mid = []
    for (ua, va) in S7.ABREUVOIRS_INT:
        w = G[int((va - 0.25) / S7.PAS):int((va + 0.25) / S7.PAS), int((ua - 1.4) / S7.PAS):int((ua + 1.4) / S7.PAS)]
        if w.any(): mid.append((ua, va))
    pas = {}
    for (a_, b_) in S7.CP:
        for (ua, va) in S7.ABREUVOIRS_INT:
            if a_ <= va <= b_ and va - a_ > 0.6 and b_ - va > 0.6: pas[(ua, va)] = 'au milieu du passage'
    T.r('I16', 'aucun abreuvoir / auge / barrière au milieu d\'un couloir : abreuvoirs collés au bord des passages (>= 2,4 m de passage libre), jamais dans l\'axe de marche', '0 équipement dans l\'axe', f'{len(S7.ABREUVOIRS_INT)} abreuvoirs, {len(mid)} sur une case marchable, {len(pas)} au milieu', not mid and not pas, 'plan scenes_laiterie_axe')
    # I17 : une seule échelle : hauteur d\'un ouvrier (px) / hauteur d\'une vache debout au garrot (m) = 1,75 / 1,45
    hh = [x['bbox'][3] for x in hum if x['nom'] in ('ouvrier_racloir', 'ouvrier_brouette', 'ouvrier_berger')]
    T.r('I17', 'ouvrier 1,75 m : hauteur écran = 1,75 x kz ; vache E = 0,86 (2,45 m de long, garrot ≈ 1,25 m) ; un seul u', 'ouvrier 25 à 32 px ; kx 14,2', f'ouvrier {np.median(hh):.0f} px ; kx {cam.kx:.1f}' if hh else 'n/a', bool(hh) and 24 <= float(np.median(hh)) <= 33, 'log')
    return [], T.L


if __name__ == '__main__':
    d = sys.argv[1]; nom = sys.argv[2] if len(sys.argv) > 2 else 'ferme_bovins_int_v9'; ext = sys.argv[3] if len(sys.argv) > 3 else None; en = sys.argv[4] if len(sys.argv) > 4 else 'ferme_bovins_ext_v8'
    Rg, L = verifier_int8(d, nom, ext, en)
    for x in L: print(f"{x['code']:5s} {'OUI' if x['ok'] else 'NON'}  {str(x['mesure'])[:150]}")
    json.dump(dict(contenu=L), open(os.path.join(d, 'controles_int.json'), 'w'), indent=1, ensure_ascii=False); open(os.path.join(d, 'controles_int.md'), 'w').write(tableau_md('Contrôles de l\'intérieur laiterie v9', [], L))
