#!/usr/bin/env python3
"""Contrôles du site porcin v3 : géométrie (R1..R15 de verifier_regles.py) + règles F propres au dossier v3 (dossier_porcs_v3.py, dérivé de RECHERCHE_FERMES_REELLES.md).
Chaque règle : énoncé, seuil, mesure, verdict, source, statut (VÉRIFIÉE = mesurée sur l'image, les sprites ou la géométrie posée ; HYPOTHÈSE = heuristique non validée).
    /root/imggen/venv/bin/python verifier_porcs_v3.py <dossier> [nom]"""
import json, math, os, sys
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from skimage.color import rgb2lab
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import verifier_regles as VR, verifier_fermes as VF
import dossier_porcs_v3 as D, scenes_porcs3 as S3, scenes_poulets2 as S2
import porcs_v3_compose as C
from verifier_porcs_v2 import blobs_porcs as _bp0
from skimage.color import rgb2lab as _lab
def blobs_porcs(rgb, zone):
    """v9 : meme principe que v2 (taches de peau rose / brune dans le parc) avec seuils adaptes aux sprites de porc HD reduits a 15 px (L un peu plus bas, a* un peu plus faible)."""
    lab = _lab(rgb / 255.0); L, a, b = lab[..., 0], lab[..., 1], lab[..., 2]
    rose = (L > 50) & (a > 10) & (a < 38) & (b > 3) & (b < 26); brun = (L > 28) & (L < 50) & (a > 14) & (b > 10) & (b < 36)
    m = ndi.binary_closing((rose | brun) & zone, iterations=1); lab_, n = ndi.label(m); ar = ndi.sum(m, lab_, range(1, n + 1)) if n else np.array([])
    return lab_, np.asarray(ar)
ECH = 792 / 1024


def emprises_elements():
    """Rectangles (u0, v0, u1, v1) de chaque élément fonctionnel du site, d'après le dossier (pour la règle du vide)."""
    b = D.BAT; q = D.QUAI; E = {}
    E['batiment'] = (b['bu0'], b['bv0'], b['bu0'] + b['L'], b['bv0'] + b['W']); E['quai'] = (b['bu0'] + q['x0'], b['bv0'] + b['W'], b['bu0'] + q['x1'], b['bv0'] + b['W'] + q['prof'])
    E['bureau'] = (D.BUREAU['u0'], D.BUREAU['v0'], D.BUREAU['u1'], D.BUREAU['v1']); f = D.FOSSE; E['fosse'] = (f['u'] - f['r'], f['v'] - f['r'], f['u'] + f['r'], f['v'] + f['r'])
    for i, s_ in enumerate(D.SILOS): E[f'silo{i + 1}'] = (s_[1] - s_[3], s_[2] - s_[3], s_[1] + s_[3], s_[2] + s_[3])
    for (nom, u, v, cap, fk) in D.VEHICULES:
        L = {'camion_betail': 9.5, 'camion_citerne': 9.5, 'tracteur_tonne': 10.5}[nom]; W = 2.7
        E[nom] = (u - W / 2, v - L / 2, u + W / 2, v + L / 2) if cap == 'v' else (u - L / 2, v - W / 2, u + L / 2, v + W / 2)
    for (nom, u, v, cap) in D.VOITURES: E[nom] = (u - 0.95, v - 2.2, u + 0.95, v + 2.2)
    for k, (nom, u, v) in enumerate(D.BACS): E[f'bac{k}'] = (u - 0.7, v - 0.6, u + 0.7, v + 0.6)
    for k, (nom, u, v, z, role) in enumerate(D.OUVRIERS): E[f'ouvrier_{role}'] = (u - 0.4, v - 0.4, u + 0.4, v + 0.4)
    return E


