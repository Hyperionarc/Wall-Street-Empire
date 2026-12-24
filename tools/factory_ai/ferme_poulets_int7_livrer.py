#!/usr/bin/env python3
"""Livraison de l'intérieur poulets v7 (v6 + 6 trappes coulissantes avec rampes vers le parcours dans le mur côté parc) : rendu 2 passes, copie dans assets/phase2_hd_cloud/pilote/ferme_poulets_int_v7.png (+ _meta),
contrôles D1-D9 (dont DIFF contre v6 : rien d'autre n'a changé) + rejeu des contrôles I1-I25 de la v3.
    /root/imggen/venv/bin/python ferme_poulets_int7_livrer.py"""
import json, math, os, shutil, sys
import numpy as np
from PIL import Image, ImageDraw
from scipy.spatial import ConvexHull
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import fermes_post as FP, scenes_poulets_int3 as S3, scenes_poulets_int6 as S6, scenes_poulets_int7 as S7, verifier_poulets_int3 as VI, ferme_poulets9 as F9
NOM = 'ferme_poulets_int_v7'; NOM6 = 'ferme_poulets_int_v6'; PIL_D = FP.PIL_D; P = S3.P; S = S3.S


def masque_volume(box, shape, marge=18):
    u0, u1, v0, v1, z0, z1 = box; pts = np.array([[P(u, v, z)[0] / S, P(u, v, z)[1] / S] for u in (u0, u1) for v in (v0, v1) for z in (z0, z1)]); h = ConvexHull(pts); poly = [tuple(pts[i]) for i in h.vertices]
    m = Image.new('L', (shape[1], shape[0]), 0); d = ImageDraw.Draw(m); d.polygon(poly, fill=255); d.line(poly + [poly[0]], fill=255, width=2 * marge); return np.asarray(m) > 0


def masque_rect_mur(u0, u1, z0, z1, shape, v=0.0):
    m = Image.new('L', (shape[1], shape[0]), 0); ImageDraw.Draw(m).polygon([(P(u, v, z)[0] / S, P(u, v, z)[1] / S) for (u, z) in ((u0, z0), (u1, z0), (u1, z1), (u0, z1))], fill=255); return np.asarray(m) > 0


def verts(a): return (a[..., 1] > a[..., 0] + 14) & (a[..., 1] > a[..., 2] + 30)


def bois(a): return (a[..., 0] > a[..., 1] + 12) & (a[..., 1] > a[..., 2] + 14) & (a[..., :3].mean(axis=2) > 80) & (a[..., :3].mean(axis=2) < 215)


