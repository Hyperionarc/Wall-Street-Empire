#!/usr/bin/env python3
"""Livraison de l'intérieur poulets v5 (v4 + calibreuse sobre, sans arc-en-ciel) : rendu 2 passes, copie dans assets/phase2_hd_cloud/pilote/ferme_poulets_int_v5.png (+ _meta), contrôles C1-C6 + DIFF contre v4 + rejeu des contrôles I1-I25 / B de la v4.
    /root/imggen/venv/bin/python ferme_poulets_int5_livrer.py"""
import colorsys, json, os, shutil, sys
import numpy as np
from PIL import Image, ImageDraw
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import fermes_post as FP, scenes_poulets_int3 as S3, scenes_poulets_int5 as S5, verifier_poulets_int3 as VI
NOM = 'ferme_poulets_int_v5'; NOM4 = 'ferme_poulets_int_v4'; PIL_D = FP.PIL_D; P = S3.P; S = S3.S


def rect_zone(marge=14):
    pts = [P(u, v, z) for u in (41.0, 47.5) for v in (10.0, 12.2) for z in (0.0, 1.7)]; xs = [p[0] / S for p in pts]; ys = [p[1] / S for p in pts]
    return (int(min(xs)) - marge, int(min(ys)) - marge, int(max(xs)) + marge, int(max(ys)) + marge)


def masque_poly(pts, shape):
    m = Image.new('L', (shape[1], shape[0]), 0); ImageDraw.Draw(m).polygon([(x / S, y / S) for x, y in pts], fill=255); return np.asarray(m) > 0


def teintes(a, m):
    """Nombre de familles de teinte (secteurs de 30 degrés) réellement saturées (S > 0,45, V > 0,35) occupant >= 1,5 % de la zone, et saturation moyenne."""
    px = a[m][:, :3].astype(float) / 255.0; hsv = np.array([colorsys.rgb_to_hsv(*p) for p in px[::3]]); sat = hsv[:, 1]; val = hsv[:, 2]
    ok = (sat > 0.45) & (val > 0.35); bins = np.floor(hsv[ok, 0] * 12).astype(int); n = sum(1 for b in range(12) if (bins == b).sum() >= 0.015 * len(hsv))
    return n, float(sat.mean())


