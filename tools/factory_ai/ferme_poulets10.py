#!/usr/bin/env python3
"""Extérieur poulets v10 = v9 corrigée sur le ré-audit (poulets v9 / int v7) :
  - le pignon visible est le côté EMBALLAGE (salle d'emballage + chambre froide) : les 3 trappes + rampes + portillons du pignon sont RETIRÉS (le pignon et sa clôture sont exactement ceux de v8) ;
  - on garde les 6 trappes des 3 cabanes (2 par cabane) avec rampes et poules, mais à l'ÉCHELLE : vraie trappe à poules 0,40 x 0,45 m, rampe de 1,5 m de long sur 0,55 m de large (v9 : trappes de 0,8 m, rampes de 1,5 m x 1,0 m).
Tout le reste identique à v8 / v9.
    /root/imggen/venv/bin/python ferme_poulets10.py -> travail/v2/cand/poulets_v10/"""
import inspect, json, math, os, random, sys
import numpy as np
from PIL import Image
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import fermes_post as FP, scenes_poulets4 as S4, poules_lib as PL, verifier_poulets4 as V4, ferme_poulets6 as F6, ferme_poulets7 as F7, ferme_poulets8 as F8, ferme_poulets9 as F9, humains_acteurs as HA
T = FP.T; NOM = 'ferme_poulets_ext_v10'; PIL_D = FP.PIL_D
TR_L, TR_H, TR_SILL = 0.40, 0.45, 0.22                       # vraie trappe à poules
RAMPE_D, RAMPE_L = 1.5, 0.55
# trappe() de v9 avec un cadre bois proportionné à la petite trappe (3,5 cm au lieu de 8 cm)
_ns = dict(F9.__dict__); exec(inspect.getsource(F9.trappe).replace('fr = 0.08', 'fr = 0.035'), _ns); trappe = _ns['trappe']
monde = F9.monde; poser_poule = F9.poser_poule; poser9 = F9.poser9


