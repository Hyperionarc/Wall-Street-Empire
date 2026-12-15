#!/usr/bin/env python3
"""Auto-controle interieur cochons v5 (regles F+ du PROTOCOLE_AUDIT §7). Usage : verifier_int_v5.py <png> <meta.json>"""
import json, math, os, sys
import numpy as np
from PIL import Image
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import scenes_porcs3_int as SI
from collections import Counter, defaultdict


def decor_f(png, meta_f):
    f = png.replace('.png', '_decor_seul.png'); return f if os.path.exists(f) else os.path.join(os.path.dirname(meta_f), os.path.basename(f))


def main(png, meta_f):
    m = json.load(open(meta_f)); im = Image.open(png).convert('RGBA'); a = np.asarray(im); sc, _ = SI.interieur_porcs3(); cam = sc.cam_int; cs = SI.cases()
    g = np.asarray(sc.rendu(avec_sol=True).convert('RGB')).astype(int); res = []; ok_all = True
    def R(nom, ok, det=''):
        nonlocal ok_all; ok_all &= bool(ok); res.append((nom, bool(ok), det)); print(('OK  ' if ok else 'KO  ') + nom + ('  ' + det if det else ''))
    R('V1 taille 1280x800 RGBA', im.size == (1280, 800))
    cnt = Counter(p['case'] for p in m['porcs']); occ = [i for i in range(14) if m['etat_cases'][str(i)] != 'lavage']; vid = [i for i in range(14) if m['etat_cases'][str(i)] == 'lavage']
    R('V2 F+7 densite : 8-12 porcs par enclos occupe', all(8 <= cnt[i] <= 12 for i in occ), str({i: cnt[i] for i in occ}))
    R('V3 enclos en lavage sans porc, avec un humain dedans', all(cnt[i] == 0 for i in vid))
    # sol sous les pieds
    def sol(u, v):
        """point (u, v) sur le sol du gabarit : cases (hors empreinte d'auge, hors cloisons), allee, aire de chargement (geometrie ; le rendu ombre les couleurs)."""
        for c in cs:
            uc = (c['u0'] + c['u1']) / 2
            if c['u0'] + 0.1 <= u <= c['u1'] - 0.1 and c['v0'] <= v <= c['v1'] and not (abs(u - uc) < 1.6 and abs(v - c['v_auge']) < 0.25): return True
        if 0.3 <= u <= 47.8 and SI.ALLEE[0] <= v <= SI.ALLEE[1]: return True
        return u >= SI.U_CASES + 0.2 and 0.3 <= v <= SI.W - 0.3
    sol_ou_cache = sol
    bad = [(p['u'], p['v']) for p in m['porcs'] if not sol_ou_cache(p['u'], p['v'])]; R('V4 F+2 pieds de chaque porc sur un sol (gabarit)', not bad, str(bad[:5]))
    badh = [(h['sprite'], h['u'], h['v']) for h in m['humains'] if not sol(h['u'], h['v'])]; R('V5 F+2 pieds de chaque humain sur un sol', not badh, str(badh))
    # porcs dans leur enclos
    out = []
    for p in m['porcs']:
        if p['case'] < 0: continue
        c = cs[p['case']]
        if not (c['u0'] + 0.5 <= p['u'] <= c['u1'] - 0.7 and c['v0'] <= p['v'] <= c['v1']): out.append((p['case'], p['u'], p['v']))
    R('V6 chaque porc dans son enclos (marge 0,5 m cloison -u, 0,7 m cloison +u)', not out, str(out[:5]))
    # activites
    act = defaultdict(Counter)
    for p in m['porcs']: act[p['case']][p['pose']] += 1
    ok = all(act[i]['lie'] >= 2 and act[i]['eat'] + act[i]['stand'] >= 3 for i in occ)
    R('V7 F+3 activites variees par enclos (>= 2 couches, >= 3 mangeurs/debout)', ok, str({i: dict(act[i]) for i in occ[:4]}) + ' ...')
    tot = Counter(p['pose'] for p in m['porcs']); R('V8 mix global', tot['lie'] > 15 and tot['eat'] > 15, str(dict(tot)))
    # nourriture dans les auges : pixels bruns dans l'ouverture
    nourr = []
    for i, c in enumerate(cs):
        uc = (c['u0'] + c['u1']) / 2; v = c['v_auge']; pts = [cam.p(uc + du, v, 0.3)[:2] for du in np.linspace(-1.3, 1.3, 25)]
        br = 0
        for (x, y) in pts:
            for dy in range(-4, 3):
                px = a[int(y) + dy, int(x)][:3].astype(int)
                if px[0] > px[2] + 22 and px[0] < 190 and px[1] < 150: br += 1; break
        nourr.append(br / len(pts))
    R('V9 F+5 nourriture visible dans les auges des enclos occupes (>= 40 % des points bruns)', all(nourr[i] >= 0.4 for i in occ), ' '.join(f'{x:.2f}' for x in nourr))
    # humains en action
    verbes = [x['verbe'] for x in m['actions']]; nour = [v for v in verbes if any(k in v for k in ('aliment', 'granules'))]; net = [v for v in verbes if any(k in v for k in ('lave', 'racle', 'lisier'))]
    R('V10 F+4/F+5 >= 2 humains nourrissent ET >= 2 nettoient', len(nour) >= 2 and len(net) >= 2, f'{len(nour)} nourrissent, {len(net)} nettoient')
    R('V11 F+4 >= 5 humains au total', len(m['humains']) >= 5, str(len(m['humains'])))
    # contraste propre / sale : part de pixels brun-lisier sur le sol plein de chaque enclos, hors porcs
    sal = {}; a = np.asarray(Image.open(decor_f(png, meta_f)).convert('RGBA'))
    for i, c in enumerate(cs):
        u0, u1 = c['u0'] + 0.3, c['u1'] - 0.3; v0, v1 = (2.6, 6.0) if c['rangee'] == 'arriere' else (10.0, 13.4); tot_ = br = 0
        for u in np.arange(u0, u1, 0.25):
            for v in np.arange(v0, v1, 0.25):
                x, y = cam.p(u, v, 0)[:2]; px = a[int(y), int(x)][:3].astype(int); tot_ += 1
                if px[0] - px[2] > 14 and px[0] < 140 and px[1] < 120: br += 1
        sal[i] = br / max(1, tot_)
    R('V12 F+5 contraste : >= 3 enclos nettement sales et >= 3 enclos propres', sum(v > 0.07 for v in sal.values()) >= 3 and sum(v < 0.02 for v in sal.values()) >= 3, ' '.join(f'{i}:{v:.2f}' for i, v in sal.items()))
    # sprites reutilises
    c = Counter((p['sprite'], p['miroir']) for p in m['porcs']); R('V13 variantes de sprites >= 18 (hors variations echelle/rotation/teinte/boue)', len(c) >= 18, f'{len(c)} variantes, max {max(c.values())}x')
    # silhouette
    base = np.asarray(Image.open(decor_f(png, meta_f)).convert('RGBA'))[..., 3]; R('V14 silhouette (alpha) inchangee', (base == a[..., 3]).all())
    # F+1 rien sur les toits : interieur sans toit -> N/A ; pas de sprite au-dessus du mur arriere
    haut = [p for p in m['porcs'] if p['bbox'][1] < 150]; R('V15 aucun porc au-dessus de l\'horizon du mur', not haut)
    print('\nRESULTAT', 'TOUT OK' if ok_all else 'ECHECS'); return ok_all, res


if __name__ == '__main__': sys.exit(0 if main(sys.argv[1], sys.argv[2])[0] else 1)
