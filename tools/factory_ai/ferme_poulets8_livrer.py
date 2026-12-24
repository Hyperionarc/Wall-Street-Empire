#!/usr/bin/env python3
"""Livraison de l'extérieur poulets v8 (v7 + vraies grappes de poules + rampe de quai nette) : rendu, copie dans assets/phase2_hd_cloud/pilote/ferme_poulets_ext_v8.png (+ _meta), contrôles G1-G10, diff contre v7, tableau md/json.
    /root/imggen/venv/bin/python ferme_poulets8_livrer.py"""
import json, math, os, shutil, sys
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
from scipy.cluster.hierarchy import fcluster, linkage
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import fermes_post as FP, scenes_poulets4 as S4, ferme_poulets6 as F6, ferme_poulets8 as F8, poules_lib as PL
NOM = 'ferme_poulets_ext_v8'; NOM7 = 'ferme_poulets_ext_v7'; PIL_D = FP.PIL_D


def ce(pts, aire):
    """Indice de Clark-Evans : distance moyenne au plus proche voisin / valeur attendue pour un semis aléatoire (1 = hasard, < 1 = grappes, > 1 = grille régulière)."""
    d = np.hypot(pts[:, None, 0] - pts[None, :, 0], pts[:, None, 1] - pts[None, :, 1]); np.fill_diagonal(d, 1e9); return float(d.min(axis=1).mean() / (0.5 / math.sqrt(len(pts) / aire)))


def grappes(pts, r=1.2):
    Z = linkage(pts, 'single'); lab = fcluster(Z, r, 'distance'); n = np.bincount(lab)[1:]; return sorted([int(x) for x in n if x >= 4], reverse=True)