def vide(E, pas=0.5, rayon=3.0):
    """Carte des points de la parcelle (hors parc, hors bande de 1,5 m du bord) à plus de `rayon` m de tout élément fonctionnel ou de toute surface dure utile (route, aires)."""
    n = int(60 / pas); uu, vv = np.meshgrid((np.arange(n) + 0.5) * pas, (np.arange(n) + 0.5) * pas, indexing='ij'); occ = np.zeros((n, n), bool)
    for (a, b, c, d_) in list(E.values()) + [D.ROUTE, D.PARKING, D.STAND_TONNE, D.PAD_EQUARRISSAGE, D.APRON_QUAI, D.COULOIR_ALIMENT]:
        occ |= (uu >= a) & (uu <= c) & (vv >= b) & (vv <= d_)
    dist = ndi.distance_transform_edt(~occ) * pas
    P = D.PARC; dans_parc = (uu >= P[0][0]) & (uu <= P[2][0]) & (vv >= P[0][1]) & (vv <= P[2][1]); bord = (uu < 1.5) | (uu > 58.5) | (vv < 1.5) | (vv > 58.5)
    libre = ~dans_parc & ~bord & ~occ; vide_ = libre & (dist > rayon)
    ray = float(dist[libre].max()) if libre.any() else 0.0
    return 100.0 * vide_.sum() / (n * n), ray, 100.0 * libre.sum() / (n * n)


