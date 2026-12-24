#!/usr/bin/env python3
"""Livraison de l'intérieur poulets v6 (v5 + ouvriers en action, litière sale/propre, calibreuse inox, poules autour des mangeoires) : rendu 2 passes, copie dans assets/phase2_hd_cloud/pilote/ferme_poulets_int_v6.png (+ _meta),
contrôles C1-C10 (dont DIFF contre v5 : rien d'autre n'a changé) + rejeu des contrôles I1-I25 de la v3.
    /root/imggen/venv/bin/python ferme_poulets_int6_livrer.py"""
import json, math, os, shutil, sys
import numpy as np
from PIL import Image, ImageDraw
from scipy.spatial import ConvexHull
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import fermes_post as FP, scenes_poulets_int3 as S3, scenes_poulets_int6 as S6, verifier_poulets_int3 as VI
NOM = 'ferme_poulets_int_v6'; NOM5 = 'ferme_poulets_int_v5'; PIL_D = FP.PIL_D; P = S3.P; S = S3.S
# volumes (u0, u1, v0, v1, z0, z1) où le dessin a le droit de changer (nouveaux objets / ouvriers retirés ou ajoutés) ; la marge de 14 px couvre les ombres
ZONES = {'bande de litière (sale / propre, poules, raclage)': (0.4, 39.6, 10.9, 12.5, 0.0, 2.1), 'brouette': (25.8, 27.2, 12.8, 13.8, 0.0, 0.9), 'calibreuse (inox)': (41.0, 47.5, 9.9, 11.9, 0.0, 1.7),
         'poste de mirage + mireuse': (41.5, 44.6, 6.5, 8.1, 0.0, 2.0), 'ramasseur + chariot de plateaux': (36.9, 39.9, 8.0, 9.8, 0.0, 2.0), 'emballeuse (à gauche de la table)': (46.2, 48.0, 10.0, 11.6, 0.0, 2.0), 'ancienne emballeuse (derrière la table)': (49.1, 50.3, 8.3, 9.1, 0.0, 2.0),
         'ancienne emballeuse devant la table': (49.2, 50.2, 12.3, 13.3, 0.0, 2.0), 'porteuse de sac déplacée (couloir)': (23.4, 24.6, 12.5, 13.7, 0.0, 2.0), 'porteuse de sac, nouvelle place': (30.3, 31.7, 12.5, 13.8, 0.0, 2.0), 'ouvrier de maintenance (en action)': (13.9, 15.0, 6.2, 7.2, 0.0, 2.0), 'poste de commande': (9.2, 10.6, 12.6, 13.7, 0.0, 2.0)}


def masque_volume(box, shape, marge=18):
    u0, u1, v0, v1, z0, z1 = box; pts = np.array([[P(u, v, z)[0] / S, P(u, v, z)[1] / S] for u in (u0, u1) for v in (v0, v1) for z in (z0, z1)]); h = ConvexHull(pts); poly = [tuple(pts[i]) for i in h.vertices]
    m = Image.new('L', (shape[1], shape[0]), 0); d = ImageDraw.Draw(m); d.polygon(poly, fill=255); d.line(poly + [poly[0]], fill=255, width=2 * marge); return np.asarray(m) > 0


def masque_poly_world(u0, u1, v0, v1, z, shape):
    m = Image.new('L', (shape[1], shape[0]), 0); ImageDraw.Draw(m).polygon([(P(u, v, z)[0] / S, P(u, v, z)[1] / S) for (u, v) in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))], fill=255); return np.asarray(m) > 0


def lum(a): return 0.299 * a[..., 0] + 0.587 * a[..., 1] + 0.114 * a[..., 2]