def main():
    out = os.path.join(FP.T, 'cand', 'poulets_int7'); sc = S7.rendre(); S3.visibilites(sc)
    cachees = [(h['u'], h['v'], h['z']) for h in sc.hens if h.get('visible', 1) < 0.6 and not h.get('nid')]
    sc = S7.rendre(ignore=cachees); S7.finaliser(sc, out, NOM)
    jp = os.path.join(out, '_meta', NOM + '.json'); meta = json.load(open(jp)); meta['boites_oeufs'] = sc.boites; meta['cartons_palettes'] = sc.cartons; meta['calibres'] = S6.CALIBRES; meta['acteurs'] = S6.ROLES; meta['litiere'] = dict(propre=[0.9, S6.U_RACLE - 0.2], sale=[S6.U_RACLE + 0.35, 39.6])
    meta['trappes'] = list(S7.ROLES_TRAPPES); meta['mur_trappes'] = 'v = 0 (côté parc) ; u_ext = u + 2 ; 3 trappes visibles entre les modules A'; json.dump(meta, open(jp, 'w'), indent=1, default=str)
    shutil.copy(os.path.join(out, NOM + '.png'), os.path.join(PIL_D, NOM + '.png')); shutil.copy(jp, os.path.join(PIL_D, '_meta', NOM + '.json')); shutil.copy(os.path.join(out, '_meta', NOM + '_sans_grain.png'), os.path.join(PIL_D, '_meta', NOM + '_sans_grain.png'))
    a6 = np.asarray(Image.open(os.path.join(PIL_D, NOM6 + '.png')).convert('RGBA')).astype(int); a7 = np.asarray(Image.open(os.path.join(PIL_D, NOM + '.png')).convert('RGBA')).astype(int); sh_ = a7.shape[:2]
    L = []
    def aj(code, enonce, seuil, mesure, ok, statut='VÉRIFIÉE'): L.append(dict(code=code, enonce=enonce, seuil=seuil, mesure=mesure, ok=bool(ok), statut=statut))
    aj('D1', 'taille et canal alpha identiques à v6', '2560 x 1600 RGBA', f'{a7.shape[1]} x {a7.shape[0]}', a7.shape == a6.shape == (1600, 2560, 4))
    ZONES = {f'trappe u={uc}': (uc - 1.4, uc + 1.4, -0.5, 1.3 if uc in S7.VISIBLES else 0.7, 0.0, 1.9) for uc in S7.TRAPPES}
    Z = np.zeros(sh_, bool)
    for nom, b in ZONES.items(): Z |= masque_volume(b, sh_)
    dif = np.abs(a6 - a7).max(axis=2) > 3; hors = dif & ~Z
    aj('D2', "RIEN d'autre n'a changé : pixels différents (> 3/255) hors des 6 volumes de trappe (mur côté parc, marche, poules proches)", '= 0', f"{int(hors.sum())} hors volumes ; {int(dif.sum())} différents au total ({100 * dif.sum() / dif.size:.2f} % de l'image) ; volumes = {100 * Z.sum() / Z.size:.1f} % de l'image", hors.sum() == 0)
    m6 = json.load(open(os.path.join(PIL_D, '_meta', NOM6 + '.json')))
    cle = lambda h: (h['u'], h['v'], h['z'], h['espece'], h['pose'], h['mir'])
    h6 = {cle(h) for h in m6['poules']}; h7 = {cle(h) for h in meta['poules']}; perdu = h6 - h7; nouv = h7 - h6
    dans = lambda h, uc: abs(h[0] - uc) < 1.0 and -0.3 < h[1] < 1.3
    ok_nv = all(any(dans(h, uc) for uc in S7.TRAPPES) for h in nouv)
    aj('D3', 'toutes les poules de v6 sont conservées ; les nouvelles poules sont aux trappes ; modules, boîtes à œufs, ouvriers identiques', 'poules perdues = 0 ; nouvelles poules toutes à moins de 1 m d\'une trappe ; ouvriers identiques', f'{len(h6)} poules v6, {len(h7)} en v7 : {len(perdu)} perdues, {len(nouv)} nouvelles (toutes près d\'une trappe : {ok_nv})',
       len(perdu) == 0 and ok_nv and len(nouv) >= 3 and sorted(m6['modules'], key=lambda x: x['nom']) == sorted(meta['modules'], key=lambda x: x['nom']) and m6['boites_oeufs'] == meta['boites_oeufs'] and sorted(map(str, m6['humains'])) == sorted(map(str, meta['humains'])))
    T = meta['trappes']; vis = [t for t in T if t['visible']]
    aire = lambda pts: 0.5 * abs(sum(pts[i][0] * pts[(i + 1) % 4][1] - pts[(i + 1) % 4][0] * pts[i][1] for i in range(4)))
    ar = [aire(t['ouverture_px']) for t in T]
    aj('D4', "6 trappes coulissantes dans le mur côté parc (v = 0), mêmes dimensions que l'extérieur v9 (1,4 m x 0,8 m, seuil 0,30 m, rampe 2,3 m), toutes à des positions différentes", '6 trappes ; 3 visibles ; embrasure >= 400 px² à l\'écran ; mêmes cotes que l\'extérieur',
       f"{len(T)} trappes, u = {[t['u'] for t in T]} ; visibles : {[t['u'] for t in vis]} ; aire embrasure {min(ar):.0f} px² ; cotes {T[0]['larg']} x {T[0]['haut']} m, seuil {T[0]['seuil']}, rampe {T[0]['rampe_ext']} m ; ext : {F9.TR_L} x {F9.TR_H}, seuil {F9.TR_SILL}, rampe {F9.RAMPE_D}",
       len(T) == 6 and len(vis) == 3 and min(ar) >= 400 and (T[0]['larg'], T[0]['haut'], T[0]['seuil'], T[0]['rampe_ext']) == (F9.TR_L, F9.TR_H, F9.TR_SILL, F9.RAMPE_D) and len(set(t['u'] for t in T)) == 6)
    res = []
    for t in vis:
        op = Image.new('L', (sh_[1], sh_[0]), 0); ImageDraw.Draw(op).polygon([tuple(p) for p in t['ouverture_px']], fill=255); op = np.asarray(op) > 0
        zone = Z & masque_volume((t['u'] - 1.0, t['u'] + 1.0, -0.3, 1.3, 0, 1.6), sh_, 2)
        g = int((verts(a7[..., :3]) & op).sum()); b = int((bois(a7) & zone).sum()); res.append((t['u'], g, b, int(op.sum())))
    aj('D5', "trappes VISIBLES : à travers l'embrasure on voit le parcours dehors (herbe verte, rampe en bois) ; marche-rampe en bois à l'intérieur", 'par trappe visible : >= 120 px d\'herbe dans l\'embrasure et >= 250 px de bois', f"(u, px herbe, px bois, px embrasure) = {res}", all(g >= 120 and b >= 250 for (_, g, b, _) in res))
    vieux = []
    for a in S7.ANCIENNES:
        r = masque_rect_mur(a - 0.22, a + 0.22, 0.02, 0.55, sh_); vieux.append((a, int((verts(a6[..., :3]) & r).sum()), int((verts(a7[..., :3]) & r).sum())))
    aj('D6', "les petits rectangles verts de v6 ont disparu (recouverts de mur crème ; seuls restent les vrais openings)", 'v6 : au moins un rectangle vert visible ; v7 : 0 px vert sur chaque ancien emplacement', f"(u, px verts v6, px verts v7) = {vieux}", sum(x[1] for x in vieux) > 0 and all(x[2] == 0 for x in vieux))
    aj('D7', 'flux d\'œufs et circulation humaine inchangés : mêmes tapis, mêmes ouvriers (positions, rôles), mêmes boîtes à œufs', 'identiques', f"{len(meta['belts'] if 'belts' in meta else meta.get('tapis', []))} tapis ; {len(meta['humains'])} ouvriers ; œufs {m6['oeufs']} -> {meta['oeufs']}",
       sorted(map(str, m6.get('tapis', []))) == sorted(map(str, meta.get('tapis', []))) and sorted(map(str, m6['humains'])) == sorted(map(str, meta['humains'])) and m6['oeufs'] == meta['oeufs'])
    ah = [(t['u'], sum(1 for h in meta['poules'] if abs(h['u'] - t['u']) < 1.0 and -0.3 < h['v'] < 1.3 and (h['u'], h['v'], h['z'], h['espece'], h['pose'], h['mir']) not in h6)) for t in vis]
    aj('D8', 'des poules aux trappes visibles : à l\'embrasure, sur la marche-rampe, au pied', 'au moins 3 poules par trappe visible', f'(u, poules) = {ah}', all(n >= 3 for _, n in ah))
    m2 = json.load(open(os.path.join(PIL_D, '_meta', 'ferme_poulets_int_v2.json'))); m2['modules'] = [dict(nom=f'{n}{k + 1}', u0=u0, u1=u1, vb=vb) for n, vb in (('A', 1.0), ('B', 5.2)) for k, (u0, u1) in enumerate([(2.5, 12.0), (14.0, 26.0), (28.0, 37.0)])]
    tmp = os.path.join(out, '_meta', 'temoin_v2.json'); json.dump(m2, open(tmp, 'w'))
    try: L3 = VI.verifier(PIL_D, NOM, temoin=(os.path.join(PIL_D, 'ferme_poulets_int_v2.png'), tmp))
    except Exception as e: L3 = []; aj('R', 'rejeu I1-I25 de la v3', 'sans erreur', repr(e), False)
    for x in L3: L.append(dict(x, code='v3-' + x['code']))
    # cohérence avec l'extérieur (axe des abris)
    axe = [(u, u + 2.0) for u in S7.TRAPPES]; arks = [a[0] for a in __import__("scenes_poulets4").exterieur_poulets4()[1]['arks']]
    aj('D9', "cohérence avec l'extérieur : mêmes trappes (taille, rampe) ; au moins 2 trappes du mur côté parc sur le même axe qu'un abri extérieur (u_ext = u + 2)", '>= 2 axes identiques (± 0,1 m)', f"u_ext des trappes {[a[1] for a in axe]} ; abris ext u = {arks[:3]} -> axes communs : {[a[1] for a in axe if any(abs(a[1] - b) < 0.1 for b in arks)]}", sum(1 for a in axe if any(abs(a[1] - b) < 0.1 for b in arks)) >= 2)
    os.makedirs(os.path.join(PIL_D, '_apercus'), exist_ok=True); json.dump(dict(controles=L, volumes=ZONES), open(os.path.join(PIL_D, '_apercus', 'regles_ferme_poulets_int_v7.json'), 'w'), indent=1, ensure_ascii=False, default=str)
    md = ['### Ferme de poulets, intérieur v7 (v6 + trappes coulissantes avec rampes vers le parcours) : contrôles automatiques', '', f'Fichier : `assets/phase2_hd_cloud/pilote/{NOM}.png` (2560 x 1600). D1-D9 = zones refaites + diff contre v6 ; « v3-I… » = contrôles de la v3 rejoués.', '', '| # | Règle | Seuil | Mesure | Verdict | Statut |', '|---|---|---|---|---|---|']
    for x in L: md.append(f"| {x['code']} | {x['enonce']} | {x['seuil']} | {x['mesure']} | {'OUI' if x['ok'] else 'NON'} | {x['statut']} |")
    open(os.path.join(PIL_D, '_apercus', 'regles_ferme_poulets_int_v7.md'), 'w').write('\n'.join(md) + '\n')
    for x in L:
        if not x['ok']: print('NON', x['code'], x['mesure'])
        elif x['code'].startswith('D'): print('OK', x['code'], x['mesure'])
    return all(x['ok'] for x in L)


if __name__ == '__main__':
    print('TOUT OK' if main() else 'ECHEC')
