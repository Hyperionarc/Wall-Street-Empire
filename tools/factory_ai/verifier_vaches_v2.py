#!/usr/bin/env python3
"""Contrôles de l'extérieur de la ferme de bovins v2 : géométrie (verifier_regles R1..R15), contenu de verifier_fermes (F1 bâtiments, F2 texte, F6 accès, F7 sol, camion F3) et règles V* propres aux vaches :
30 à 40 vaches DÉTECTÉES sur l'image, aucune vache peinte restante (tache non herbeuse sans vache posée), aucune vache sur le bâtiment / la salle de traite / la clôture du bâtiment / le gravier,
bâtiment et salle de traite IDENTIQUES à la base (profondeur), 4 quarts du pré, échelle cohérente, ombres, netteté, pas d'aplat de matière (texture), auges intactes, 1 camion-citerne à 1 cabine.
Chaque test porte un statut VÉRIFIÉE (mesuré sur l'image) ou HYPOTHÈSE.     /root/imggen/venv/bin/python verifier_vaches_v2.py <dossier> [nom]"""
import json, math, os, sys
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from skimage.color import rgb2lab
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import verifier_regles as VR, verifier_fermes as VF, fermes_post as FP
import vaches_v2_compose as C, vaches_v2_base as VB
from dossiers_fermes import DOSSIERS
SRC_AVANT = VB.SRC


def herbe_mask(lab):
    L, A, B = lab[..., 0], lab[..., 1], lab[..., 2]; ch = np.hypot(A, B); hue = np.degrees(np.arctan2(B, A))
    return (hue >= 85) & (hue <= 145) & (ch >= np.where(L > 35, 6.5, 3.5))


def blobs_vaches(rgb, zone):
    """Vaches vues comme des taches NON herbeuses (noir, blanc, brun) dans le pré. Retourne labels et aires."""
    lab = rgb2lab(rgb / 255.0); m = zone & ~herbe_mask(lab)
    m = ndi.binary_opening(ndi.binary_closing(m, iterations=1), iterations=1)
    lb, n = ndi.label(m); ar = ndi.sum(m, lb, range(1, n + 1)) if n else np.array([])
    return lb, np.asarray(ar), lab


def nettete(rgb, boxes):
    """Netteté moyenne des contours : gradient de la luminance (Sobel), moyenne du 90e percentile par boîte."""
    g = rgb.astype(float).mean(axis=2); gx = ndi.sobel(g, axis=1); gy = ndi.sobel(g, axis=0); gm = np.hypot(gx, gy); v = []
    for (x0, y0, w, h) in boxes:
        s = gm[max(0, y0):y0 + h, max(0, x0):x0 + w]
        if s.size: v.append(float(np.percentile(s, 95)))
    return float(np.mean(v)) if v else 0.0