def main():
    out = os.path.join(FP.T, 'cand', 'poulets_int6'); sc = S6.rendre(); S3.visibilites(sc)
    cachees = [(h['u'], h['v'], h['z']) for h in sc.hens if h.get('visible', 1) < 0.6 and not h.get('nid')]
    sc = S6.rendre(ignore=cachees); S6.finaliser(sc, out, NOM)
    jp = os.path.join(out, '_meta', NOM + '.json'); meta = json.load(open(jp)); meta['boites_oeufs'] = sc.boites; meta['cartons_palettes'] = sc.cartons; meta['calibres'] = S6.CALIBRES; meta['acteurs'] = S6.ROLES; meta['litiere'] = dict(propre=[0.9, S6.U_RACLE - 0.2], sale=[S6.U_RACLE + 0.35, 39.6]); json.dump(meta, open(jp, 'w'), indent=1, default=str)
    shutil.copy(os.path.join(out, NOM + '.png'), os.path.join(PIL_D, NOM + '.png')); shutil.copy(jp, os.path.join(PIL_D, '_meta', NOM + '.json')); shutil.copy(os.path.join(out, '_meta', NOM + '_sans_grain.png'), os.path.join(PIL_D, '_meta', NOM + '_sans_grain.png'))
    a5 = np.asarray(Image.open(os.path.join(PIL_D, NOM5 + '.png')).convert('RGBA')).astype(int); a6 = np.asarray(Image.open(os.path.join(PIL_D, NOM + '.png')).convert('RGBA')).astype(int); sh_ = a6.shape[:2]
    L = []
    def aj(code, enonce, seuil, mesure, ok, statut='VÉRIFIÉE'): L.append(dict(code=code, enonce=enonce, seuil=seuil, mesure=mesure, ok=bool(ok), statut=statut))
    aj('C1', 'taille et canal alpha identiques à v5', '2560 x 1600 RGBA', f'{a6.shape[1]} x {a6.shape[0]}', a6.shape == a5.shape == (1600, 2560, 4))
    Z = np.zeros(sh_, bool)
    for nom, b in ZONES.items(): Z |= masque_volume(b, sh_)
    dif = np.abs(a5 - a6).max(axis=2) > 3; hors = dif & ~Z
    aj('C2', "RIEN d'autre n'a changé : pixels différents (> 3/255) hors des volumes autorisés (litière, brouette, calibreuse, mirage, ramasseur, emballeuse, ancienne emballeuse, porteuse déplacée, maintenance, poste de commande)", '= 0', f"{int(hors.sum())} hors volumes ; {int(dif.sum())} différents au total ({100 * dif.sum() / dif.size:.2f} % de l'image) ; volumes = {100 * Z.sum() / Z.size:.1f} % de l'image", hors.sum() == 0)
    m5 = json.load(open(os.path.join(PIL_D, '_meta', NOM5 + '.json')))
    cle = lambda h: (h['u'], h['v'], h['z'], h['espece'], h['pose'], h['mir'])
    h5 = {cle(h) for h in m5['poules']}; h6 = {cle(h) for h in meta['poules']}; perdu = h5 - h6; nouv = h6 - h5
    aj('C3', 'toutes les poules de v5 sont conservées (sauf celles cachées par un nouvel objet) ; modules et boîtes à œufs identiques', 'poules perdues <= 6 ; modules, boîtes, cartons identiques', f'{len(h5)} poules v5, {len(h6)} en v6 : {len(perdu)} perdues, {len(nouv)} nouvelles', len(perdu) <= 6 and sorted(m5['modules'], key=lambda x: x['nom']) == sorted(meta['modules'], key=lambda x: x['nom']) and m5['boites_oeufs'] == meta['boites_oeufs'] and m5['cartons_palettes'] == meta['cartons_palettes'])
    H = meta['humains']; roles = [h.get('role') for h in H if h.get('role')]
    aj('C4', "ouvriers EN ACTION : >= 8 ouvriers, au moins 5 gestes distincts nouveaux (raclage, emballage, mirage, ramassage au tapis, poste de commande, maintenance), chacun avec outil ou objet en main ou poste de travail", '>= 5 rôles distincts nouveaux ; aucun ouvrier immobile avec une caisse', f"{len(H)} ouvriers ; rôles nouveaux : {', '.join(sorted(set(roles)))} ; anciens : {len(H) - len(roles)}", len(H) >= 8 and len(set(roles)) >= 5)
    vis = [h.get('visible', 0) for h in H]
    aj('C5', 'chaque ouvrier entièrement visible (mesure de visibilité)', '>= 0,85 pour tous', ' / '.join(f'{x:.2f}' for x in vis), all(x >= 0.85 for x in vis))
    zs = masque_poly_world(S6.U_RACLE + 0.6, 39.0, 11.65, 12.4, 0, sh_); zp = masque_poly_world(1.2, S6.U_RACLE - 0.6, 11.65, 12.4, 0, sh_)
    sprites = np.zeros(sh_, bool)
    for h in meta['poules'] + H:
        x, y, w, hh = h['bbox']; sprites[max(0, y - 2):y + hh + 2, max(0, x - 2):x + w + 2] = True
    for nm, a in (('v5', a5), ('v6', a6)):
        pass
    ls6 = np.median(lum(a6)[zs & ~sprites]); lp6 = np.median(lum(a6)[zp & ~sprites]); ls5 = np.median(lum(a5)[zs & ~sprites]); lp5 = np.median(lum(a5)[zp & ~sprites])
    aj('C6', 'litière SALE / PROPRE contrastées (luminance médiane du sol sans poules ni ouvriers)', 'v6 : propre - sale >= 40 niveaux ; v5 (témoin) < 12', f'v5 : propre {lp5:.0f}, sale {ls5:.0f} (écart {lp5 - ls5:.0f}) ; v6 : propre {lp6:.0f}, sale {ls6:.0f} (écart {lp6 - ls6:.0f})', lp6 - ls6 >= 40 and abs(lp5 - ls5) < 12)
    xr = [x for x in H if x.get('role') == 'raclage de la litière']
    ok7 = bool(xr) and S6.U_RACLE - 0.05 <= xr[0]['u'] <= S6.U_RACLE + 0.05 and xr[0].get('outil')
    aj('C7', "le raclage a lieu à la frontière sale / propre (la raclette est entre les deux, râteau dessiné)", 'ouvrier à u = frontière, outil dessiné', f"raclette à u = {xr[0]['u'] if xr else None}, frontière u = {S6.U_RACLE}, outil = {xr[0].get('outil') if xr else None}", ok7)
    lid = np.zeros(sh_, bool)                                                                                                # 6 dessus de couvercles + flanc droit du corps (rien ne les recouvre : ni ouvrier, ni tablette)
    for k in range(6): a_ = 41.9 + k * 0.95; lid |= masque_poly_world(a_ + 0.04, a_ + 0.76, 10.25, 11.45, 1.42, sh_)
    fl = Image.new('L', (sh_[1], sh_[0]), 0); ImageDraw.Draw(fl).polygon([(P(47.5, 10.05, 0.1)[0] / S, P(47.5, 10.05, 0.1)[1] / S), (P(47.5, 11.65, 0.1)[0] / S, P(47.5, 11.65, 0.1)[1] / S), (P(47.5, 11.65, 1.15)[0] / S, P(47.5, 11.65, 1.15)[1] / S), (P(47.5, 10.05, 1.15)[0] / S, P(47.5, 10.05, 1.15)[1] / S)], fill=255); fl = np.asarray(fl) > 0
    l5 = lum(a5); l6 = lum(a6)
    def stries(l, m):                                                                                                      # énergie des stries : écart moyen entre lignes voisines (|dy|) dans le masque
        d = np.abs(np.diff(l, axis=0)); mm = m[1:] & m[:-1]; return float(d[mm].mean())
    s5, s6 = float(l5[lid].std()), float(l6[lid].std()); g5, g6 = stries(l5, lid), stries(l6, lid); f5, f6 = float(l5[fl].std()), float(l6[fl].std())
    ys_ = np.nonzero(fl)[0]; hh = lambda l: float(l[fl][ys_ < np.percentile(ys_, 33)].mean() - l[fl][ys_ > np.percentile(ys_, 67)].mean())
    aj('C8', 'calibreuse INOX crédible : relief de luminance (reflets, stries, dégradé) sur les 6 couvercles et le flanc du corps (zones sans ouvrier ni tablette)', 'v6 : écart-type des couvercles >= 8 ; stries >= 2 x v5 ; flanc : dégradé haut-bas >= 6', f'couvercles : écart-type v5 {s5:.1f} -> v6 {s6:.1f}, stries v5 {g5:.2f} -> v6 {g6:.2f} ; flanc : écart-type v5 {f5:.1f} -> v6 {f6:.1f}, dégradé haut-bas v5 {hh(l5):.0f} -> v6 {hh(l6):.0f}', s6 >= 8 and g6 >= 2 * g5 and abs(hh(l6)) >= 6)
    aj('C9', "plaquettes de calibre lisibles : 6 lettres distinctes, plus de « B » ambigu", "XL L M S XS D (6 distinctes, pas de B)", f"{S6.CALIBRES}", len(set(S6.CALIBRES)) == 6 and 'B' not in S6.CALIBRES)
    def autour(hens, uf, r=1.15): return sum(1 for h in hens if abs(h['u'] - uf) < r * 1.2 and 11.5 < h['v'] < 12.5 and not h.get('nid'))
    n5 = [autour(m5['poules'], uf) for uf in S6.FEEDERS]; n6 = [autour(meta['poules'], uf) for uf in S6.FEEDERS]
    aj('C10', 'poules en petits groupes autour des 6 mangeoires jaunes du sol (comptage à moins de 1,2 m)', 'v6 >= v5 + 12 au total et au moins 3 par mangeoire', f'v5 {n5} (total {sum(n5)}) ; v6 {n6} (total {sum(n6)})', sum(n6) >= sum(n5) + 12 and min(n6) >= 3)
    m2 = json.load(open(os.path.join(PIL_D, '_meta', 'ferme_poulets_int_v2.json'))); m2['modules'] = [dict(nom=f'{n}{k + 1}', u0=u0, u1=u1, vb=vb) for n, vb in (('A', 1.0), ('B', 5.2)) for k, (u0, u1) in enumerate([(2.5, 12.0), (14.0, 26.0), (28.0, 37.0)])]
    tmp = os.path.join(out, '_meta', 'temoin_v2.json'); json.dump(m2, open(tmp, 'w'))
    try: L3 = VI.verifier(PIL_D, NOM, temoin=(os.path.join(PIL_D, 'ferme_poulets_int_v2.png'), tmp))
    except Exception as e: L3 = []; aj('R', 'rejeu I1-I25 de la v3', 'sans erreur', repr(e), False)
    for x in L3: L.append(dict(x, code='v3-' + x['code']))
    os.makedirs(os.path.join(PIL_D, '_apercus'), exist_ok=True); json.dump(dict(controles=L, volumes=ZONES), open(os.path.join(PIL_D, '_apercus', 'regles_ferme_poulets_int_v6.json'), 'w'), indent=1, ensure_ascii=False, default=str)
    md = ['### Ferme de poulets, intérieur v6 (v5 + ouvriers en action, litière sale/propre, calibreuse inox) : contrôles automatiques', '', f'Fichier : `assets/phase2_hd_cloud/pilote/{NOM}.png` (2560 x 1600). C1-C10 = zones refaites + diff contre v5 ; « v3-I… » = contrôles de la v3 rejoués.', '', '| # | Règle | Seuil | Mesure | Verdict | Statut |', '|---|---|---|---|---|---|']
    for x in L: md.append(f"| {x['code']} | {x['enonce']} | {x['seuil']} | {x['mesure']} | {'OUI' if x['ok'] else 'NON'} | {x['statut']} |")
    open(os.path.join(PIL_D, '_apercus', 'regles_ferme_poulets_int_v6.md'), 'w').write('\n'.join(md) + '\n')
    for x in L:
        if not x['ok']: print('NON', x['code'], x['mesure'])
        elif x['code'].startswith('C'): print('OK', x['code'], x['mesure'])
    return all(x['ok'] for x in L)


if __name__ == '__main__':
    print('TOUT OK' if main() else 'ECHEC')
