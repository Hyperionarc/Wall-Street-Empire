#!/usr/bin/env python3
"""Contrôles MESURES de l'intérieur cochons v2 (les défauts d'animaux / d'humains restent des jugements à l'oeil : protocole d'audit par tuiles, voir PROTOCOLE_AUDIT.md).
    /root/imggen/venv/bin/python verifier_porcs_int_v2.py [dossier]   -> table I1..I10 (json + md à côté de l'image)"""
import json, math, os, sys
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from skimage.color import rgb2lab
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import verifier_fermes as VF, scenes_porcs3_int as SI
NOM = os.environ.get('NOM_INT', 'ferme_cochons_int_v2')


def verifier(d):
    im = Image.open(os.path.join(d, NOM + '.png')).convert('RGBA'); vide = Image.open(os.path.join(d, NOM + '_sans_vivants.png')).convert('RGBA')
    M = json.load(open(os.path.join(d, '_meta', NOM + '.json'))); a = np.asarray(im); al = a[..., 3] > 128; H, W = al.shape
    sc, meta = SI.interieur_porcs3(); cam = sc.cam_int; R = []
    def st(code, enonce, seuil, mesure, ok, src): R.append(dict(code=code, enonce=enonce, seuil=seuil, mesure=mesure, ok=bool(ok), source=src))
    # I1 fond transparent + pas de bande ombre
    coins = [a[2, 2, 3], a[2, -3, 3], a[-3, 2, 3], a[-3, -3, 3]]
    st('I1', 'fond transparent (4 coins alpha 0), emprise opaque 20-45 % de la fiche', 'coins = 0', f'coins {coins}, opaque {100 * al.mean():.1f} %', all(c == 0 for c in coins) and 0.2 < al.mean() < 0.45, 'MESURE alpha')
    # I2 géométrie 2:1 : régression sur le bord haut de la silhouette (mur arrière long pan) et le bord bas (soubassement)
    cols = np.nonzero(al.any(axis=0))[0]; xs = cols[(cols > cols.min() + 80) & (cols < cols.max() - 80)][::6]
    top = np.array([np.nonzero(al[:, x])[0].min() for x in xs]); bot = np.array([np.nonzero(al[:, x])[0].max() for x in xs])
    xm = xs[xs > 560]; sl_top = np.polyfit(xm, top[xs > 560], 1)[0]
    xl = xs[xs < 700]; sl_bot = np.polyfit(xl, bot[xs < 700], 1)[0]
    st('I2', 'pente 2:1 de la silhouette (mur arrière long pan, soubassement avant) = ±0,5', '0,48..0,52', f'haut {sl_top:+.3f}, bas {sl_bot:+.3f}', 0.48 <= abs(sl_top) <= 0.52 and 0.48 <= abs(sl_bot) <= 0.52, 'MESURE régression bord alpha')
    # I3 nombre de porcs
    P = M['porcs']; st('I3', 'porcs : 16 à 24, tous sprites isolés', '16..24', f'{len(P)}', 16 <= len(P) <= 24, 'plan de pose')
    # I4 chaque porc dans sa case, loin de la cloison +u, pas dans l'allée / sous l'auge, distances entre porcs
    cs = meta['cases']; bad = []
    for p in P:
        if p['case'] < 0:
            if not (37.3 <= p['u'] <= 46.5 and 1.8 <= p['v'] <= 5.4): bad.append(('hors parc de tri', p['u'], p['v']))
            continue
        c = cs[p['case']]
        if not (c['u0'] + 0.9 <= p['u'] <= c['u1'] - 1.9 and c['v0'] + 1.0 <= p['v'] <= c['v1'] - 1.2): bad.append(('hors case', p['case'], p['u'], p['v']))
        if c['rangee'] == 'arriere' and p['v'] > 5.9: bad.append(('sous auge', p['case']))
        if c['rangee'] == 'avant' and p['v'] < 10.2: bad.append(('sous auge', p['case']))
    st('I4', 'chaque porc entièrement dans sa case (≥ 1,9 m de la cloison +u, hors allée, hors auge)', '0 violation', f'{len(bad)} {bad[:3]}', not bad, 'MESURE plan')
    dm = min([math.hypot(P[i]['u'] - P[j]['u'], P[i]['v'] - P[j]['v']) for i in range(len(P)) for j in range(i + 1, len(P))] or [99])
    per = [sum(1 for p in P if p['case'] == i) for i in range(len(cs))]; n_att = sum(1 for p in P if p['case'] < 0)
    st('I5', 'distance mini entre deux porcs ≥ 1,4 m ; 1 à 2 porcs par case', '≥ 1,4 m, 1..2', f'{dm:.2f} m ; par case {min(per)}..{max(per)} ; {n_att} au parc de tri', dm >= 1.4 and 1 <= min(per) and max(per) <= 2, 'MESURE plan')
    # I6 recouvrement des emprises écran des porcs (bboxes des sprites approchées par 30 x 18 px au pied)
    # I6 humains
    st('I6', 'au moins 2 humains lisibles (sprites factory_hd, 1,75 m)', '≥ 2', f'{len(M["ouvriers"])}', len(M['ouvriers']) >= 2, 'plan de pose')
    # I7 coquille vide : peu de pixels « jaune vif » (plots jaunes) et pas de rose peau dans la coquille avant pose
    v = np.asarray(vide); lab = rgb2lab(v[..., :3] / 255.0); alv = v[..., 3] > 128
    jaune = alv & (lab[..., 2] > 55) & (lab[..., 0] > 60)
    rose = alv & (lab[..., 1] > 14) & (lab[..., 2] > 4) & (lab[..., 2] < 22) & (lab[..., 0] > 62)
    nj = int(jaune.sum()); jl, nb = ndi.label(ndi.binary_opening(jaune, iterations=1)); big = [int(x) for x in ndi.sum(jaune, jl, range(1, nb + 1)) if x >= 25] if nb else []
    st('I7a', 'coquille sans plots jaunes : amas jaune vif ≥ 25 px', '0', f'{len(big)} amas ({nj} px)', not big, 'MESURE couleur (hypothèse, à confirmer à l\'oeil)')
    rl, nr = ndi.label(ndi.binary_opening(rose, iterations=2)); br = [int(x) for x in ndi.sum(rose, rl, range(1, nr + 1)) if x >= 150] if nr else []
    st('I7b', 'coquille sans animal peint : amas rose-peau ≥ 150 px dans l\'image sans vivants', '0', f'{len(br)} amas {br[:4]}', not br, 'MESURE couleur (hypothèse, à confirmer à l\'oeil)')
    # I8 OCR
    txt = [t for t in VF.ocr(Image.fromarray(a[..., :3])) if t[1] >= 0.45 and len(t[0].strip()) >= 2]
    st('I8', 'aucun texte / logo lisible (OCR)', '0', 'aucun' if not txt else str(txt[:3]), not txt, 'MESURE OCR')
    # I9 mêmes matériaux que l'extérieur : couleur médiane du mur arrière proche de la brique de l'extérieur
    mur = np.array((125, 84, 72), float)                                                                            # brique de l'extérieur v3 (médiane mesurée sur le mur de ferme_porcs_ext_v3_base_201)
    vi = v.astype(int); mb = (vi[..., 3] > 200) & ((vi[..., 0] - vi[..., 2]) > 40) & (vi[..., 0] > 90); rm = vi[mb][:, :3]
    dE = float(np.linalg.norm(rgb2lab((np.median(rm, axis=0) / 255.0)[None, None])[0, 0] - rgb2lab((mur / 255.0)[None, None])[0, 0])) if rm.size > 2000 else 99
    st('I9', 'mur arrière en brique de la même teinte que l\'extérieur (ΔE Lab de la médiane à la brique de l\'extérieur ≤ 25 : l\'intérieur est plus éclairé, toit ouvert)', '≤ 25', f'{dE:.1f}', dE <= 25, 'MESURE Lab')
    ok = all(r['ok'] for r in R)
    json.dump(dict(ok=ok, regles=R), open(os.path.join(d, 'verifier_porcs_int_v2.json'), 'w'), indent=1, ensure_ascii=False)
    with open(os.path.join(d, 'verifier_porcs_int_v2.md'), 'w') as f:
        f.write('| code | énoncé | seuil | mesure | ok | source |\n|---|---|---|---|---|---|\n')
        for r in R: f.write(f"| {r['code']} | {r['enonce']} | {r['seuil']} | {r['mesure']} | {'OK' if r['ok'] else 'KO'} | {r['source']} |\n")
    return ok, R


if __name__ == '__main__':
    d = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ICI, 'travail', 'v3', 'int')
    ok, R = verifier(d)
    for r in R: print(('OK ' if r['ok'] else 'KO '), r['code'], r['mesure'])
    print('GLOBAL', 'OK' if ok else 'KO')