def construire(sortie):
    os.makedirs(os.path.join(sortie, '_meta'), exist_ok=True)
    sc, m_ = S4.exterieur_poulets4(); cam2 = F6.Cam2(sc.cam); mj = json.load(open(os.path.join(PIL_D, '_meta', 'ferme_poulets_ext_v6.json')))
    base = Image.open(os.path.join(PIL_D, '_meta', 'ferme_poulets_ext_v6_sans_poules.png')).convert('RGBA'); base, npx = F7.efface_objet_noir(base)
    rect_rampe = F8.rampe_beton(base, cam2)
    eq = F6.equipements(); ed = F6.a_dessiner(eq)
    F7.palette_oeufs(base, cam2, 41.0, 46.9, 1.3); F7.palette_oeufs(base, cam2, 49.7, 46.7, 1.3)
    zones = [h[2] for h in F7.HUMAINS if h[1] == 'marche']
    poules, ombres, seuil = F8.placer_poules8(cam2, m_, ed, base, zones)                  # mêmes poules que v8 (même tirage) : on retire ensuite celles gênées par une rampe
    # ---- trappes ----
    trs = []
    for i, (au, av, th) in enumerate(m_['arks']):
        if th != 0 or av > 31: continue
        Lh, Wh = 4.6, 2.8
        
        trs.append(dict(lieu='cabane%d' % i, **trappe(base, cam2, '+v', av + Wh / 2, au + 0.9, seuil=TR_SILL, haut=TR_H, largeur=TR_L, d_ramp=RAMPE_D, l_ramp=RAMPE_L, volet=1, graine=20 + i)))
        trs.append(dict(lieu='cabane%d' % i, **trappe(base, cam2, '+u', au + Lh / 2, av + 0.1, seuil=TR_SILL, haut=TR_H, largeur=TR_L, d_ramp=RAMPE_D, l_ramp=RAMPE_L, volet=-1, graine=30 + i)))
    # ---- poules gênées par une rampe : retirées ; poules de v8 conservées ----
    def chevauche(p, rc, m=2):
        x, y, w, h = p['bbox']; return not (x + w < rc[0] - m or x > rc[2] + m or y + h < rc[1] - m or y > rc[3] + m)
    saute = {id(p) for p in poules if any(chevauche(p, t['obj']) for t in trs)}; gardees = [p for p in poules if id(p) not in saute]; retirees = len(saute)
    im = poser9(base, cam2, poules, saute)
    # ---- poules qui empruntent les trappes ----
    rnd = random.Random(97); sup = []
    cyc = ['brune', 'blanche', 'blanche', 'brune', 'brune', 'blanche', 'blanche']; cnt = [0]
    def esp(): cnt[0] += 1; return cyc[cnt[0] % len(cyc)]
    for k, t in enumerate(trs):
        f, W, s = t['face'], t['W'], t['s']; z0 = t['seuil']; dd = t['d_ramp']; lg = t['largeur']
        # 1) poule à l'embrasure : seule la moitié haute visible (clippée dans l'ouverture)
        if True:
            u_, v_, z_ = monde(f, W, s + rnd.uniform(-0.1, 0.1), z0 + 0.04, 0.0)
            rc = poser_poule(im, cam2, u_, v_, z_, esp(), 1, 0.7, bool(rnd.random() < 0.5), clip=t['ouverture']); sup.append(dict(trappe=k, role='embrasure', bbox=rc))
        # 2) poule sur la rampe (qui monte ou descend)
        for (tt, pose, role) in ((0.38, 3, 'descend'),) + (((0.72, 3, 'monte'),) if t['lieu'] == 'pignon' else ()):
            ss = s; u_, v_, z_ = monde(f, W, ss, z0 * (1 - tt), dd * tt)
            mir = (role == 'monte') ^ (f == '+v'); rc = poser_poule(im, cam2, u_, v_, z_, esp(), pose, 0.75, mir); sup.append(dict(trappe=k, role=role, bbox=rc))
        # 3) poules au pied de la rampe (dehors)
        for j in range(2 if t['lieu'] == 'pignon' else 1):
            ss = s + rnd.uniform(-0.6, 0.6); dist = dd + rnd.uniform(0.35, 1.0); u_, v_, z_ = monde(f, W, ss, 0, dist)
            rc = poser_poule(im, cam2, u_, v_, z_, esp(), rnd.choice([2, 2, 1]), rnd.choice([0.9, 1.0]), rnd.random() < 0.5); sup.append(dict(trappe=k, role='pied', bbox=rc))
    # ---- ouvriers + véhicules ----
    hum = []
    for (nom, pose, (u, v, z), mir, ret, acc, role) in sorted(F7.HUMAINS, key=lambda h: h[2][0] + h[2][1]):
        hh = HA.pose_humain(im, cam2, u, v, nom, pose, z=z, mir=mir, retouche=ret, accessoire=acc, ombre=1.0); hh['role'] = role; hum.append(hh)
    vl = [dict(x) for x in mj['vehicules_poses']]
    for x in vl:
        if x['nom'] == 'camion_betail': x['v'] = F7.CAMION_V
    vehs = {'camion_betail': V4.PLEIN, 'tracteur': os.path.join(FP.VEH_D, 'tracteur.png')}
    out = FP.pose_vehicules(im, F6.ScG(cam2), vl, vehs); out.save(os.path.join(sortie, NOM + '.png'))
    M = dict(mj); M.update(scene=NOM, poules=gardees, poules_trappes=sup, trappes=trs, poules_retirees_v8=retirees, humains=hum, vehicules_poses=vl, px_objet_noir_effaces=npx, E_poule=F8.E_POULE, graine_poules=F8.GRAINE, palettes_quai=[[41.0, 46.9], [49.7, 46.7]],
              rampe_rect_px=rect_rampe, zones_ombre=ombres, seuil_ombre=seuil, lisse_px_retires=[],
              points_interet=dict(mangeoires=m_['feed'] + [(c[0], c[1]) for c in m_.get('augets', [])], abreuvoirs=m_['drink'], abris=[(a[0], a[1]) for a in m_['arks']]))
    json.dump(M, open(os.path.join(sortie, '_meta', NOM + '.json'), 'w'), indent=1, default=lambda o: o.tolist() if hasattr(o, 'tolist') else str(o))
    return out, M


if __name__ == '__main__':
    sortie = os.path.join(T, 'cand', 'poulets_v10'); out, M = construire(sortie); print('ok trappes', len(M['trappes']), 'poules', len(M['poules']), '+', len(M['poules_trappes']), 'retirées', M['poules_retirees_v8'], out.size)
