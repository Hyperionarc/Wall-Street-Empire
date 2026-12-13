#!/usr/bin/env python3
"""Contrôles de l'extérieur de la ferme de poulets v3 : tout ce que contrôle la v2 (R1..R15, F1, F2, F6, F7, F13a..o, camion) PLUS les règles F14 :
  F14a quai surélevé présent (dessus clair, face verticale plus sombre, pas de rampe) ; F14b camion collé au quai ; F14c porte du bâtiment au niveau du quai ;
  F14d >= 4 mangeoires/auges/abreuvoirs détectés dans le parc, avec des poules autour ; F14e aucun accessoire sans usage.
Statuts : VÉRIFIÉE (mesuré sur l'image ou la géométrie posée) ou HYPOTHÈSE.
    /root/imggen/venv/bin/python verifier_poulets3.py <dossier> [nom]"""
import json, math, os, sys
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import verifier_poulets2 as V2, scenes_poulets3 as S3, scenes_poulets2 as S2, fermes_post as FP, verifier_fermes as VF
from dossiers_fermes import DOSSIERS
CLE = 'poulets_v3'
AUTORISES = {'batiment', 'quai', 'escalier', 'butoirs', 'silo', 'vis', 'cloture', 'cabanes', 'mangeoires', 'auges', 'abreuvoirs', 'camion'}
INTERDITS_IMG = ('palette', 'caisse', 'balle', 'botte', 'cuve', 'citerne', 'tracteur', 'remorque', 'rampe')


def poly3(cam, pts3):
    from PIL import ImageDraw
    return [cam.p(*p) for p in pts3]


def masque_poly_px(shape, pts):
    from PIL import ImageDraw
    im = Image.new('L', (shape[1], shape[0]), 0); ImageDraw.Draw(im).polygon(pts, fill=255); return np.asarray(im) > 0


def blobs_postes(rgb_v, sc, m, pz):
    """Objets compacts non-herbe dans le parc (hors bâtiment, silo, quai, clôture proche) : mangeoires, auges, abreuvoirs, cabanes. Retourne la liste des centres (x, y) en px."""
    cam = sc.cam; H, W = rgb_v.shape[:2]
    lum, sat = V2.lum_sat(rgb_v); r, g, b = [rgb_v[..., i].astype(int) for i in range(3)]
    herbe = (g > r + 4) & (g > b + 10)
    zone = ndi.binary_erosion(pz, iterations=8) & ~S2.masque_occulteurs(cam, [o for o in m['occulteurs'] if o['nom'] in ('batiment', 'silo', 'quai')], marge=14)
    obj = ~herbe & zone
    obj = ndi.binary_opening(obj, iterations=2)
    lab_, n = ndi.label(obj); ar = ndi.sum(obj, lab_, range(1, n + 1)) if n else np.array([])
    idx = [i + 1 for i, a in enumerate(ar) if 30 <= a <= 2500]
    return [(c[1], c[0]) for c in ndi.center_of_mass(obj, lab_, idx)] if idx else []


