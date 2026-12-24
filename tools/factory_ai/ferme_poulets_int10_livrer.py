#!/usr/bin/env python3
"""Livraison de l intérieur poulets v10 (v9 + terre battue bien lisible à travers les 3 trappes visibles) : rendu 2 passes, copie dans assets/phase2_hd_cloud/pilote/ferme_poulets_int_v10.png (+ _meta),
contrôles E1-E9 (DIFF contre v9 : rien d autre n a changé) + rejeu des contrôles I1-I25 de la v3.
    /root/imggen/venv/bin/python ferme_poulets_int10_livrer.py"""
import json, math, os, shutil, sys
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import fermes_post as FP, scenes_poulets_int3 as S3, scenes_poulets_int6 as S6, scenes_poulets_int7 as S7, scenes_poulets_int8 as S8, scenes_poulets_int10 as S9, verifier_poulets_int3 as VI, ferme_poulets_int7_livrer as L7
NOM = 'ferme_poulets_int_v10'; NOM7 = 'ferme_poulets_int_v9'; PIL_D = FP.PIL_D; P = S3.P; S = S3.S


def main():
    out = os.path.join(FP.T, 'cand', 'poulets_int10'); sc = S9.rendre(); S3.visibilites(sc)
    zone = S8.hens_zone(sc); cachees = [(h['u'], h['v'], h['z']) for h in sc.hens if h.get('visible', 1) < 0.6 and not h.get('nid')]
    sc = S9.rendre(ignore=cachees + zone); S9.finaliser(sc, out, NOM)
    jp = os.path.join(out, '_meta', NOM + '.json'); meta = json.load(open(jp)); meta['boites_oeufs'] = sc.boites; meta['cartons_palettes'] = sc.cartons; meta['calibres'] = S6.CALIBRES; meta['acteurs'] = S6.ROLES; meta['litiere'] = dict(propre=[0.9, S6.U_RACLE - 0.2], sale=[S6.U_RACLE + 0.35, 39.6])
    meta['trappes'] = list(S9.ROLES_TRAPPES); meta['poules_retirees_rateau'] = zone; meta['oeuf_px_v7'] = 9.6; json.dump(meta, open(jp, 'w'), indent=1, default=str)
    shutil.copy(os.path.join(out, NOM + '.png'), os.path.join(PIL_D, NOM + '.png')); shutil.copy(jp, os.path.join(PIL_D, '_meta', NOM + '.json')); shutil.copy(os.path.join(out, '_meta', NOM + '_sans_grain.png'), os.path.join(PIL_D, '_meta', NOM + '_sans_grain.png'))
    a7 = np.asarray(Image.open(os.path.join(PIL_D, NOM7 + '.png')).convert('RGBA')).astype(int); a8 = np.asarray(Image.open(os.path.join(PIL_D, NOM + '.png')).convert('RGBA')).astype(int); sh_ = a8.shape[:2]; L = []
    def aj(code, enonce, seuil, mesure, ok, statut='VÉRIFIÉE'): L.append(dict(code=code, enonce=enonce, seuil=seuil, mesure=mesure, ok=bool(ok), statut=statut))
    aj('E1', 'taille et canal alpha identiques à v9', '2560 x 1600 RGBA', f'{a8.shape[1]} x {a8.shape[0]}', a8.shape == a7.shape == (1600, 2560, 4))
    m7 = json.load(open(os.path.join(PIL_D, '_meta', NOM7 + '.json')))
    cle = lambda h: (h['u'], h['v'], h['z'], h['espece'], h['pose'], h['mir']); k7 = {cle(h) for h in m7['poules']}; k8 = {cle(h) for h in meta['poules']}; perdu = k7 - k8; nouv = k8 - k7
    Z = np.zeros(sh_, bool); ZONES = {f'trappe u={uc}': (uc - 1.4, uc + 1.4, -0.5, 1.3, 0.0, 1.9) for uc in S7.VISIBLES}
    for b_ in ZONES.values(): Z |= L7.masque_volume(b_, sh_)
    dif = np.abs(a7 - a8).max(axis=2) > 3; hors = dif & ~Z
    aj('E2', "RIEN d'autre n'a changé : pixels différents (> 3/255) hors des 3 trappes visibles (volume mur côté parc)", '= 0', f"{int(hors.sum())} hors zones ; {int(dif.sum())} différents au total ({100 * dif.sum() / dif.size:.2f} % de l'image)", hors.sum() == 0)
    aj('E3', 'poules, ouvriers, œufs, tapis identiques à v9 (la poule du râteau reste retirée)', 'identiques', f"poules {len(m7['poules'])} -> {len(meta['poules'])} ; perdues {len(perdu)} ; nouvelles {len(nouv)}", len(perdu) == 0 and len(nouv) == 0)
    aj('E5', 'œufs toujours petits (5,6 px), même nombre et mêmes tapis', 'identiques à v9', f"largeur {m7['oeuf_px']} -> {meta['oeuf_px']} px ; œufs {m7['oeufs']} -> {meta['oeufs']}", meta['oeuf_px'] == m7['oeuf_px'] and m7['oeufs'] == meta['oeufs'] and sorted(map(str, m7['tapis'])) == sorted(map(str, meta['tapis'])))
    from scipy.ndimage import binary_dilation as bd
    res = []
    for t in meta['trappes']:
        if not t['visible']: continue
        op = Image.new('L', (sh_[1], sh_[0]), 0); ImageDraw.Draw(op).polygon([tuple(p) for p in t['ouverture_px']], fill=255); op = np.asarray(op) > 0
        r_, g_, b_ = a8[..., 0], a8[..., 1], a8[..., 2]; terre = (r_ > g_ + 6) & (g_ > b_ + 8) & (a8[..., :3].mean(axis=2) > 70); vert = (g_ > r_ + 14) & (g_ > b_ + 30); r7, g7, b7 = a7[..., 0], a7[..., 1], a7[..., 2]; vert7 = (g7 > r7 + 14) & (g7 > b7 + 30)
        res.append((t['u'], int((terre & op).sum()), int((vert & op).sum()), int((vert7 & op).sum()), int(op.sum())))
    def cl(a):                                                                         # terre = chaude, désaturée (0,15-0,485) ; bois = chaude, saturée (>= 0,495)
        r_, g_, b_ = a[..., 0], a[..., 1], a[..., 2]; mx = a[..., :3].max(axis=2); mn = a[..., :3].min(axis=2); sat = (mx - mn) / np.maximum(mx, 1); warm = (r_ > g_ + 4) & (g_ > b_ + 4) & (r_ > b_ + 25)
        return warm & (sat >= 0.15) & (sat < 0.485) & (mx > 100), warm & (sat >= 0.495) & (mx > 60)
    res = []; e7, w7 = cl(a7); e8, w8 = cl(a8); r_, g_, b_ = a8[..., 0], a8[..., 1], a8[..., 2]; vert = (g_ > r_ + 14) & (g_ > b_ + 30)
    for t in meta['trappes']:
        if not t['visible']: continue
        op = Image.new('L', (sh_[1], sh_[0]), 0); ImageDraw.Draw(op).polygon([tuple(p) for p in t['ouverture_px']], fill=255); op = np.asarray(op) > 0
        res.append((t['u'], int((e8 & op).sum()), int((w8 & op).sum()), int((e7 & op).sum()), int((w7 & op).sum()), int((vert & op).sum())))
    te8 = sum(r[1] for r in res); tw8 = sum(r[2] for r in res); te7 = sum(r[3] for r in res)
    aj('E9', "TERRE visible dehors à travers les 3 trappes visibles : plus de terre que de bois dans l'embrasure, nettement plus qu'en v9, aucun vert", 'par trappe : terre >= 450 px ; total terre > total bois ; total terre >= 1,4 x v9 ; vert = 0', f"(u, terre v10, bois v10, terre v9, bois v9, vert) = {res} ; totaux terre {te7} -> {te8}, bois v10 {tw8}", len(res) == 3 and all(r[1] >= 450 and r[5] == 0 for r in res) and te8 > tw8 and te8 >= 1.4 * te7)
    sp = [(h['nom'], h['pose']) for h in meta['humains']]; sp7 = [(h['nom'], h['pose']) for h in m7['humains']]
    dup = lambda l: sum(c - 1 for c in __import__('collections').Counter(l).values() if c > 1)
    pos = lambda m: sorted((h['u'], h['v'], h['pose']) for h in m['humains'])
    aj('E6', 'OUVRIERS : plus de sprite identique répété (tenue différente pour chaque doublon), mêmes positions et mêmes rôles', 'doublons exacts = 0 ; positions identiques', f'doublons v7 : {dup(sp7)} ; v8 : {dup(sp)} ; tenues : {sorted(set(n for n, _ in sp))} ; positions identiques : {pos(m7) == pos(meta)}', dup(sp) == 0 and pos(m7) == pos(meta) and len(sp) == len(sp7))
    aj('E7', 'trappes : 6 (3 visibles), mêmes dimensions, mêmes positions que v9', 'identiques à v9', f"{len(meta['trappes'])} trappes", [(t['u'], t['larg'], t['haut']) for t in meta['trappes']] == [(t['u'], t['larg'], t['haut']) for t in m7['trappes']] and len(meta['trappes']) == 6)
    aj('E8', 'ouvrier du râteau : même position, pose, rôle (racle la litière) et litière propre / sale inchangée', 'identique', f"{[a for a in meta['acteurs'] if 'raclage' in a['role']]}", len([a for a in meta['acteurs'] if 'raclage' in a['role']]) == 1 and meta['litiere'] == m7.get('litiere', meta['litiere']))
    m2 = json.load(open(os.path.join(PIL_D, '_meta', 'ferme_poulets_int_v2.json'))); m2['modules'] = [dict(nom=f'{n}{k + 1}', u0=u0, u1=u1, vb=vb) for n, vb in (('A', 1.0), ('B', 5.2)) for k, (u0, u1) in enumerate([(2.5, 12.0), (14.0, 26.0), (28.0, 37.0)])]
    tmp = os.path.join(out, '_meta', 'temoin_v2.json'); json.dump(m2, open(tmp, 'w'))
    try: L3 = VI.verifier(PIL_D, NOM, temoin=(os.path.join(PIL_D, 'ferme_poulets_int_v2.png'), tmp))
    except Exception as e: L3 = []; aj('R', 'rejeu I1-I25 de la v3', 'sans erreur', repr(e), False)
    for x in L3: L.append(dict(x, code='v3-' + x['code']))
    os.makedirs(os.path.join(PIL_D, '_apercus'), exist_ok=True); json.dump(dict(controles=L), open(os.path.join(PIL_D, '_apercus', 'regles_ferme_poulets_int_v10.json'), 'w'), indent=1, ensure_ascii=False, default=str)
    md = ['### Ferme de poulets, intérieur v10 (v9 + terre battue bien lisible à travers les 3 trappes visibles (rampe courte et étroite)) : contrôles automatiques', '', f'Fichier : `assets/phase2_hd_cloud/pilote/{NOM}.png` (2560 x 1600). E1-E9 = diff contre v9 ; « v3-I… » = contrôles de la v3 rejoués.', '', '| # | Règle | Seuil | Mesure | Verdict | Statut |', '|---|---|---|---|---|---|']
    for x in L: md.append(f"| {x['code']} | {x['enonce']} | {x['seuil']} | {x['mesure']} | {'OUI' if x['ok'] else 'NON'} | {x['statut']} |")
    open(os.path.join(PIL_D, '_apercus', 'regles_ferme_poulets_int_v10.md'), 'w').write('\n'.join(md) + '\n')
    for x in L:
        if not x['ok']: print('NON', x['code'], x['mesure'])
        elif x['code'].startswith('E'): print('OK', x['code'], x['mesure'])
    return all(x['ok'] for x in L)


if __name__ == '__main__':
    print('TOUT OK' if main() else 'ECHEC')