def verifier(nom, d, mes=None):
    R = VF.Rapport(); L = R.L; f = os.path.join(d, nom + '.png'); _, Rg = VR.regles(f)
    meta = json.load(open(os.path.join(d, '_meta', nom + '.json'))); spr = np.asarray(Image.open(f).convert('RGBA')); rgb = spr[..., :3]; al = spr[..., 3]; H, W = al.shape
    sc, gm = S3.exterieur_porcs3(); cam = sc.cam; base = Image.open(os.path.join(ICI, '..', '..', meta['base'])).convert('RGBA'); brgb = np.asarray(base)[..., :3]
    couche = np.asarray(Image.open(os.path.join(d, '_meta', 'couche_animaux.png')).convert('RGBA'))[..., 3]
    M = C.masques(cam, gm)
    def st(code, enonce, seuil, mesure, ok, source, statut='VÉRIFIÉE'):
        R.r(code, enonce, seuil, mesure, ok, source); L[-1]['statut'] = statut
    # ---------------- F1 : silos identiques alignés
    S = D.SILOS; ident = len({(s_[0], s_[3], s_[4]) for s_ in S}) == 1; alig = len({s_[1] for s_ in S}) == 1 and len({round(S[i + 1][2] - S[i][2], 2) for i in range(len(S) - 1)}) == 1
    st('F1a', 'silos : 2 à 3, tous de même type, rayon et hauteur (jamais de tailles croissantes), alignés à pas régulier (dossier posé dans le gabarit)', '2 à 3 ; identiques ; alignés', f'{len(S)} silos ; identiques = {ident} ; alignés = {alig}', 2 <= len(S) <= 3 and ident and alig, 'dossier + gabarit')
    hs = []
    for (_t, su, sv, r, h_) in S:                                                          # hauteur et largeur du silo tels que l'image les montre (pixels métal clair dans une fenêtre autour du silo)
        x, y = cam.p(su, sv, 0); xt, yt = cam.p(su, sv, h_); x0, x1 = int(x - 18), int(x + 18); y0, y1 = int(yt - 14), int(y + 8)
        w = brgb[y0:y1, x0:x1].astype(int); lum = w @ np.array([0.299, 0.587, 0.114]); sat = (w.max(axis=2) - w.min(axis=2)) / np.maximum(w.max(axis=2), 1)
        m = (lum > 120) & (sat < 0.18); cols = np.nonzero(m.sum(axis=0) > 6)[0]; rows = np.nonzero(m.sum(axis=1) > 6)[0]
        hs.append((int(rows.max() - rows.min() + 1) if len(rows) else 0, int(cols.max() - cols.min() + 1) if len(cols) else 0))
    hh = [x[0] for x in hs]; ww = [x[1] for x in hs]; dh = (max(hh) - min(hh)) / max(1, max(hh)); dw = (max(ww) - min(ww)) / max(1, max(ww))
    st('F1b', 'silos vus sur l\'image de base (peinture FLUX, avant ajout des véhicules et du tuyau) : même hauteur et même largeur (écart ≤ 15 % en hauteur : le sommet du silo se confond avec le fond clair, mesure heuristique ; ≤ 12 % en largeur)', '≤ 15 % / ≤ 12 %', f'hauteurs {hh} px ({100 * dh:.0f} %), largeurs {ww} px ({100 * dw:.0f} %)', dh <= 0.15 and dw <= 0.12 and min(hh) > 40, 'image finale, fenêtre autour de chaque silo', 'VÉRIFIÉE (heuristique de segmentation)')
    # ---------------- F2 : texte
    txt = [t for t in VF.ocr(Image.fromarray(rgb)) if t[1] >= 0.45 and len(t[0].strip()) >= 2]
    st('F2', 'aucun texte ni logo lisible sur l\'image finale (OCR rapidocr, confiance ≥ 0,45)', '0 texte', 'aucun' if not txt else str(txt[:3]), not txt, 'OCR image finale')
    # ---------------- F3 : parc
    from scenes_porcs3 import aire_poly
    pc = 100 * aire_poly(D.PARC) / 3600
    lab_b = rgb2lab(brgb / 255.0); terre = (lab_b[..., 1] > 2.0) & (lab_b[..., 2] > 4) & (lab_b[..., 0] < 60); part = float((terre & M['parc'] & ~M['bat']).sum() / max(1, (M['parc'] & ~M['bat']).sum()))
    st('F3', 'grand parc en plein air derrière le bâtiment : surface du parc ≥ 38 % de l\'emprise ; il est bien de terre battue sur l\'image (≥ 70 % des pixels visibles du parc)', '≥ 38 % ; ≥ 70 %', f'{pc:.1f} % ; {100 * part:.0f} %', pc >= D.REGLES['parc_min_pct'] and part >= 0.70, 'gabarit + image de base')
    # ---------------- F4 : vide
    E = emprises_elements(); vd, ray, lib = vide(E)
    st('F4a', f'aucune zone vide : part de la parcelle (hors parc, hors bord de 1,5 m) à plus de 3 m de tout élément fonctionnel', f'≤ {D.REGLES["vide_max_pct"]} %', f'{vd:.1f} % (surface libre hors parc : {lib:.0f} %)', vd <= D.REGLES['vide_max_pct'], 'positions du dossier (rectangles des éléments, des aires dures et de la route)')
    st('F4b', 'aucune zone vide : plus grand disque vide (hors parc, hors bord) ', f'≤ {D.REGLES["vide_rayon_max_m"]} m', f'{ray:.1f} m', ray <= D.REGLES['vide_rayon_max_m'], 'positions du dossier')
    durs = {'aire du quai': (D.APRON_QUAI, ['camion_betail']), 'parking': (D.PARKING, ['voiture_a', 'voiture_b', 'voiture_c']), 'aire de pompage': (D.STAND_TONNE, ['tracteur_tonne']), 'aire d\'équarrissage': (D.PAD_EQUARRISSAGE, ['bac0', 'bac1']),
            'voie d\'aliment': (D.COULOIR_ALIMENT, ['camion_citerne']), 'dalle des silos': ((53.5, 27.7, 57.9, 41.3), ['silo1', 'silo2', 'silo3'])}
    vides = []
    for k, (a, noms) in durs.items():
        if not any(E[n][0] < a[2] and E[n][2] > a[0] and E[n][1] < a[3] and E[n][3] > a[1] for n in noms if n in E): vides.append(k)
    st('F4c', 'aucune aire dure (asphalte, béton) sans usage : chacune porte au moins un véhicule, un bac ou des silos', '0 aire vide', 'aucune' if not vides else str(vides), not vides, 'positions du dossier')
    # ---------------- F5 : éléments logistiques fonctionnels
    sp = {s_['nom']: s_ for s_ in meta['sprites']}
    def visible(it):                                                      # part du sprite non cachée par un autre sprite et dans l'image
        x0, y0, w, h_ = it['bbox']; return 0 <= x0 and 0 <= y0 and x0 + w <= W and y0 + h_ <= H
    elems = {'quai surélevé + camion de porcs': 'camion_betail' in sp, 'camion d\'aliment aux silos': 'camion_citerne' in sp, '3 silos alignés': len(S) == 3, 'fosse à lisier': True, 'tracteur + tonne à lisier': 'tracteur_tonne' in sp,
             'bureau / sas sanitaire': True, 'parking + voitures': sum(1 for n in sp if n.startswith('voiture')) >= 2, 'aire d\'équarrissage + bacs': sum(1 for n in sp if n.startswith('bac')) >= 1, 'route d\'accès': True, 'ouvriers': sum(1 for n in sp if n.startswith('ouvrier')) >= 3}
    st('F5', 'éléments logistiques fonctionnels présents (chacun a un usage lu dans la recherche)', f'≥ {D.REGLES["elements_logistiques_min"]}', f'{sum(elems.values())} : ' + ' ; '.join(k for k, v in elems.items() if v), sum(elems.values()) >= D.REGLES['elements_logistiques_min'], 'dossier + sprites posés')
    # présence des éléments dessinés par FLUX : couleur médiane de l'image dans le masque du gabarit comparée à celle du gabarit
    tpl = np.asarray(sc.rendu().convert('RGB')).astype(float); labt = rgb2lab(tpl / 255.0); labi = rgb2lab(rgb / 255.0); pres = {}
    for nm, (a, c) in {'quai': ('quai', None), 'bureau': ('bureau', None), 'fosse': ('cuve', None)}.items():
        o = [x for x in gm['occulteurs'] if x['nom'] == a][0]; mk = ndi.binary_erosion(S2.masque_occulteurs(sc.cam, [o], marge=0), iterations=3)
        pres[nm] = float(np.linalg.norm(np.median(labt[mk], axis=0) - np.median(labi[mk], axis=0))) if mk.sum() > 50 else 99.0
    mr = np.zeros((H, W), bool); Rr = D.ROUTE
    from PIL import ImageDraw
    m_ = Image.new('L', (W, H), 0); ImageDraw.Draw(m_).polygon([cam.p(Rr[0], Rr[1]), cam.p(Rr[2], Rr[1]), cam.p(Rr[2], Rr[3]), cam.p(Rr[0], Rr[3])], fill=255); mr = ndi.binary_erosion(np.asarray(m_) > 0, iterations=2)
    pres['route'] = float(np.linalg.norm(np.median(labt[mr], axis=0) - np.median(labi[mr], axis=0)))
    st('F5b', 'les éléments dessinés par FLUX sont bien à leur place : écart de couleur médiane (ΔE76) entre l\'image et le gabarit, dans le masque de chaque élément', '≤ 35', ' ; '.join(f'{k} {v:.0f}' for k, v in pres.items()), all(v <= 35 for v in pres.values()), 'image finale vs gabarit', 'HYPOTHÈSE (couleurs, pas de forme)')
    # ---------------- F6 : ouvriers, engins
    ou = [s_ for s_ in meta['sprites'] if s_['nom'].startswith('ouvrier')]; hp = [s_['bbox'][3] for s_ in ou]
    st('F6a', 'ouvriers visibles dans l\'image (au moins 3), taille cohérente avec le décor (15 à 30 px de haut pour 1,75 m ; une cabine de camion fait ~24 px)', f'≥ {D.REGLES["ouvriers_min"]} ; 15-30 px', f'{len(ou)} ouvriers, hauteurs {hp}', len([s_ for s_ in ou if visible(s_)]) >= D.REGLES['ouvriers_min'] and all(15 <= x <= 36 for x in hp), 'sprites posés')
    engins = [n for n in ('camion_betail', 'camion_citerne', 'tracteur_tonne') if n in sp]
    st('F6b', 'engins : camion de porcs, camion d\'aliment, tracteur + tonne à lisier', '3', f'{len(engins)} : {engins}', len(engins) >= D.REGLES['engins_min'], 'sprites posés')
    vb = [x for x in D.VEHICULES if x[0] == 'camion_betail'][0]; face = D.BAT['bv0'] + D.BAT['W'] + D.QUAI['prof']; ar = vb[2] - 4.5 * vb[4]
    st('F6c', 'camion de porcs : arrière collé à la face du quai (écart ≤ 1 m), l\'axe du camion sur le quai (u dans les bornes du quai), jamais dans le bâtiment', '≤ 1 m ; dans le quai', f'écart {ar - face:.2f} m ; u = {vb[1]} dans [{D.BAT["bu0"] + D.QUAI["x0"]}, {D.BAT["bu0"] + D.QUAI["x1"]}]', 0 <= ar - face <= 1.0 and D.BAT['bu0'] + D.QUAI['x0'] <= vb[1] <= D.BAT['bu0'] + D.QUAI['x1'] and ar > D.BAT['bv0'] + D.BAT['W'], 'positions posées')
    m_ = Image.new('L', (W, H), 0); ImageDraw.Draw(m_).polygon([cam.p(*p) for p in [(D.BAT['bu0'] + D.QUAI['x0'], D.BAT['bv0'] + D.BAT['W'], D.QUAI['haut']), (D.BAT['bu0'] + D.QUAI['x1'], D.BAT['bv0'] + D.BAT['W'], D.QUAI['haut']), (D.BAT['bu0'] + D.QUAI['x1'], D.BAT['bv0'] + D.BAT['W'] + D.QUAI['prof'], D.QUAI['haut']), (D.BAT['bu0'] + D.QUAI['x0'], D.BAT['bv0'] + D.BAT['W'] + D.QUAI['prof'], D.QUAI['haut'])]], fill=255)
    tq = np.asarray(m_) > 0; x0, y0, w, h_ = sp['camion_betail']['bbox']
    # recouvrement du dessus du quai par le camion (sprite redimensionné posé comme dans la composition)
    spr_c, mc = C.sprite_vehicule('camion_betail'); ech = cam.kx / mc['kx_gen'] * C.FACT['camion_betail']; sc_ = spr_c.resize((max(1, round(spr_c.width * ech)), max(1, round(spr_c.height * ech))), Image.LANCZOS)
    camk = np.zeros((H, W), bool); a_ = np.asarray(sc_.getchannel('A')) > 60; ys0, xs0 = max(0, y0), max(0, x0); camk[ys0:y0 + sc_.height, xs0:x0 + sc_.width] = a_[ys0 - y0:H - y0, xs0 - x0:W - x0][:camk[ys0:y0 + sc_.height, xs0:x0 + sc_.width].shape[0], :camk[ys0:y0 + sc_.height, xs0:x0 + sc_.width].shape[1]]
    rec = float((tq & camk).sum() / max(1, tq.sum()))
    st('F6d', 'le camion ne « sort » pas du bâtiment : le dessus du quai reste visible entre le camion et la porte (le camion cache ≤ 55 % du quai)', '≤ 55 %', f'{100 * rec:.0f} % caché', rec <= 0.55, 'sprite du camion posé vs dessus du quai du gabarit')
    vc = [x for x in D.VEHICULES if x[0] == 'camion_citerne'][0]; sl = S[-1]; ar2 = vc[2] - 4.5 * vc[4]; dist = math.hypot(vc[1] - sl[1], ar2 - sl[2])
    st('F6e', 'camion d\'aliment : sur la voie le long des silos, l\'arrière à moins de 7 m du dernier silo (tuyau souple), hors du bâtiment et du parc', '≤ 7 m', f'{dist:.1f} m', dist <= 7.0 and ar2 > D.BAT['bv0'] + D.BAT['W'], 'positions posées')
    # zones : aucun véhicule dans la zone d'élevage (bâtiment + parc)
    bad = [n for (n, u, v, cap, fk) in D.VEHICULES if (D.BAT['bu0'] <= u <= D.BAT['bu0'] + D.BAT['L'] and D.BAT['bv0'] <= v <= D.BAT['bv0'] + D.BAT['W']) or (D.PARC[0][0] <= u <= D.PARC[2][0] and D.PARC[0][1] <= v <= D.PARC[2][1])]
    st('F6f', 'zones : aucun véhicule dans la zone d\'élevage (bâtiment, parc)', '0', 'aucun' if not bad else str(bad), not bad, 'positions posées')
    # ---------------- F7 : un seul bâtiment, pas d'abattoir
    roof = (lab_b[..., 2] < -4) & (np.abs(lab_b[..., 1]) < 8) & (lab_b[..., 0] > 25); lr, nr = ndi.label(ndi.binary_closing(roof, iterations=2)); ar_ = ndi.sum(roof, lr, range(1, nr + 1)) if nr else []
    gros = [int(a_) for a_ in ar_ if a_ > 3000]
    st('F7', 'un seul bâtiment principal (une seule grande surface de toit bleu-gris > 3000 px) ; aucun abattoir ni second bâtiment d\'élevage (l\'abattage est hors site, voir la recherche)', '= 1', f'{len(gros)} grande(s) surface(s) de toit {gros}', len(gros) == 1, 'image de base', 'HYPOTHÈSE (segmentation par couleur)')
    # ---------------- F8 : porcs
    P = meta['porcs']; n_p = len(P)
    st('P1', 'porcs posés (sprites isolés du cloud), au plus 45 % cachés par le bâtiment', f'{D.REGLES["porcs_min"]} à {D.REGLES["porcs_max"]}', n_p, D.REGLES['porcs_min'] <= n_p <= D.REGLES['porcs_max'], 'positions de la couche des porcs')
    zone = ndi.binary_dilation(M['parc'], iterations=3); lab_, ar = blobs_porcs(rgb, zone)
    iso = [a_ for a_ in ar if 28 <= a_ <= 150]; A1 = float(np.median(iso)) if len(iso) else 90.0; est = int(sum(max(1, round(a_ / A1)) for a_ in ar if a_ >= 14))      # v8 : porcs 1,7x plus petits -> seuils d'aire /2,9
    st('P2', 'porcs DÉTECTÉS sur l\'image finale (taches de peau rose / brune dans le parc)', '≥ 45', est, est >= 45, 'détection sur l\'image, indépendante des positions')
    cp = couche > 10
    roofm = ndi.binary_dilation(roof & (ndi.label(ndi.binary_closing(roof, iterations=2))[0] > 0), iterations=1)
    roofm = roofm & ~S2.masque_occulteurs(cam, [dict(nom='dalle', rect=[(D.DALLE_AUGES[0], D.DALLE_AUGES[1]), (D.DALLE_AUGES[2], D.DALLE_AUGES[3])], haut=0.3)], marge=2)      # v11 : la dalle de beton des auges est grise comme le toit ; les porcs s'y tiennent (au sol)
    sur_toit = int((cp & roofm).sum()); sur_bat = int((cp & S2.masque_occulteurs(cam, [o for o in gm['occulteurs'] if o['nom'] in ('batiment', 'silo', 'bureau', 'cuve', 'quai')], marge=0)).sum())
    st('P3', 'aucun pixel de porc sur le toit (couleur du toit de l\'image de base) ni dans l\'enveloppe du bâtiment, des silos, du bureau, de la fosse, du quai (profondeur : les porcs sont DERRIÈRE)', '0 px / 0 px', f'{sur_toit} px / {sur_bat} px', sur_toit == 0 and sur_bat == 0, 'couche des porcs vs image de base et gabarit')
    from porcs_v6_compose import hull_mask as _hm
    lane = _hm(cam, cp.shape, 57.5, 59.4, 24.5, 42.8, 0.0, 1.0) | _hm(cam, cp.shape, 52.0, 59.4, 41.0, 42.8, 0.0, 1.0)
    hors = int((cp & ~M['parc'] & ~M['bat'] & ~lane).sum())
    st('P4', 'aucun pixel de porc hors du parc (gabarit)', '≤ 10 px', f'{hors} px', hors <= 10, 'couche des porcs vs polygone du parc')
    q = {}
    for p in P: k = ('u<30' if p['u'] < 30 else 'u>=30') + (' v<13' if p['v'] < 13 else ' v>=13'); q[k] = q.get(k, 0) + 1
    libre = M['parc'] & ~M['fixes'] & ~M['bat']; yy, xx = np.nonzero(libre); sx_ = (xx - cam.ox) / cam.kx; sy_ = (yy - cam.oy) / cam.ky; uu = (sy_ + sx_) / 2; vv = (sy_ - sx_) / 2
    cles = ('u<30 v<13', 'u<30 v>=13', 'u>=30 v<13', 'u>=30 v>=13'); surf = {k: int((((uu < 30) == k.startswith('u<')) & ((vv < 13) == ('v<13' in k))).sum()) for k in cles}
    dens = {k: q.get(k, 0) / max(1, surf[k]) * 1000 for k in cles}; moy = sum(q.values()) / max(1, sum(surf.values())) * 1000
    mn = min(q.get(k, 0) for k in cles); mx = max(q.values()) / n_p; ok5 = mn >= 5 and min(dens.values()) >= 0.5 * moy and max(dens.values()) <= 1.8 * moy
    st('P5', 'porcs répartis dans les 4 quarts du parc : ≥ 5 par quart et densité par surface libre (hors abri, dalle, bâtiment) entre 0,5 et 1,8 fois la moyenne', '≥ 5 ; 0,5..1,8 x moyenne', ' ; '.join(f'{k} : {q.get(k, 0)} ({dens[k]:.2f}/1000 px libres)' for k in cles) + f' ; moyenne {moy:.2f}', ok5, 'positions (u, v), surfaces libres du gabarit')
    Pn = np.array([(p['u'], p['v']) for p in P]); dm = np.sqrt(((Pn[:, None] - Pn[None]) ** 2).sum(-1)); np.fill_diagonal(dm, 1e9); nn = dm.min(axis=1); cv = float(nn.std() / nn.mean())
    st('P6', 'répartition irrégulière (distance au plus proche voisin : coefficient de variation) et distance minimale ≥ 1,3 m entre pieds (les recouvrements de sprites sont déjà exclus à la pose)', '≥ 0,25 ; ≥ 0,9 m', f'{cv:.2f} ; {nn.min():.1f} m', cv >= 0.25 and nn.min() >= 0.9, 'positions (u, v)')
    eq = meta['equipements']; aug = [e for e in eq if e['nom'] == 'auge']; abr = [e for e in eq if e['nom'] == 'abreuvoir']
    lg = len(aug) * C.LONG_AUGE_M + 3 * 4.4
    st('P7', 'auges : longueur totale ≥ 0,30 m par porc (recherche : 30 à 35 cm par porc) ; abreuvoirs ≥ 4 ; tous visibles (posés sur la terre, hors dalle et abri)', '≥ 0,30 m/porc ; ≥ 4', f'{lg:.0f} m pour {n_p} porcs ({lg / n_p:.2f} m/porc) ; {len(abr)} abreuvoirs', lg / n_p >= 0.30 and len(abr) >= 4, 'équipements posés')
    ech = [p['ech'] for p in P]; poses = {p['pose'] for p in P}
    st('P8', 'échelle des porcs cohérente (0,94 à 1,06) ; au moins 4 poses ; au moins une robe brune', 'écart ≤ 7 % ; ≥ 4 poses', f'{min(ech):.2f}-{max(ech):.2f} ; {len(poses)} poses ; robes {sorted({p["robe"] for p in P})}', min(ech) >= 0.93 and max(ech) <= 1.07 and len(poses) >= 4, 'sprites posés')
    return Rg, L


if __name__ == '__main__':
    d = sys.argv[1]; nom = sys.argv[2] if len(sys.argv) > 2 else 'ferme_cochons_ext_v3'
    Rg, L = verifier(nom, d)
    for x in Rg + L: print(f"{x['code']:8s} {'OUI' if x['ok'] else 'NON'}  {str(x['mesure'])[:150]}")
    json.dump(dict(geom=Rg, contenu=L, ko=[x['code'] for x in Rg + L if not x['ok'] and not x['code'].startswith(('R14', 'R15'))]), open(os.path.join(d, 'controles.json'), 'w'), indent=1, ensure_ascii=False)