def verifier(nom, d, vehs, mes_vide=None, cle=CLE, scene=None, autorises=AUTORISES):
    scene = scene or S3.exterieur_poulets3
    Rg, L = V2.verifier(nom, d, vehs, mes_vide, cle=cle, scene=scene)
    D = DOSSIERS[cle]; meta = json.load(open(os.path.join(d, '_meta', nom + '.json')))
    sc, m = scene(); cam = sc.cam
    spr = np.asarray(Image.open(os.path.join(d, nom + '.png')).convert('RGBA')); H, W = spr.shape[:2]
    fv = next((q for q in (os.path.join(d, nom + '_sans_poules.png'), os.path.join(d, '_meta', nom + '_sans_poules.png')) if os.path.exists(q)), ''); rgb_v = np.asarray(Image.open(fv).convert('RGB')) if fv else spr[..., :3]
    def st(code, enonce, seuil, mesure, ok, source, statut='VÉRIFIÉE'):
        L.append(dict(code=code, enonce=enonce, seuil=seuil, mesure=mesure, ok=bool(ok), source=source, statut=statut))
    q = m['quai']; lum, _ = V2.lum_sat(rgb_v)
    top = masque_poly_px((H, W), poly3(cam, q['dessus'])); face = masque_poly_px((H, W), poly3(cam, q['face']))
    top = ndi.binary_erosion(top, iterations=2); face = ndi.binary_erosion(face, iterations=2)
    lt, lf = float(lum[top].mean()), float(lum[face].mean()); clair = float((lum[top] > 150).mean())
    st('F14a', 'quai surélevé présent : le dessus du quai est clair (≥ 60 % des pixels > 150) et la face verticale est plus sombre que le dessus (≤ 0,90 x) ; le gabarit n\'a aucune rampe (le dossier n\'en définit pas)',
       'dessus clair ≥ 60 %, face ≤ 0,90 x dessus', f'dessus clair {100 * clair:.0f} %, face/dessus {lf / lt:.2f}', clair >= 0.6 and lf <= 0.90 * lt and 'rampe' not in D['quai'], 'image sans poules, polygones du quai du gabarit',
       'VÉRIFIÉE (dessus/face) ; HYPOTHÈSE si FLUX invente une rampe ailleurs : contrôle visuel')
    # camion collé au quai
    vp = meta.get('vehicules_poses', [{}])[0]; Lc = 9.0 * vp.get('facteur', 1.0); arriere = vp.get('v', 0) - Lc / 2; jeu = arriere - q['face_v']
    dans_x = q['x'][0] - 1.0 <= vp.get('u', -9) <= q['x'][1] + 1.0
    st('F14b', 'camion à une cabine collé au quai : arrière du camion à moins de 1,5 m de la face du quai (et pas dedans), centré sur le quai (u dans l\'étendue du quai)', '-0,2 m ≤ jeu ≤ 1,5 m, u dans le quai', f'jeu {jeu:.2f} m, u {vp.get("u")}', -0.2 <= jeu <= 1.5 and dans_x, 'position posée du sprite (longueur 9 m du sprite)')
    pq = m['porte_quai']; hq = q['haut']
    st('F14c', 'la porte du bâtiment est au niveau du quai : bas de la porte = hauteur du quai (à 0,05 m), porte dans l\'étendue du quai', '|bas - hauteur| ≤ 0,05 m', f'bas {pq[0][2]:.2f} m, quai {hq:.2f} m', abs(pq[0][2] - hq) <= 0.05 and q['x'][0] <= pq[0][0] and pq[1][0] <= q['x'][1], 'gabarit (porte peinte à cet endroit)')
    # mangeoires
    P = D['parc']; pz = V2.poly_masque(cam, P, (H, W)); cb = blobs_postes(rgb_v, sc, m, pz)
    postes = [('mangeoire', *c) for c in m['feed']] + [('auge', a[0], a[1]) for a in m['augets']] + [('abreuvoir', *c) for c in m['drink']]
    ok_win = 0; ent = []
    for (t, u, v) in postes:
        x, y = cam.p(u, v, 0.8); y2 = y; x0, x1, y0, y1 = int(x - 14), int(x + 14), int(y2 - 12), int(y2 + 12)
        w = rgb_v[max(0, y0):y1, max(0, x0):x1]
        if w.size == 0: continue
        r, g, b = [w[..., i].astype(int) for i in range(3)]; herbe = (g > r + 4) & (g > b + 10); ent.append(float((~herbe).mean()))
        ok_win += int((~herbe).mean() >= 0.30)
    st('F14d1', 'mangeoires, auges et abreuvoirs VISIBLES : objets compacts non-herbe détectés dans le parc (image sans poules, indépendant du plan) ; et part des emplacements prévus où la fenêtre n\'est pas de l\'herbe',
       '≥ 4 objets détectés ; ≥ 70 % des emplacements', f'{len(cb)} objets détectés ; {ok_win}/{len(postes)} emplacements', len(cb) >= 4 and ok_win >= 0.7 * len(postes), 'image sans poules vs plan du gabarit',
       'VÉRIFIÉE pour le comptage et la présence aux emplacements ; HYPOTHÈSE sur la nature des objets (mangeoire ou cabane ou autre objet : contrôle à l\'oeil sur la planche)')
    po = meta.get('poules', []); autour = 0
    for (t, u, v) in postes:
        n = sum(1 for p in po if math.hypot(p['u'] - u, p['v'] - v) <= 5.0); autour += int(n >= 3)
    st('F14d2', 'des poules AUTOUR des mangeoires, auges et abreuvoirs : part des postes avec ≥ 3 poules à moins de 5 m', '≥ 80 %', f'{100 * autour / len(postes):.0f} % ({autour}/{len(postes)})', autour >= 0.8 * len(postes), 'positions des poules posées')
    nombre = len(m['feed']) + len(m['augets']) + len(m['drink'])
    st('F14d3', 'équipement du parc dans le plan : mangeoires rondes + auges + abreuvoirs ronds, répartis (au moins 5 cases de 15 m différentes)', '≥ 4 mangeoires, ≥ 4 abreuvoirs, ≥ 5 cases',
       f"{len(m['feed'])} mangeoires, {len(m['augets'])} auges, {len(m['drink'])} abreuvoirs, {len({(int(u // 15), int(v // 15)) for _, u, v in postes})} cases", len(m['feed']) >= 4 and len(m['drink']) >= 4 and len({(int(u // 15), int(v // 15)) for _, u, v in postes}) >= 5, 'plan du gabarit')
    # aucun accessoire sans usage
    hors = [x for x in m['equipements_gabarit'] if x not in autorises]
    tube = m['occulteurs']; silo = next(o for o in tube if o['nom'] == 'silo')
    st('F14e1', 'aucun accessoire sans usage dans le gabarit : tout élément dessiné est dans la liste (bâtiment, quai, escalier, butoirs, silo + vis, clôture, cabanes, mangeoires, auges, abreuvoirs, camion) ; pas de palettes, caisses, balles, cuve',
       '0 élément hors liste', f'{len(hors)} hors liste {hors}', not hors and 'cuve' not in [o['nom'] for o in tube] and all(o['nom'] in ('batiment', 'silo', 'quai', 'cabane', 'mangeoire', 'auge', 'abreuvoir') for o in tube), 'liste du gabarit')
    # image : taches claires crème/paille compactes dans la cour (palettes, balles, caisses) hors camion, quai, silo
    cour = V2.poly_masque(cam, m['zones_sans_poules']['gravier'][0], (H, W))
    vb = vp.get('bbox', [0, 0, 0, 0]); camion = np.zeros((H, W), bool); camion[max(0, vb[1] - 6):vb[1] + vb[3] + 6, max(0, vb[0] - 6):vb[0] + vb[2] + 6] = True
    ex = S2.masque_occulteurs(cam, [o for o in m['occulteurs'] if o['nom'] in ('silo', 'quai', 'batiment')], marge=16) | camion
    lab = V2.rgb2lab(rgb_v.astype(float)[None] / 255.0)[0]
    paille = (lab[..., 1] > -1) & (lab[..., 2] > 22) & (lab[..., 0] > 55)
    z = ndi.binary_erosion(cour, iterations=6) & ~ex & (spr[..., 3] > 128)
    pp = ndi.binary_opening(paille & z, iterations=2); lb, n = ndi.label(pp); ar = ndi.sum(pp, lb, range(1, n + 1)) if n else np.array([])
    gros = [int(a) for a in ar if a >= 120]
    st('F14e2', 'aucune palette, caisse ou balle dans la cour : taches paille / bois compactes (≥ 120 px) dans la cour de service, hors camion, quai et silo, sur l\'image sans poules', '0 tache', f'{len(gros)} tache(s) {gros[:4]}', not gros, 'image sans poules',
       'VÉRIFIÉE sur les teintes paille ; HYPOTHÈSE pour une caisse grise : contrôle visuel')
    ok = [x['code'] for x in L if x['code'].startswith('F14') and not x['ok']]
    return Rg, L


if __name__ == '__main__':
    d = sys.argv[1]; nom = sys.argv[2] if len(sys.argv) > 2 else 'ferme_poulets_ext_v3'
    vs = {'camion_betail': os.path.join(FP.VEH_D, 'camion_betail.png')}
    Rg, L = verifier(nom, d, vs)
    for x in Rg + L: print(f"{x['code']:8s} {'OUI' if x['ok'] else 'NON'}  {str(x['mesure'])[:90]}")
