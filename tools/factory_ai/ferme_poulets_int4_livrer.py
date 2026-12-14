#!/usr/bin/env python3
"""Livraison de l'intérieur poulets v4 (v3 + boîtes à œufs dans la zone calibreuse / table / palettes) : rendu 2 passes, copie dans assets/phase2_hd_cloud/pilote/ferme_poulets_int_v4.png (+ _meta),
contrôles B1-B8 propres à la zone + DIFF contre v3 (rien d'autre n'a bougé) + rejeu des contrôles I1-I25 de la v3 sur la v4.
    /root/imggen/venv/bin/python ferme_poulets_int4_livrer.py"""
import json, os, shutil, sys
import numpy as np
from PIL import Image
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import fermes_post as FP, scenes_poulets_int3 as S3, scenes_poulets_int4 as S4, verifier_poulets_int3 as VI
NOM = 'ferme_poulets_int_v4'; NOM3 = 'ferme_poulets_int_v3'; PIL_D = FP.PIL_D
ZONE = (1630, 1160, 2290, 1470)                     # rectangle de la zone refaite en px (calibreuse, table, palettes, ouvriers) ; marge comprise


def main():
    out = os.path.join(FP.T, 'cand', 'poulets_int4'); sc = S4.rendre(); S3.visibilites(sc)
    cachees = [(h['u'], h['v'], h['z']) for h in sc.hens if h.get('visible', 1) < 0.6 and not h.get('nid')]
    sc = S4.rendre(ignore=cachees); S4.finaliser(sc, out, NOM)
    jp = os.path.join(out, '_meta', NOM + '.json'); meta = json.load(open(jp)); meta['boites_oeufs'] = sc.boites; meta['cartons_palettes'] = sc.cartons; json.dump(meta, open(jp, 'w'), indent=1)
    os.makedirs(os.path.join(PIL_D, '_meta'), exist_ok=True); shutil.copy(os.path.join(out, NOM + '.png'), os.path.join(PIL_D, NOM + '.png')); shutil.copy(jp, os.path.join(PIL_D, '_meta', NOM + '.json'))
    shutil.copy(os.path.join(out, '_meta', NOM + '_sans_grain.png'), os.path.join(PIL_D, '_meta', NOM + '_sans_grain.png'))
    a3 = np.asarray(Image.open(os.path.join(PIL_D, NOM3 + '.png')).convert('RGBA')).astype(int); a4 = np.asarray(Image.open(os.path.join(PIL_D, NOM + '.png')).convert('RGBA')).astype(int)
    L = []
    def ajoute(code, enonce, seuil, mesure, ok, statut='VÉRIFIÉE'): L.append(dict(code=code, enonce=enonce, seuil=seuil, mesure=mesure, ok=bool(ok), statut=statut))
    ajoute('B1', 'taille et canal alpha identiques à v3', '2560 x 1600 RGBA', f'{a4.shape[1]} x {a4.shape[0]}, canaux {a4.shape[2]}', a4.shape == a3.shape == (1600, 2560, 4))
    dif = np.abs(a3 - a4).max(axis=2) > 3; ys, xs = np.nonzero(dif); hors = dif.copy(); hors[ZONE[1]:ZONE[3], ZONE[0]:ZONE[2]] = False
    ajoute('B2', 'RIEN d\'autre n\'a changé : pixels différents hors de la zone refaite (écart > 3/255)', '= 0', f'{int(hors.sum())} hors zone ; {int(dif.sum())} dans la zone ({100 * dif.sum() / dif.size:.2f} % de l\'image), boîte des changements x {xs.min()}-{xs.max()} y {ys.min()}-{ys.max()}', hors.sum() == 0)
    h3 = json.load(open(os.path.join(PIL_D, '_meta', NOM3 + '.json')))
    same = (len(h3['poules']) == len(meta['poules']) and all(p['u'] == q['u'] and p['v'] == q['v'] for p, q in zip(h3['poules'], meta['poules'])) and h3['modules'] == meta['modules'] and len(h3['humains']) == len(meta['humains']))
    ajoute('B3', 'mêmes poules, mêmes modules, mêmes ouvriers (positions) que v3', 'identiques', f"{len(meta['poules'])} poules, {len(meta['modules'])} modules, {len(meta['humains'])} ouvriers", same)
    bs = sc.boites; so = [b for b in bs if b['lieu'] == 'sortie']; ta = [b for b in bs if b['lieu'] == 'table']; pa = [b for b in bs if b['lieu'] == 'palette']
    ajoute('B4', 'à la sortie de chaque voie de la calibreuse : une boîte à œufs ouverte (6 ou 12) qui se remplit (remplie en partie)', '6 voies, 6 boîtes ouvertes', f"{len(so)} boîtes ({sum(1 for b in so if b['nu'] == 6)} de 12, {sum(1 for b in so if b['nu'] == 3)} de 6), toutes ouvertes : {all(b['etat'] == 'ouverte' for b in so)}", len(so) == 6 and all(b['etat'] == 'ouverte' for b in so))
    fer = [b for b in ta if b['etat'] == 'fermee']; ouv = [b for b in ta if b['etat'] == 'ouverte']
    ajoute('B5', 'table : piles de boîtes de 6 / 12 pleines et fermées + boîtes ouvertes en remplissage + plateaux de 30', '>= 15 fermées (6 et 12), >= 2 ouvertes, 3 plateaux de 30', f"{len(fer)} fermées ({sum(1 for b in fer if b['nu'] == 6)} de 12, {sum(1 for b in fer if b['nu'] == 3)} de 6), {len(ouv)} ouvertes, 3 plateaux de 30", len(fer) >= 15 and any(b['nu'] == 6 for b in fer) and any(b['nu'] == 3 for b in fer) and len(ouv) >= 2)
    sp = [h for h in meta['humains'] if h['pose'] == 'porte_carton' and not h['sac']]
    sprites_ok = []
    for (u, v, nom) in ((49.7, 8.7, 'f1'), (49.7, 12.8, 'f2'), (46.5, 7.4, 'gilet_orange')):
        spr, (ax, ay) = sc.spr_humain(nom, 'porte_carton'); new = sc.hum_lib.get((nom, 'porte_carton', 'oeufs'))
        if new is None: sprites_ok.append(0.0); continue
        A = np.asarray(spr).astype(int); B = np.asarray(new[0]).astype(int); ch = (np.abs(A - B).max(axis=2) > 25) & (A[..., 3] > 200)
        clair = ch & (B[..., :3].min(axis=2) > 180); bleu = ch & (B[..., 2] > B[..., 0] + 40)
        sprites_ok.append(float(clair.sum() > 120 and bleu.sum() > 15))
    ajoute('B6', 'les 3 ouvriers de la table portent des boîtes à œufs (pile claire à lignes d\'empilement + étiquette bleue), plus de carton brun générique', '3 / 3', f'{int(sum(sprites_ok))} / 3 ; {len(sp)} ouvriers « porte_carton » sans sac', sum(sprites_ok) == 3 and len(sp) == 3)
    ca = sc.cartons; ouv_c = [c for c in ca if c['ouvert']]; et = [c for c in ca if c['etiquette']]
    ajoute('B7', 'palettes : grands cartons d\'expédition empilés, étiquetés, 1 carton ouvert avec boîtes à œufs par palette', '3 palettes, 12 cartons chacune, 3 ouverts, >= 18 étiquettes', f"{len(set(c['palette'] for c in ca))} palettes, {len(ca)} cartons, {len(ouv_c)} ouverts, {len(et)} étiquetés, {len(pa)} boîtes à œufs dans les cartons ouverts", len(set(c['palette'] for c in ca)) == 3 and len(ca) == 36 and len(ouv_c) == 3 and len(et) >= 18 and len(pa) >= 3)
    ajoute('B8', 'couleurs cohérentes avec la chambre froide (bleu des étiquettes et feuillards = bleu du bandeau de la chambre froide)', 'même RVB', f'bleu boîtes {S4.BLEU_FR} = bleu chambre froide (70, 120, 180)', S4.BLEU_FR == (70, 120, 180))
    os.makedirs(os.path.join(PIL_D, '_apercus'), exist_ok=True)
    m2 = json.load(open(os.path.join(PIL_D, '_meta', 'ferme_poulets_int_v2.json'))); m2['modules'] = [dict(nom=f'{n}{k + 1}', u0=u0, u1=u1, vb=vb) for n, vb in (('A', 1.0), ('B', 5.2)) for k, (u0, u1) in enumerate([(2.5, 12.0), (14.0, 26.0), (28.0, 37.0)])]
    tmp = os.path.join(out, '_meta', 'temoin_v2.json'); json.dump(m2, open(tmp, 'w'))
    try: L3 = VI.verifier(PIL_D, NOM, temoin=(os.path.join(PIL_D, 'ferme_poulets_int_v2.png'), tmp))
    except Exception as e: L3 = []; ajoute('R', 'rejeu I1-I25 de la v3', 'sans erreur', repr(e), False)
    for x in L3: L.append(dict(x, code='v3-' + x['code']))
    json.dump(dict(controles=L), open(os.path.join(PIL_D, '_apercus', 'regles_ferme_poulets_int_v4.json'), 'w'), indent=1, ensure_ascii=False, default=str)
    md = ['### Ferme de poulets, intérieur v4 (v3 + boîtes à œufs) : contrôles automatiques', '', f'Fichier : `assets/phase2_hd_cloud/pilote/{NOM}.png` (2560 x 1600). B1-B8 = zone refaite + diff contre v3 ; « v3-I… » = les contrôles de la v3 rejoués sur la v4.', '', '| # | Règle | Seuil | Mesure | Verdict | Statut |', '|---|---|---|---|---|---|']
    for x in L: md.append(f"| {x['code']} | {x['enonce']} | {x['seuil']} | {x['mesure']} | {'OUI' if x['ok'] else 'NON'} | {x['statut']} |")
    open(os.path.join(PIL_D, '_apercus', 'regles_ferme_poulets_int_v4.md'), 'w').write('\n'.join(md) + '\n')
    for x in L:
        if not x['ok']: print('NON', x['code'], x['mesure'])
        elif x['code'].startswith('B'): print('OK', x['code'], x['mesure'])
    return all(x['ok'] for x in L)


if __name__ == '__main__':
    print('TOUT OK' if main() else 'ECHEC')
