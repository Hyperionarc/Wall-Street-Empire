#!/usr/bin/env python3
"""Livraison de l'extérieur poulets v7 : rendu, copie dans assets/phase2_hd_cloud/pilote/ferme_poulets_ext_v7.png (+ _meta), contrôles E1-E9 (toit identique à v6, ouvriers, quai, groupes de poules...), tableau md/json.
    /root/imggen/venv/bin/python ferme_poulets7_livrer.py"""
import json, math, os, shutil, sys
import numpy as np
from PIL import Image
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import fermes_post as FP, scenes_poulets2 as S2, scenes_poulets4 as S4, ferme_poulets6 as F6, ferme_poulets7 as F7, poules_lib as PL
NOM = 'ferme_poulets_ext_v7'; PIL_D = FP.PIL_D


def main():
    out = os.path.join(FP.T, 'cand', 'poulets_v7'); im, M = F7.construire(out)
    os.makedirs(os.path.join(PIL_D, '_meta'), exist_ok=True); shutil.copy(os.path.join(out, NOM + '.png'), os.path.join(PIL_D, NOM + '.png')); shutil.copy(os.path.join(out, '_meta', NOM + '.json'), os.path.join(PIL_D, '_meta', NOM + '.json'))
    a7 = np.asarray(Image.open(os.path.join(PIL_D, NOM + '.png')).convert('RGBA')).astype(int); a6 = np.asarray(Image.open(os.path.join(PIL_D, 'ferme_poulets_ext_v6.png')).convert('RGBA')).astype(int)
    sc, m_ = S4.exterieur_poulets4(); cam2 = F6.Cam2(sc.cam); L = []
    def aj(code, enonce, seuil, mesure, ok, statut='VÉRIFIÉE'): L.append(dict(code=code, enonce=enonce, seuil=seuil, mesure=mesure, ok=bool(ok), statut=statut))
    aj('E1', 'taille', '2048 x 1280 RGBA', f'{a7.shape[1]} x {a7.shape[0]}', a7.shape == (1280, 2048, 4))
    bat = S2.masque_occulteurs(cam2, [o for o in m_['occulteurs'] if o['nom'] == 'batiment'], marge=0); roof = bat & (a6[..., 2] > 0.9 * a6[..., 1]); roof[900:1100, 880:1150] = False; d = (np.abs(a7 - a6).max(axis=2) > 6) & roof
    aj('E2', 'toit intact (pixels bleu-gris du toit identiques à v6, hors la fenêtre du quai x 880-1150 y 900-1100 où se posent camion, ouvrier et palettes)', '< 0,5 % des pixels du toit changés', f'{100 * d.sum() / max(1, roof.sum()):.3f} % ({int(d.sum())} / {int(roof.sum())})', d.sum() / max(1, roof.sum()) < 0.005)
    H = M['humains']; roles = [h['role'] for h in H]
    aj('E3', 'au moins 3 humains actifs, chacun avec un verbe d\'action et un accessoire ou un objet de travail', '>= 3 (quai, parc, silo)', f'{len(H)} : ' + ' ; '.join(f"{h['nom']}/{h['pose']} {h['role']}" for h in H), len(H) >= 3 and all(h['pose'] != 'debout' for h in H), 'VÉRIFIÉE (liste) ; verbe = [OEIL]')
    P = m_['parc']; ok_pied = []
    for h in H:
        u, v, z = h['u'], h['v'], h['z']; dans_quai = (40 <= u <= 52 and 46 <= v <= 49.5 and abs(z - 1.3) < 1e-6); dans_parc = PL.zone_ok(P, u, v) and z == 0; pres_silo = (4 < u < 14 and 46 < v < 56 and z == 0)
        ok_pied.append(dans_quai or dans_parc or pres_silo)
    aj('E4', 'pieds sur un sol plan sans clôture (quai à z = 1,3 / parc / pied du silo) ; ombre de contact posée', 'tous OK', f'{sum(ok_pied)} / {len(H)} dans une zone de sol valide', all(ok_pied), 'VÉRIFIÉE (position) ; lévitation = [OEIL] crops x10')
    vc = [x for x in M['vehicules_poses'] if x['nom'] == 'camion_betail'][0]; arriere = vc['v'] - 4.5; ecart = 49.5 - arriere
    aj('E5', 'camion collé au quai (arrière du camion à moins de 0,6 m de la face du quai v = 49,5, centré sur la porte)', '|écart| <= 0,6 m ; u dans la porte 43,4-48,6', f'arrière à v = {arriere:.1f} (écart {ecart:+.1f} m) ; u = {vc["u"]}', abs(ecart) <= 0.6 and 43.4 <= vc['u'] <= 48.6)
    x0, y0, x1, y1 = 1005, 1030, 1060, 1070; nb = lambda a: int(((a[y0:y1, x0:x1, :3].mean(axis=2) < 70) & (a[y0:y1, x0:x1, 3] > 200)).sum())
    aj('E6', 'objet noir de la rampe effacé (pixels très sombres dans la zone ; témoin v6)', 'v7 < 10 % de v6', f'v6 : {nb(a6)} px sombres ; v7 : {nb(a7)}', nb(a7) < 0.10 * max(1, nb(a6)))
    po = M['poules']; pts = np.array([(p['u'], p['v']) for p in po]); cent = [(c[0], c[1]) for c in m_['feed']] + [(c[0], c[1]) for c in m_.get('augets', [])] + [(c[0], c[1]) for c in m_['drink']] + [(u + 3.4, v) for (u, v, th) in m_['arks'] if v < 31]
    cx = np.array([c[0] for c in cent]); cy = np.array([c[1] for c in cent])
    def densite(pts_):
        gu, gv = np.meshgrid(np.arange(0.8, 59.2, 0.5), np.arange(0.8, 31.2, 0.5)); cells = np.array([(u, v) for u, v in zip(gu.ravel(), gv.ravel()) if PL.zone_ok(m_['parc'], u, v)])
        near = np.min(np.hypot(cells[:, None, 0] - cx[None], cells[:, None, 1] - cy[None]), axis=1) < 3.0; dn = np.min(np.hypot(pts_[:, None, 0] - cx[None], pts_[:, None, 1] - cy[None]), axis=1) < 3.0
        return float((dn.sum() / (near.sum() * 0.25)) / ((~dn).sum() / ((~near).sum() * 0.25))), float(dn.mean())
    r7, p7 = densite(pts); m6 = json.load(open(os.path.join(PIL_D, '_meta', 'ferme_poulets_ext_v6.json'))); r6, p6 = densite(np.array([(p['u'], p['v']) for p in m6['poules']]))
    aj('E7', 'poules en GROUPES : rapport de densité (poules par m2) à moins de 3 m d\'une mangeoire / d\'un abreuvoir / de l\'ombre d\'un abri ÷ densité ailleurs ; témoin v6 (confetti uniforme : les poules évitaient les mangeoires)', 'v7 >= 1,8 ; v6 < 1', f'v7 : {r7:.2f} ({100 * p7:.0f} % des poules près des points d\'intérêt) ; v6 : {r6:.2f} ({100 * p6:.0f} %)', r7 >= 1.8 and r6 < 1.0)
    aj('E8', 'assez de poules (centaines), taille réaliste', '>= 250 ; E <= 1,5', f"{len(po)} poules, E = {M['E_poule']}", len(po) >= 250 and M['E_poule'] <= 1.5)
    par = [p for p in po if p['type'] == 'feed']; aj('E9', 'poules qui picorent près des mangeoires (pose 2 = tête baissée)', '>= 30 poules en pose 2', f"{sum(1 for p in po if p['pose'] == 2)} poses 2, dont {sum(1 for p in par if p['pose'] == 2)} près des mangeoires", sum(1 for p in po if p['pose'] == 2) >= 30)
    os.makedirs(os.path.join(PIL_D, '_apercus'), exist_ok=True); json.dump(dict(controles=L), open(os.path.join(PIL_D, '_apercus', 'regles_ferme_poulets_v7.json'), 'w'), indent=1, ensure_ascii=False, default=str)
    md = ['### Ferme de poulets, extérieur v7 : contrôles automatiques', '', f'Fichier : `assets/phase2_hd_cloud/pilote/{NOM}.png` (2048 x 1280, v6 + ouvriers, quai, groupes de poules).', '', '| # | Règle | Seuil | Mesure | Verdict | Statut |', '|---|---|---|---|---|---|']
    for x in L: md.append(f"| {x['code']} | {x['enonce']} | {x['seuil']} | {x['mesure']} | {'OUI' if x['ok'] else 'NON'} | {x['statut']} |")
    open(os.path.join(PIL_D, '_apercus', 'regles_ferme_poulets_v7.md'), 'w').write('\n'.join(md) + '\n')
    for x in L: print('OK ' if x['ok'] else 'NON', x['code'], x['mesure'])
    return all(x['ok'] for x in L)


if __name__ == '__main__':
    print('TOUT OK' if main() else 'ECHEC')