def main():
    out = os.path.join(FP.T, 'cand', 'poulets_int5'); sc = S5.rendre(); S3.visibilites(sc)
    cachees = [(h['u'], h['v'], h['z']) for h in sc.hens if h.get('visible', 1) < 0.6 and not h.get('nid')]
    sc = S5.rendre(ignore=cachees); S5.finaliser(sc, out, NOM)
    jp = os.path.join(out, '_meta', NOM + '.json'); meta = json.load(open(jp)); meta['boites_oeufs'] = sc.boites; meta['cartons_palettes'] = sc.cartons; meta['calibres'] = S5.CALIBRES; json.dump(meta, open(jp, 'w'), indent=1)
    shutil.copy(os.path.join(out, NOM + '.png'), os.path.join(PIL_D, NOM + '.png')); shutil.copy(jp, os.path.join(PIL_D, '_meta', NOM + '.json')); shutil.copy(os.path.join(out, '_meta', NOM + '_sans_grain.png'), os.path.join(PIL_D, '_meta', NOM + '_sans_grain.png'))
    a4 = np.asarray(Image.open(os.path.join(PIL_D, NOM4 + '.png')).convert('RGBA')).astype(int); a5 = np.asarray(Image.open(os.path.join(PIL_D, NOM + '.png')).convert('RGBA')).astype(int)
    Z = rect_zone(); L = []
    def aj(code, enonce, seuil, mesure, ok, statut='VÉRIFIÉE'): L.append(dict(code=code, enonce=enonce, seuil=seuil, mesure=mesure, ok=bool(ok), statut=statut))
    aj('C1', 'taille et canal alpha identiques à v4', '2560 x 1600 RGBA', f'{a5.shape[1]} x {a5.shape[0]}', a5.shape == a4.shape == (1600, 2560, 4))
    dif = np.abs(a4 - a5).max(axis=2) > 3; ys, xs = np.nonzero(dif); hors = dif.copy(); hors[Z[1]:Z[3], Z[0]:Z[2]] = False
    aj('C2', 'RIEN d\'autre n\'a changé : pixels différents (> 3/255) hors du rectangle calibreuse + tablette de sortie', '= 0', f'{int(hors.sum())} hors rectangle {Z} ; {int(dif.sum())} dedans ({100 * dif.sum() / dif.size:.2f} % de l\'image), changements x {xs.min()}-{xs.max()} y {ys.min()}-{ys.max()}', hors.sum() == 0)
    h4 = json.load(open(os.path.join(PIL_D, '_meta', NOM4 + '.json')))
    nv = lambda L_: [{k: v for k, v in x.items() if k != 'visible'} for x in L_]
    mem = (nv(h4['poules']) == nv(meta['poules']) and nv(h4['humains']) == nv(meta['humains']) and h4['modules'] == meta['modules'] and h4['boites_oeufs'] == meta['boites_oeufs'] and h4['cartons_palettes'] == meta['cartons_palettes'])
    aj('C3', 'mêmes poules, modules, ouvriers (position, pose, taille ; hors mesure de visibilité), boîtes à œufs (positions et états) et cartons de palettes que v4', 'identiques', f"{len(meta['poules'])} poules, {len(meta['humains'])} ouvriers, {len(meta['boites_oeufs'])} boîtes", mem)
    lids = [P(41.9 + k * 0.95 + du, 10.2 + dv, 1.42) for k in range(6) for (du, dv) in ((0, 0), (0.8, 0), (0.8, 1.3), (0, 1.3))]
    mk = np.zeros(a5.shape[:2], bool)
    for k in range(6):
        mk |= masque_poly([P(41.9 + k * 0.95 + du, 10.2 + dv, 1.42) for (du, dv) in ((0, 0), (0.8, 0), (0.8, 1.3), (0, 1.3))], a5.shape[:2])
    n4, s4 = teintes(a4, mk); n5, s5 = teintes(a5, mk)
    aj('C4', 'couvercles des 6 voies : plus d\'arc-en-ciel (familles de teintes saturées ; témoin v4)', 'v5 <= 1 famille, saturation moyenne < 0,15 ; v4 >= 5 (témoin)', f'v4 : {n4} familles, sat {s4:.2f} ; v5 : {n5} familles, sat {s5:.2f}', n5 <= 1 and s5 < 0.15 and n4 >= 5)
    mg = np.zeros(a5.shape[:2], bool)
    for k in range(6):
        a = 41.9 + k * 0.95; mg |= masque_poly([P(a + 0.2, 11.70, 0.78), P(a + 0.6, 11.70, 0.78), P(a + 0.6, 11.97, 0.50), P(a + 0.2, 11.97, 0.50)], a5.shape[:2])
    ng4, sg4 = teintes(a4, mg); ng5, sg5 = teintes(a5, mg)
    aj('C5', 'goulottes de sortie : inox / blanc, sans couleur (témoin v4 colorées)', 'v5 saturation moyenne < 0,15 ; v4 > 0,3', f'v4 : sat {sg4:.2f} ({ng4} familles) ; v5 : sat {sg5:.2f} ({ng5} familles)', sg5 < 0.15 and sg4 > 0.3)
    aj('C6', 'plaquettes de calibre discrètes : 6 plaquettes XL L M S XS B, d\'un seul bleu (celui de la chambre froide)', '6 plaquettes, 1 bleu', f"{len(S5.CALIBRES)} plaquettes {S5.CALIBRES}, bleu {S5.BLEU_FR} = chambre froide (70, 120, 180)", len(S5.CALIBRES) == 6 and S5.BLEU_FR == (70, 120, 180))
    m2 = json.load(open(os.path.join(PIL_D, '_meta', 'ferme_poulets_int_v2.json'))); m2['modules'] = [dict(nom=f'{n}{k + 1}', u0=u0, u1=u1, vb=vb) for n, vb in (('A', 1.0), ('B', 5.2)) for k, (u0, u1) in enumerate([(2.5, 12.0), (14.0, 26.0), (28.0, 37.0)])]
    tmp = os.path.join(out, '_meta', 'temoin_v2.json'); json.dump(m2, open(tmp, 'w'))
    try: L3 = VI.verifier(PIL_D, NOM, temoin=(os.path.join(PIL_D, 'ferme_poulets_int_v2.png'), tmp))
    except Exception as e: L3 = []; aj('R', 'rejeu I1-I25 de la v3', 'sans erreur', repr(e), False)
    for x in L3: L.append(dict(x, code='v3-' + x['code']))
    os.makedirs(os.path.join(PIL_D, '_apercus'), exist_ok=True); json.dump(dict(controles=L, rect_zone=Z), open(os.path.join(PIL_D, '_apercus', 'regles_ferme_poulets_int_v5.json'), 'w'), indent=1, ensure_ascii=False, default=str)
    md = ['### Ferme de poulets, intérieur v5 (v4 + calibreuse sobre) : contrôles automatiques', '', f'Fichier : `assets/phase2_hd_cloud/pilote/{NOM}.png` (2560 x 1600). C1-C6 = zone refaite + diff contre v4 ; « v3-I… » = contrôles de la v3 rejoués.', '', '| # | Règle | Seuil | Mesure | Verdict | Statut |', '|---|---|---|---|---|---|']
    for x in L: md.append(f"| {x['code']} | {x['enonce']} | {x['seuil']} | {x['mesure']} | {'OUI' if x['ok'] else 'NON'} | {x['statut']} |")
    open(os.path.join(PIL_D, '_apercus', 'regles_ferme_poulets_int_v5.md'), 'w').write('\n'.join(md) + '\n')
    for x in L:
        if not x['ok']: print('NON', x['code'], x['mesure'])
        elif x['code'].startswith('C'): print('OK', x['code'], x['mesure'])
    return all(x['ok'] for x in L)


if __name__ == '__main__':
    print('TOUT OK' if main() else 'ECHEC')