def main():
    out = os.path.join(FP.T, 'cand', 'poulets_v8'); im, M = F8.construire(out)
    shutil.copy(os.path.join(out, NOM + '.png'), os.path.join(PIL_D, NOM + '.png')); shutil.copy(os.path.join(out, '_meta', NOM + '.json'), os.path.join(PIL_D, '_meta', NOM + '.json'))
    a8 = np.asarray(Image.open(os.path.join(PIL_D, NOM + '.png')).convert('RGBA')).astype(int); a7 = np.asarray(Image.open(os.path.join(PIL_D, NOM7 + '.png')).convert('RGBA')).astype(int)
    sc, m_ = S4.exterieur_poulets4(); cam2 = F6.Cam2(sc.cam); L = []; sh = a8.shape[:2]
    def aj(code, enonce, seuil, mesure, ok, statut='VÉRIFIÉE'): L.append(dict(code=code, enonce=enonce, seuil=seuil, mesure=mesure, ok=bool(ok), statut=statut))
    aj('G1', 'taille et alpha identiques à v7', '2048 x 1280 RGBA', f'{a8.shape[1]} x {a8.shape[0]}', a8.shape == a7.shape == (1280, 2048, 4))
    P = m_['parc']; pm = Image.new('L', (sh[1], sh[0]), 0); ImageDraw.Draw(pm).polygon([cam2.p(u, v, z) for (u, v) in P for z in (0,)], fill=255); pm = np.asarray(pm) > 0
    pm = ndi.binary_dilation(pm, iterations=40); pm |= ndi.binary_dilation(np.asarray(Image.new('L', (sh[1], sh[0]), 0)) > 0)                       # parc + marge : poules debout dépassent vers le haut
    x0, y0, x1, y1 = M['rampe_rect_px']; rz = np.zeros(sh, bool); rz[y0 - 14:y1 + 18, x0 - 14:x1 + 18] = True
    dif = np.abs(a8 - a7).max(axis=2) > 6; hors = dif & ~pm & ~rz
    aj('G2', 'RIEN d\'autre n\'a changé : pixels différents (> 6/255) hors du parc (poules) et du cadre de la rampe', '= 0', f'{int(hors.sum())} hors zones ; {int(dif.sum())} au total ({100 * dif.sum() / dif.size:.2f} %)', hors.sum() == 0)
    h7 = json.load(open(os.path.join(PIL_D, '_meta', NOM7 + '.json'))); same = all(a['u'] == b['u'] and a['v'] == b['v'] and a['nom'] == b['nom'] and a['pose'] == b['pose'] for a, b in zip(sorted(h7['humains'], key=lambda h: h['u'] + h['v']), sorted(M['humains'], key=lambda h: h['u'] + h['v']))) and len(h7['humains']) == len(M['humains'])
    aj('G3', 'mêmes ouvriers, camion, palettes que v7', 'identiques', f"{len(M['humains'])} ouvriers ; camion v = {[x['v'] for x in M['vehicules_poses'] if x['nom'] == 'camion_betail']} ; palettes {M['palettes_quai']}", same and M['palettes_quai'] == h7['palettes_quai'])
    # rampe : arêtes franches, opaque
    def contraste(a, pts, dec=3):
        s = []
        for (x, y) in pts:
            x = int(x); y = int(y); inn = a[y - dec:y - 1, x - 1:x + 2, :3].mean(); out_ = a[y + 1:y + dec, x - 1:x + 2, :3].mean(); s.append(abs(inn - out_))
        return float(np.mean(s))
    p = cam2.p; seg = []
    for t in np.linspace(0.12, 0.88, 14): seg.append(p(52 + 3.4 * t, 49.5, 1.3 * (1 - t)))                                                         # arête haute du flanc (flanc sombre / dessus clair)
    seg2 = [p(52 + 3.4 * t, 49.5, 0) for t in np.linspace(0.12, 0.88, 14)]                                                                       # arête basse (flanc / gravier)
    c8 = contraste(a8, seg, 3); c7 = contraste(a7, seg, 3)
    zone8 = a8[y0:y1, x0:x1, :3].mean(axis=2); lap8 = ndi.laplace(zone8); zone7 = a7[y0:y1, x0:x1, :3].mean(axis=2); lap7 = ndi.laplace(zone7)
    ramp_px = np.asarray(Image.new('L', (sh[1], sh[0]), 0)).astype(bool)
    aj('G4', 'RAMPE du quai nette : contraste de l\'arête flanc / dessus de la rampe, netteté (variance du laplacien) du cadre, témoin v7 flou', 'contraste v8 >= 20 niveaux et >= 2 x v7 ; netteté v8 >= 2 x v7', f'contraste v7 {c7:.1f} -> v8 {c8:.1f} ; netteté v7 {lap7.var():.1f} -> v8 {lap8.var():.1f}', c8 >= 20 and c8 >= 2 * c7 and lap8.var() >= 2 * lap7.var())
    po = M['poules']; pts = np.array([(q['u'], q['v']) for q in po]); par = [(u, v) for u in np.arange(0.8, 59.2, 0.25) for v in np.arange(0.8, 31.2, 0.25) if PL.zone_ok(P, u, v)]; aire = len(par) * 0.0625
    m6 = json.load(open(os.path.join(PIL_D, '_meta', NOM7 + '.json'))); p7 = np.array([(q['u'], q['v']) for q in m6['poules']])
    r8, r7 = ce(pts, aire), ce(p7, aire)
    aj('G5', 'poules en GRAPPES (indice de Clark-Evans : 1 = semis au hasard, < 1 = grappes ; v7 = confetti)', 'v8 <= 0,80 ; v7 (témoin) >= 0,95', f'v7 : {r7:.2f} ; v8 : {r8:.2f}', r8 <= 0.80 and r7 >= 0.95)
    g8 = grappes(pts); g7 = grappes(p7)
    aj('G6', 'grappes de 4 poules et plus (poules à moins de 1,2 m l\'une de l\'autre en chaîne) : nombre et tailles variées', '>= 10 grappes, tailles de 4 à >= 9 poules ; au moins 4 tailles différentes', f'v7 : {len(g7)} grappes {g7[:8]} ; v8 : {len(g8)} grappes {g8[:12]} ({len(set(g8))} tailles différentes)', len(g8) >= 10 and max(g8) >= 9 and len(set(g8)) >= 4)
    cell = 4.0; cu = np.arange(0.8, 59.2, cell); cv = np.arange(0.8, 31.2, cell); vides = tot = 0; vides7 = 0
    for u in cu:
        for v in cv:
            if not PL.zone_ok(P, u + cell / 2, v + cell / 2): continue
            tot += 1; dans = lambda pp: ((pp[:, 0] >= u) & (pp[:, 0] < u + cell) & (pp[:, 1] >= v) & (pp[:, 1] < v + cell)).sum(); vides += dans(pts) == 0; vides7 += dans(p7) == 0
    aj('G7', 'ZONES VIDES entre les groupes : part des carrés de 4 m x 4 m du parc sans aucune poule', 'v8 >= 30 % et >= 2 x v7 (témoin)', f'v7 : {100 * vides7 / tot:.0f} % ; v8 : {100 * vides / tot:.0f} % ({vides} / {tot} carrés)', vides / tot >= 0.30 and vides / tot >= 2 * vides7 / tot)
    cent = M['points_interet']; pi = [tuple(c) for c in cent['mangeoires']] + [tuple(c) for c in cent['abreuvoirs']] + [(a[0] + 3.0, a[1] + 0.3) for a in cent['abris'] if a[1] < 31] + [tuple(c) for c in M['zones_ombre']] + [(h[2][0] + 0.5, h[2][1] + 0.3) for h in __import__('ferme_poulets7').HUMAINS if h[1] == 'marche']
    near = np.array([min(math.hypot(q['u'] - c[0], q['v'] - c[1]) for c in pi) < 3.2 for q in po]); iso = [q for q in po if q['type'] == 'isolee']
    aj('G8', 'poules rassemblées autour des mangeoires, abreuvoirs, abris et zones d\'ombre ; quelques solitaires qui picorent', '>= 80 % à moins de 3,2 m d\'un point d\'intérêt ; 8 à 20 solitaires', f'{100 * near.mean():.0f} % près des points ; {len(iso)} solitaires ; {sum(1 for q in po if q["type"] == "ombre")} poules à l\'ombre', near.mean() >= 0.80 and 8 <= len(iso) <= 20)
    tail = sorted(set(q['taille'] for q in po)); esp = sorted(set(q['espece'] for q in po)); mir = sum(1 for q in po if q['mir'])
    hh = np.median([h['bbox'][3] for h in M['humains']]); hp = np.median([q['bbox'][3] for q in po if q['pose'] == 1 and q['taille'] == 1.0]) if any(q['pose'] == 1 and q['taille'] == 1.0 for q in po) else 0
    aj('G9', 'tailles et orientations variées ; échelle poule / ouvrier réaliste (réel ~ 0,25)', '3 tailles ; 3 espèces ; 35-65 % retournées ; rapport hauteur poule debout / ouvrier entre 0,15 et 0,32', f'tailles {tail} ; espèces {esp} ; {100 * mir / len(po):.0f} % retournées ; rapport {hp / hh:.2f}', len(tail) == 3 and len(esp) == 3 and 0.35 <= mir / len(po) <= 0.65 and 0.15 <= hp / hh <= 0.32)
    aj('G10', 'nombre de poules du parc', '100 à 200', f'{len(po)} poules (v7 : {len(p7)})', 100 <= len(po) <= 200)
    os.makedirs(os.path.join(PIL_D, '_apercus'), exist_ok=True); json.dump(dict(controles=L), open(os.path.join(PIL_D, '_apercus', 'regles_ferme_poulets_v8.json'), 'w'), indent=1, ensure_ascii=False, default=str)
    md = ['### Ferme de poulets, extérieur v8 (v7 + grappes de poules + rampe nette) : contrôles automatiques', '', f'Fichier : `assets/phase2_hd_cloud/pilote/{NOM}.png` (2048 x 1280). G1-G10 + diff contre v7.', '', '| # | Règle | Seuil | Mesure | Verdict | Statut |', '|---|---|---|---|---|---|']
    for x in L: md.append(f"| {x['code']} | {x['enonce']} | {x['seuil']} | {x['mesure']} | {'OUI' if x['ok'] else 'NON'} | {x['statut']} |")
    open(os.path.join(PIL_D, '_apercus', 'regles_ferme_poulets_v8.md'), 'w').write('\n'.join(md) + '\n')
    for x in L: print('OK ' if x['ok'] else 'NON', x['code'], x['mesure'])
    return all(x['ok'] for x in L)


if __name__ == '__main__':
    print('TOUT OK' if main() else 'ECHEC')
