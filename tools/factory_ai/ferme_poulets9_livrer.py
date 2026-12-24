#!/usr/bin/env python3
"""Livraison de l'extérieur poulets v9 (v8 + trappes d'accès avec rampes sur le pignon et les abris, poules qui les empruntent) : rendu, copie dans assets/phase2_hd_cloud/pilote/ferme_poulets_ext_v9.png (+ _meta),
contrôles H1-H10 (dont diff pixel contre v8), tableau md/json.
    /root/imggen/venv/bin/python ferme_poulets9_livrer.py"""
import json, math, os, shutil, sys
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import fermes_post as FP, scenes_poulets4 as S4, ferme_poulets6 as F6, ferme_poulets9 as F9, ferme_poulets8_livrer as L8, poules_lib as PL
NOM = 'ferme_poulets_ext_v9'; NOM8 = 'ferme_poulets_ext_v8'; PIL_D = FP.PIL_D


def bois(a): return (a[..., 0] > a[..., 1] + 12) & (a[..., 1] > a[..., 2] + 14) & (a[..., :3].mean(axis=2) > 85) & (a[..., :3].mean(axis=2) < 225)


def main():
    out = os.path.join(FP.T, 'cand', 'poulets_v9'); im, M = F9.construire(out)
    shutil.copy(os.path.join(out, NOM + '.png'), os.path.join(PIL_D, NOM + '.png')); shutil.copy(os.path.join(out, '_meta', NOM + '.json'), os.path.join(PIL_D, '_meta', NOM + '.json'))
    a9 = np.asarray(Image.open(os.path.join(PIL_D, NOM + '.png')).convert('RGBA')).astype(int); a8 = np.asarray(Image.open(os.path.join(PIL_D, NOM8 + '.png')).convert('RGBA')).astype(int)
    sc, m_ = S4.exterieur_poulets4(); cam2 = F6.Cam2(sc.cam); sh = a9.shape[:2]; L = []
    def aj(code, enonce, seuil, mesure, ok, statut='VÉRIFIÉE'): L.append(dict(code=code, enonce=enonce, seuil=seuil, mesure=mesure, ok=bool(ok), statut=statut))
    aj('H1', 'taille et alpha identiques à v8', '2048 x 1280 RGBA', f'{a9.shape[1]} x {a9.shape[0]}', a9.shape == a8.shape == (1280, 2048, 4))
    T = M['trappes']; m8 = json.load(open(os.path.join(PIL_D, '_meta', NOM8 + '.json')))
    # zones autorisées : cadres des trappes + poules des trappes + poules v8 retirées + portillons (bandes de clôture)
    Z = np.zeros(sh, bool)
    def rect(r, m=10): Z[max(0, int(r[1]) - m):int(r[3]) + m, max(0, int(r[0]) - m):int(r[2]) + m] = True
    for t in T: rect(t['rect'], 16)
    for p in M['poules_trappes']: x, y, w, h = p['bbox']; rect([x, y, x + w, y + h], 16)
    cle8 = lambda q: (q['u'], q['v'], q['espece'], q['pose'], q['mir'], q['taille']); k9 = {cle8(q) for q in M['poules']}
    retirees = [q for q in m8['poules'] if cle8(q) not in k9]
    for q in retirees: x, y, w, h = q['bbox']; rect([x, y, x + w, y + h], 16)
    for t in T:
        if t['lieu'] == 'pignon':
            pts = [cam2.p(54.8, t['s'] + dv, z) for dv in (-1.5, 1.5) for z in (0, 1.6)]; rect([min(p[0] for p in pts), min(p[1] for p in pts), max(p[0] for p in pts), max(p[1] for p in pts)], 14)
    dif = np.abs(a9 - a8).max(axis=2) > 6; hors = dif & ~Z
    aj('H2', "RIEN d'autre n'a changé : pixels différents (> 6/255) hors des cadres de trappes, des poules ajoutées / retirées et des portillons", '= 0', f"{int(hors.sum())} hors zones ; {int(dif.sum())} au total ({100 * dif.sum() / dif.size:.2f} %)", hors.sum() == 0)
    if hors.sum():
        lab_, n_ = ndi.label(ndi.binary_dilation(hors, iterations=6)); print('hors:', [(int(np.nonzero((lab_ == i) & hors)[1].min()), int(np.nonzero((lab_ == i) & hors)[0].min()), int(((lab_ == i) & hors).sum())) for i in range(1, n_ + 1)])
    h8 = m8; same = len(h8['humains']) == len(M['humains']) and all(a['u'] == b['u'] and a['v'] == b['v'] and a['nom'] == b['nom'] and a['pose'] == b['pose'] for a, b in zip(sorted(h8['humains'], key=lambda h: h['u'] + h['v']), sorted(M['humains'], key=lambda h: h['u'] + h['v'])))
    aj('H3', 'mêmes ouvriers, camion, palettes, rampe de quai que v8', 'identiques', f"{len(M['humains'])} ouvriers ; palettes {M['palettes_quai']} ; rampe de quai {M['rampe_rect_px']}", same and M['palettes_quai'] == h8['palettes_quai'] and M['rampe_rect_px'] == h8['rampe_rect_px'] and M['vehicules_poses'] == h8['vehicules_poses'])
    pig = [t for t in T if t['lieu'] == 'pignon']; cab = [t for t in T if t['lieu'] != 'pignon']
    aire = lambda pts: 0.5 * abs(sum(pts[i][0] * pts[(i + 1) % 4][1] - pts[(i + 1) % 4][0] * pts[i][1] for i in range(4)))
    ap = [aire(t['ouverture']) for t in pig]; ac = [aire(t['ouverture']) for t in cab]
    aj('H4', "TRAPPES D'ACCÈS : 3 trappes coulissantes avec rampe sur le pignon visible, 2 par cabane (3 cabanes), ouvertures lisibles", '3 sur le pignon ; 6 sur les cabanes ; embrasure du pignon >= 250 px², cabanes >= 90 px²', f"{len(pig)} sur le pignon (aire {min(ap):.0f} px²) ; {len(cab)} sur les cabanes (aire {min(ac):.0f} px²) ; cotes pignon {F9.TR_L} x {F9.TR_H} m, seuil {F9.TR_SILL}, rampe {F9.RAMPE_D} m",
       len(pig) == 3 and len(cab) == 6 and min(ap) >= 250 and min(ac) >= 90)
    bw = []
    for t in T:
        r = t['obj']; x0, y0, x1, y1 = [int(round(c)) for c in r]; z = a9[y0:y1 + 1, x0:x1 + 1]; z8 = a8[y0:y1 + 1, x0:x1 + 1]; bw.append((t['lieu'], int(bois(z).sum()), int(bois(z8).sum())))
    mg = min(b[1] - b[2] for b in bw if b[0] == 'pignon'); mc = min(b[1] - b[2] for b in bw if b[0] != 'pignon')
    aj('H5', 'RAMPES en bois bien visibles (pixels de bois ajoutés dans le cadre de chaque rampe, comparés à v8)', 'pignon >= 400 px de bois en plus par rampe ; cabanes >= 100 px', f"minimum pignon {mg} px ; minimum cabanes {mc} px ; détail (lieu, v9, v8) : {bw}", mg >= 400 and mc >= 100)
    pt = M['poules_trappes']; par = {}
    for p in pt: par.setdefault(p['trappe'], []).append(p['role'])
    gp = [k for k, t in enumerate(T) if t['lieu'] == 'pignon']
    ok_g = all({'embrasure', 'descend'} <= set(par.get(k, [])) and 'monte' in par.get(k, []) for k in gp)
    ok_c = all(len([r for r in par.get(k, []) if r in ('descend', 'monte')]) >= 1 for k in range(len(T)))
    aj('H6', 'poules qui empruntent les trappes : à l\'embrasure, sur la rampe (qui monte / qui descend) et au pied', 'chaque trappe du pignon : embrasure + monte + descend ; chaque cabane : >= 1 poule sur la rampe ; >= 25 poules en tout', f"{len(pt)} poules aux trappes ; rôles {sorted(set(p['role'] for p in pt))} ; pignon complet : {ok_g} ; toutes les rampes occupées : {ok_c}", ok_g and ok_c and len(pt) >= 25)
    aj('H7', 'clôture OUVERTE à chaque portillon (la lisse et les poteaux sont retirés devant chaque rampe du pignon, sinon les poules ne passeraient pas)', 'pixels de clôture retirés >= 80 par portillon', f"{M['lisse_px_retires']}", all(x >= 80 for x in M['lisse_px_retires']) and len(M['lisse_px_retires']) == 3)
    P = m_['parc']; par_ = [(u, v) for u in np.arange(0.8, 59.2, 0.25) for v in np.arange(0.8, 31.2, 0.25) if PL.zone_ok(P, u, v)]; aire_p = len(par_) * 0.0625
    pts = np.array([(q['u'], q['v']) for q in M['poules']]); r9 = L8.ce(pts, aire_p); p8 = np.array([(q['u'], q['v']) for q in m8['poules']]); r8 = L8.ce(p8, aire_p)
    aj('H8', 'les grappes de poules du parc de v8 sont conservées (indice de Clark-Evans < 0,80) et seules les poules gênées par une rampe sont retirées', 'Clark-Evans <= 0,80 ; >= 85 % des poules de v8 conservées', f'v8 : {r8:.2f} ({len(p8)} poules) ; v9 : {r9:.2f} ({len(pts)} poules, {len(retirees)} retirées = {100 * len(retirees) / len(p8):.0f} %)', r9 <= 0.80 and len(pts) >= 0.85 * len(p8))
    tot = len(pts) + len(pt)
    aj('H9', 'nombre total de poules (parc + trappes)', '100 à 200', f'{tot} ({len(pts)} dans le parc + {len(pt)} aux trappes ; v8 : {len(p8)})', 100 <= tot <= 200)
    hh = np.median([h['bbox'][3] for h in M['humains']]); hp = np.median([p['bbox'][3] for p in pt if p['role'] in ('pied',)])
    aj('H10', 'échelle réaliste des poules aux trappes (hauteur poule debout / ouvrier, réel ~ 0,25)', '0,15 à 0,32', f'{hp / hh:.2f}', 0.15 <= hp / hh <= 0.32)
    os.makedirs(os.path.join(PIL_D, '_apercus'), exist_ok=True); json.dump(dict(controles=L), open(os.path.join(PIL_D, '_apercus', 'regles_ferme_poulets_v9.json'), 'w'), indent=1, ensure_ascii=False, default=str)
    md = ['### Ferme de poulets, extérieur v9 (v8 + trappes d\'accès avec rampes, poules qui les empruntent) : contrôles automatiques', '', f'Fichier : `assets/phase2_hd_cloud/pilote/{NOM}.png` (2048 x 1280). H1-H10 + diff contre v8.', '', '| # | Règle | Seuil | Mesure | Verdict | Statut |', '|---|---|---|---|---|---|']
    for x in L: md.append(f"| {x['code']} | {x['enonce']} | {x['seuil']} | {x['mesure']} | {'OUI' if x['ok'] else 'NON'} | {x['statut']} |")
    open(os.path.join(PIL_D, '_apercus', 'regles_ferme_poulets_v9.md'), 'w').write('\n'.join(md) + '\n')
    for x in L: print('OK ' if x['ok'] else 'NON', x['code'], x['mesure'])
    return all(x['ok'] for x in L)


if __name__ == '__main__':
    print('TOUT OK' if main() else 'ECHEC')