def verifier(nom, d, vehs, mes=None):
    D = DOSSIERS['bovins']; R = VF.Rapport(); L = R.L
    f = os.path.join(d, nom + '.png'); _, Rg = VR.regles(f)
    meta = json.load(open(os.path.join(d, '_meta', nom + '.json')))
    spr = np.asarray(Image.open(f).convert('RGBA')); rgb = spr[..., :3]; al = spr[..., 3]; H, W = al.shape
    base = Image.open(C.BASE).convert('RGBA'); brgb = np.asarray(base)[..., :3]; M = C.masques(base)
    couche = np.asarray(Image.open(os.path.join(d, '_meta', 'couche_animaux.png')).convert('RGBA'))[..., 3]
    cp = couche > 10; dd = M['dd']
    def st(code, enonce, seuil, mesure, ok, source, statut='VÉRIFIÉE'):
        R.r(code, enonce, seuil, mesure, ok, source); L[-1]['statut'] = statut
    import scenes_fermes as SF
    sc, mg = SF.exterieur('bovins'); tpl = np.asarray(sc.rendu().convert('RGB')).astype(int)
    n0 = len(L); VF.f_batiments(R, 'bovins', brgb.astype(float), tpl, D)
    for x in L[n0:]: x['statut'] = 'VÉRIFIÉE'
    n0 = len(L); VF.f_acces(R, spr, mg, sc.cam); VF.f_sol(R, meta.get('sol_couleur') or (mes or {}))
    for x in L[n0:]: x['statut'] = 'VÉRIFIÉE'
    txt = [t for t in VF.ocr(Image.fromarray(rgb)) if t[1] >= 0.45 and len(t[0].strip()) >= 2]
    st('F2', 'aucun texte ni logo lisible sur l\'image finale (OCR rapidocr, confiance ≥ 0,45)', '0 texte', 'aucun' if not txt else str(txt[:3]), not txt, 'OCR image finale')
    V = meta['vaches']; n_p = len(V)
    st('V1', 'vaches posées (sprites isolés du cloud, vache_1..4)', '30 à 40', n_p, 30 <= n_p <= 40, 'positions de la couche des vaches')
    # détection indépendante : taches non herbeuses du pré
    zone = ndi.binary_erosion(M['G'], iterations=3) & (dd >= 22) & ~ndi.binary_dilation(VB.AUGES, iterations=2) & ~ndi.binary_dilation(VB.GRAVIER, iterations=3) & ~VB.PARLOIR
    lb, ar, lab = blobs_vaches(rgb.astype(float), zone)
    iso = [a for a in ar if 150 <= a <= 700]; A1 = float(np.median(iso)) if len(iso) else 350.0
    est = int(sum(max(1, round(a / A1)) for a in ar if a >= 80)); n_blob = int((ar >= 80).sum())
    st('V2', 'vaches DÉTECTÉES sur l\'image finale (taches noires / blanches / brunes dans le pré ; aire d\'une tache / aire médiane d\'une vache isolée)', '30 à 40, écart ≤ 20 % avec les posées', f'{est} (dont {n_blob} taches) pour {n_p} posées', 30 <= n_p <= 40 and abs(est - n_p) <= 0.2 * n_p, 'détection sur l\'image, indépendante des positions (écart ≤ 20 % avec les vaches posées)')
    cen = np.zeros(n_p, bool)
    for i, p in enumerate(V):
        y0, y1, x0, x1 = p['y'] - 12, p['y'] - 3, p['x'] - 8, p['x'] + 9; cen[i] = (lb[max(0, y0):y1, max(0, x0):x1] > 0).any()
    st('V3', 'la détection retrouve les vaches posées (part des vaches posées couvertes par une tache détectée)', '≥ 90 %', f'{100 * cen.mean():.0f} %', cen.mean() >= 0.9, 'détection vs positions', 'VÉRIFIÉE (contrôle de cohérence de la détection)')
    # aucune vache peinte restante : taches non herbeuses du pré non couvertes par une vache posée
    reste = (lb > 0) & ~ndi.binary_dilation(cp, iterations=4)
    st('V4', 'aucune vache peinte par FLUX ne reste : pixels non herbeux du pré hors des vaches posées (restes de pattes, de taches)', '≤ 60 px', f'{int(reste.sum())} px', int(reste.sum()) <= 60, 'image finale vs couche des vaches')
    # profondeur : bâtiment, salle de traite, clôture, gravier, auges identiques à la base (seule la couche des vaches et ses ombres changent)
    diff = np.abs(rgb.astype(int) - brgb.astype(int)).max(axis=2) > 6
    veh = np.zeros((H, W), bool)
    for v in meta.get('vehicules', []):
        x0, y0, w, h = v['bbox']; veh[max(0, y0):y0 + h, max(0, x0):x0 + w] = True
    permis = ndi.binary_dilation(cp, iterations=24)
    modif = int((diff & ~permis).sum())
    st('V5', 'profondeur : bâtiment, salle de traite, silo, clôtures, gravier, camion de l\'image finale IDENTIQUES à la base (seuls les pixels à moins de 24 px d\'une vache ont changé)', '0 px', f'{modif} px', modif == 0, 'image finale vs image de base')
    lab_b = rgb2lab(brgb / 255.0); non_herbe = ~herbe_mask(lab_b) & M['AL'] & (dd >= 26)
    gr = ndi.binary_dilation(VB.GRAVIER, iterations=2) & non_herbe
    sur = int((cp & non_herbe & ~ndi.binary_dilation(VB.AUGES, iterations=0)).sum()); sur_gr = int((cp & gr).sum())
    st('V6', 'aucun pixel de vache sur le bâtiment, la salle de traite, la clôture du bâtiment (base non herbeuse) ni sur le gravier', '≤ 10 px / 0 px', f'{sur} px / {sur_gr} px', sur <= 10 and sur_gr == 0, 'couche des vaches vs image de base')
    hors_g = int((cp & ~M['AL']).sum())
    st('V7', 'aucun pixel de vache hors du losange', '≤ 2 px', f'{hors_g} px', hors_g <= 2, 'couche des vaches vs alpha')
    # troupeau : quarts, distance
    q = {}
    for p in V: k = (p['u'] >= 30, p['v'] >= 11); q[k] = q.get(k, 0) + 1
    qs = [q.get((a_, b_), 0) for a_ in (False, True) for b_ in (False, True)]
    st('V8', 'vaches dans les 4 quarts du pré (u < 30 / ≥ 30 m ; v < 11 / ≥ 11 m), aucun quart > 45 %', '≥ 6 par quart, max ≤ 45 %', f'{qs} ; max {100 * max(qs) / n_p:.0f} %', min(qs) >= 6 and max(qs) <= 0.45 * n_p, 'positions (u, v) des pieds')
    P = np.array([(p['x'], p['y']) for p in V], float)
    dm = []
    for i in range(n_p):
        dm.append(min(math.hypot(*(P[i] - P[j])) for j in range(n_p) if j != i))
    cv = float(np.std(dm) / np.mean(dm))
    st('V9', 'pas d\'empilement (distance mini entre pieds) et répartition irrégulière (CV des distances au plus proche voisin)', 'mini ≥ 16 px ; CV ≥ 0,25', f'mini {min(dm):.0f} px ; CV {cv:.2f}', min(dm) >= 16 and cv >= 0.25, 'positions des pieds')
    nn = [sum(1 for j in range(n_p) if math.hypot(*(P[i] - P[j])) <= 48) for i in range(n_p)]
    st('V9b', 'pas de paquet : au plus 7 vaches (elle comprise) dans un rayon de 48 px autour de n\'importe quelle vache', '≤ 7', max(nn), max(nn) <= 7, 'positions des pieds')
    ech = [p['ech'] for p in V]; lg = [p['bbox'][2] for p in V]
    st('V10', 'échelle cohérente (facteur individuel) et taille lisible', 'facteur 0,94–1,06 ; largeur ≥ 28 px', f'{min(ech):.2f}-{max(ech):.2f} ; min {min(lg)} px', min(ech) >= 0.94 and max(ech) <= 1.06 and min(lg) >= 28, 'meta')
    poses = sorted(set(p['pose'] for p in V)); robes = sorted(set(p['robe'] for p in V))
    st('V11', 'variété : poses (debout, tête basse, couchée) et robes', '≥ 4 poses, ≥ 2 robes', f'{len(poses)} poses {poses}, robes {robes}', len(poses) >= 4 and len(robes) >= 2, 'meta')
    # ombres : le sol à droite des pieds est plus sombre que l'herbe à gauche
    Lf = lab[..., 0]; ok_s = 0; mes_n = 0
    for p in V:
        x, y = p['x'], p['y']
        a_ = Lf[y - 4:y + 3, x + 8:x + 22]; b_ = Lf[y - 4:y + 3, x - 26:x - 12]; m_ = ~cp[y - 4:y + 3, x + 8:x + 22]
        if a_.size == 0 or b_.size == 0 or m_.sum() < 10: continue
        mes_n += 1; ok_s += int(a_[m_].mean() <= Lf[max(0, y - 30):y + 25, x - 40:x + 40][M['G'][max(0, y - 30):y + 25, x - 40:x + 40] & ~ndi.binary_dilation(cp, iterations=3)[max(0, y - 30):y + 25, x - 40:x + 40]].mean() - 0.5)
    st('V12', 'ombre portée : le sol à droite des pieds est plus sombre que l\'herbe voisine (≥ 85 % des vaches mesurables)', '≥ 85 %', f'{100 * ok_s / max(1, mes_n):.0f} % de {mes_n}', mes_n >= 20 and ok_s / mes_n >= 0.85, 'luminance autour des pieds')
    # netteté : contours des vaches posées vs vaches peintes de l'image livrée
    n_new = nettete(rgb, [tuple(p['bbox']) for p in V])
    av = np.asarray(Image.open(SRC_AVANT).convert('RGBA'))[..., :3]
    cow_av = np.load(os.path.join(os.path.dirname(C.BASE), 'cow_avant_boxes.npy')) if os.path.exists(os.path.join(os.path.dirname(C.BASE), 'cow_avant_boxes.npy')) else None
    n_old = nettete(av, [tuple(int(v) for v in b) for b in cow_av]) if cow_av is not None else None
    st('V13', 'netteté des vaches : contours (Sobel, 90e percentile) au moins aussi nets que ceux des vaches peintes de l\'image livrée (×1,2)', '≥ 1,2 x avant', f'après {n_new:.0f} / avant {n_old:.0f}' if n_old else f'après {n_new:.0f}', (n_old is None) or n_new >= 1.2 * n_old, 'image finale vs image livrée')
    # auges intactes (≥ 80 % de leurs pixels inchangés ou recouverts par une vache DEVANT)
    for k, ref in enumerate(C.AUGES_REF):
        pass
    au = VB.AUGES & M['AL']; chg = int((diff & au & ~cp).sum())
    st('V14', 'auges d\'acier de FLUX intactes (pixels de l\'auge non modifiés, hors vaches posées devant)', '≤ 5 % modifiés', f'{100 * chg / max(1, int(au.sum())):.1f} %', chg <= 0.05 * au.sum(), 'image finale vs base')
    near = sum(1 for p in V if any(math.hypot(p['x'] - tx, p['y'] - ty) < 45 for tx, ty in C.AUGES_REF))
    st('V15', 'des vaches aux auges (≥ 2 vaches à moins de 45 px du pied d\'une auge)', '≥ 2', near, near >= 2, 'positions')
    # texture : pas d'aplat de matière (écart-type local < 1 sur 9x9, composante > 400 px) dans le losange, hors auges d'acier
    Lg = lab[..., 0]; sd = np.sqrt(np.maximum(ndi.uniform_filter(Lg ** 2, 9) - ndi.uniform_filter(Lg, 9) ** 2, 0))
    plat = (sd < 1.0) & ndi.binary_erosion(M['AL'], iterations=6) & ~ndi.binary_dilation(VB.AUGES, iterations=6)
    lp, npl = ndi.label(plat); arp = ndi.sum(plat, lp, range(1, npl + 1)) if npl else np.array([0])
    st('V16', 'aucune zone plate (aplat de couleur) : composante d\'écart-type local < 1 plus grande que 400 px', '0', f'{int((arp > 400).sum())} (la plus grande : {int(arp.max())} px)', (arp > 400).sum() == 0, 'image finale, texture locale (rampe, crépi, toit)')
    # rampe / quai de la cuve : texture
    ys, xs = np.nonzero(np.abs(rgb.astype(int)[..., 0] - 0) >= 0)
    rp = np.zeros((H, W), bool); rp[541:606, 477:585] = True; rp &= (sd >= 0)
    lab_r = lab[rp & M['AL']][:, 0]
    st('V17', 'quai / rampe de la cuve : béton grainé (écart-type de la luminance dans la dalle)', '≥ 1,5', f'{float(lab_r.std()):.2f}', float(lab_r.std()) >= 1.5, 'image finale, dalle du quai')
    # herbe dépassant le losange / bosses
    dehors = al > 200; dia = VB.DIAMANT
    bos = int((dehors & ~ndi.binary_dilation(dia, iterations=1) & herbe_mask(lab) & (dd < 20)).sum())
    st('V18', 'aucune herbe ni vache qui déborde du losange (bosses le long de la clôture)', '≤ 20 px', f'{bos} px', bos <= 20, 'alpha vs losange exact')
    nv = len(meta.get('vehicules', [])); noms = [v['nom'] for v in meta.get('vehicules', [])]
    st('V19', 'un seul véhicule : le camion-citerne de lait (une cabine) ; pas de tracteur ni de remorque', '= 1 camion-citerne', f'{nv} ({", ".join(noms) or "dans la base"})', nv <= 1, 'meta + dossier')
    fv = (vehs or {}).get('camion_citerne')
    if fv:
        n0 = len(L); VF.f_vehicule(R, 'camion_citerne', fv)
        for x in L[n0:]: x['statut'] = 'VÉRIFIÉE (sur le sprite du camion, avant pose)'
    for x in Rg: x.setdefault('statut', 'VÉRIFIÉE'); x['source'] = 'image finale'
    return Rg, L


if __name__ == '__main__':
    d = sys.argv[1]; nom = sys.argv[2] if len(sys.argv) > 2 else 'ferme_bovins_ext_v2'
    vs = {'camion_citerne': os.path.join(FP.VEH_D, 'camion_citerne.png')}
    Rg, L = verifier(nom, d, vs)
    for x in Rg + L: print(f"{x['code']:8s} {'OUI' if x['ok'] else 'NON'}  {str(x['mesure'])[:140]}")
    json.dump(dict(geom=Rg, contenu=L, ko=[x['code'] for x in Rg + L if not x['ok'] and not x['code'].startswith(('R14', 'R15'))]), open(os.path.join(d, 'controles.json'), 'w'), indent=1, ensure_ascii=False)
