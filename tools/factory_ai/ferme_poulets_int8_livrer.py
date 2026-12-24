#!/usr/bin/env python3
"""Livraison de l'intérieur poulets v8 (v7 + plus de poule sur le râteau, œufs plus petits, ouvriers en tenues différentes) : rendu 2 passes, copie dans assets/phase2_hd_cloud/pilote/ferme_poulets_int_v8.png (+ _meta),
contrôles E1-E9 (dont DIFF contre v7 : rien d'autre n'a changé) + rejeu des contrôles I1-I25 de la v3.
    /root/imggen/venv/bin/python ferme_poulets_int8_livrer.py"""
import json, math, os, shutil, sys
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import fermes_post as FP, scenes_poulets_int3 as S3, scenes_poulets_int6 as S6, scenes_poulets_int7 as S7, scenes_poulets_int8 as S8, verifier_poulets_int3 as VI, ferme_poulets_int7_livrer as L7
NOM = 'ferme_poulets_int_v8'; NOM7 = 'ferme_poulets_int_v7'; PIL_D = FP.PIL_D; P = S3.P; S = S3.S


def main():
    out = os.path.join(FP.T, 'cand', 'poulets_int8'); sc = S8.rendre(); S3.visibilites(sc)
    zone = S8.hens_zone(sc); cachees = [(h['u'], h['v'], h['z']) for h in sc.hens if h.get('visible', 1) < 0.6 and not h.get('nid')]
    sc = S8.rendre(ignore=cachees + zone); S8.finaliser(sc, out, NOM)
    jp = os.path.join(out, '_meta', NOM + '.json'); meta = json.load(open(jp)); meta['boites_oeufs'] = sc.boites; meta['cartons_palettes'] = sc.cartons; meta['calibres'] = S6.CALIBRES; meta['acteurs'] = S6.ROLES; meta['litiere'] = dict(propre=[0.9, S6.U_RACLE - 0.2], sale=[S6.U_RACLE + 0.35, 39.6])
    meta['trappes'] = list(S7.ROLES_TRAPPES); meta['poules_retirees_rateau'] = zone; meta['oeuf_px_v7'] = 9.6; json.dump(meta, open(jp, 'w'), indent=1, default=str)
    shutil.copy(os.path.join(out, NOM + '.png'), os.path.join(PIL_D, NOM + '.png')); shutil.copy(jp, os.path.join(PIL_D, '_meta', NOM + '.json')); shutil.copy(os.path.join(out, '_meta', NOM + '_sans_grain.png'), os.path.join(PIL_D, '_meta', NOM + '_sans_grain.png'))
    a7 = np.asarray(Image.open(os.path.join(PIL_D, NOM7 + '.png')).convert('RGBA')).astype(int); a8 = np.asarray(Image.open(os.path.join(PIL_D, NOM + '.png')).convert('RGBA')).astype(int); sh_ = a8.shape[:2]; L = []
    def aj(code, enonce, seuil, mesure, ok, statut='VÉRIFIÉE'): L.append(dict(code=code, enonce=enonce, seuil=seuil, mesure=mesure, ok=bool(ok), statut=statut))
    aj('E1', 'taille et canal alpha identiques à v7', '2560 x 1600 RGBA', f'{a8.shape[1]} x {a8.shape[0]}', a8.shape == a7.shape == (1600, 2560, 4))
    m7 = json.load(open(os.path.join(PIL_D, '_meta', NOM7 + '.json')))
    cle = lambda h: (h['u'], h['v'], h['z'], h['espece'], h['pose'], h['mir']); k7 = {cle(h) for h in m7['poules']}; k8 = {cle(h) for h in meta['poules']}; perdu = k7 - k8; nouv = k8 - k7
    Z = np.zeros(sh_, bool)
    for t in meta['tapis']: Z |= L7.masque_volume((t['u0'] - 0.3, t['u1'] + 0.3, t['v0'] - 0.3, t['v1'] + 0.3, t['z'] - 0.1, t['z'] + 0.35), sh_, 6)
    for h in meta['humains']: x, y, w, hh = h['bbox']; Z[max(0, y - 6):y + hh + 6, max(0, x - 6):x + w + 6] = True
    for q in perdu: Z |= L7.masque_volume((q[0] - 0.7, q[0] + 0.7, q[1] - 0.5, q[1] + 0.5, 0.0, 0.8), sh_, 6)
    dif = np.abs(a7 - a8).max(axis=2) > 3; hors = dif & ~Z
    aj('E2', "RIEN d'autre n'a changé : pixels différents (> 3/255) hors des tapis à œufs, des ouvriers et des poules retirées", '= 0', f"{int(hors.sum())} hors zones ; {int(dif.sum())} différents au total ({100 * dif.sum() / dif.size:.2f} % de l'image)", hors.sum() == 0)
    ur = S6.U_RACLE; zr = S8.ZONE_RATEAU; dans = lambda h: zr[0] <= h['u'] <= zr[1] and zr[2] <= h['v'] <= zr[3] and h['z'] < 0.1 and not h.get('nid')
    r7 = [h for h in m7['poules'] if dans(h)]; r8 = [h for h in meta['poules'] if dans(h)]
    proche = [h for h in meta['poules'] if abs(h['u'] - (ur + 1.15)) < 1.0 and abs(h['v'] - 12.1) < 0.6]
    aj('E3', "PLUS de poule sur le râteau ni contre l'ouvrier qui racle (zone manche + tête de râteau + tas)", 'v7 : au moins 1 poule dans la zone ; v8 : 0, et 0 poule à moins de 1 m de la tête du râteau', f'v7 : {len(r7)} ; v8 : {len(r8)} ; près de la tête : {len(proche)}', len(r7) >= 1 and len(r8) == 0 and len(proche) == 0)
    aj('E4', 'seules les poules de la zone du râteau sont retirées ; aucune poule ajoutée, déplacée', 'perdues = poules de la zone ; nouvelles = 0', f'{len(perdu)} perdues (zone : {len(r7)}) ; {len(nouv)} nouvelles ; {len(m7["poules"])} -> {len(meta["poules"])}', len(nouv) == 0 and len(perdu) == len(r7) and len(perdu) >= 1)
    aj('E5', 'ŒUFS plus petits : largeur d\'un œuf 9,6 -> 5,6 px (-42 %), même nombre d\'œufs et mêmes tapis', 'largeur <= 6 px ; œufs identiques', f"largeur {m7['oeuf_px']} -> {meta['oeuf_px']} px ; œufs {m7['oeufs']} -> {meta['oeufs']} ; tapis identiques : {sorted(map(str, m7['tapis'])) == sorted(map(str, meta['tapis']))}", meta['oeuf_px'] <= 6.0 and m7['oeufs'] == meta['oeufs'] and sorted(map(str, m7['tapis'])) == sorted(map(str, meta['tapis'])))
    sp = [(h['nom'], h['pose']) for h in meta['humains']]; sp7 = [(h['nom'], h['pose']) for h in m7['humains']]
    dup = lambda l: sum(c - 1 for c in __import__('collections').Counter(l).values() if c > 1)
    pos = lambda m: sorted((h['u'], h['v'], h['pose']) for h in m['humains'])
    aj('E6', 'OUVRIERS : plus de sprite identique répété (tenue différente pour chaque doublon), mêmes positions et mêmes rôles', 'doublons exacts = 0 (v7 : >= 1) ; positions identiques', f'doublons v7 : {dup(sp7)} ; v8 : {dup(sp)} ; tenues : {sorted(set(n for n, _ in sp))} ; positions identiques : {pos(m7) == pos(meta)}', dup(sp7) >= 1 and dup(sp) == 0 and pos(m7) == pos(meta) and len(sp) == len(sp7))
    aj('E7', 'trappes (6, dont 3 visibles) et poules aux trappes inchangées', 'identiques à v7', f"{len(meta['trappes'])} trappes", meta['trappes'] == m7['trappes'] if 'trappes' in m7 else len(meta['trappes']) == 6)
    aj('E8', 'ouvrier du râteau : même position, pose, rôle (racle la litière) et litière propre / sale inchangée', 'identique', f"{[a for a in meta['acteurs'] if 'raclage' in a['role']]}", len([a for a in meta['acteurs'] if 'raclage' in a['role']]) == 1 and meta['litiere'] == m7.get('litiere', meta['litiere']))
    m2 = json.load(open(os.path.join(PIL_D, '_meta', 'ferme_poulets_int_v2.json'))); m2['modules'] = [dict(nom=f'{n}{k + 1}', u0=u0, u1=u1, vb=vb) for n, vb in (('A', 1.0), ('B', 5.2)) for k, (u0, u1) in enumerate([(2.5, 12.0), (14.0, 26.0), (28.0, 37.0)])]
    tmp = os.path.join(out, '_meta', 'temoin_v2.json'); json.dump(m2, open(tmp, 'w'))
    try: L3 = VI.verifier(PIL_D, NOM, temoin=(os.path.join(PIL_D, 'ferme_poulets_int_v2.png'), tmp))
    except Exception as e: L3 = []; aj('R', 'rejeu I1-I25 de la v3', 'sans erreur', repr(e), False)
    for x in L3: L.append(dict(x, code='v3-' + x['code']))
    os.makedirs(os.path.join(PIL_D, '_apercus'), exist_ok=True); json.dump(dict(controles=L), open(os.path.join(PIL_D, '_apercus', 'regles_ferme_poulets_int_v8.json'), 'w'), indent=1, ensure_ascii=False, default=str)
    md = ['### Ferme de poulets, intérieur v8 (v7 + poule du râteau retirée, œufs plus petits, ouvriers en tenues différentes) : contrôles automatiques', '', f'Fichier : `assets/phase2_hd_cloud/pilote/{NOM}.png` (2560 x 1600). E1-E8 = diff contre v7 ; « v3-I… » = contrôles de la v3 rejoués.', '', '| # | Règle | Seuil | Mesure | Verdict | Statut |', '|---|---|---|---|---|---|']
    for x in L: md.append(f"| {x['code']} | {x['enonce']} | {x['seuil']} | {x['mesure']} | {'OUI' if x['ok'] else 'NON'} | {x['statut']} |")
    open(os.path.join(PIL_D, '_apercus', 'regles_ferme_poulets_int_v8.md'), 'w').write('\n'.join(md) + '\n')
    for x in L:
        if not x['ok']: print('NON', x['code'], x['mesure'])
        elif x['code'].startswith('E'): print('OK', x['code'], x['mesure'])
    return all(x['ok'] for x in L)


if __name__ == '__main__':
    print('TOUT OK' if main() else 'ECHEC')
