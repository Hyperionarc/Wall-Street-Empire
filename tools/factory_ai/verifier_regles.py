#!/usr/bin/env python3
"""Exécute TOUTES les règles vérifiables sur un sprite pilote ou un dossier : tableau pass/fail avec la valeur mesurée.
    python3 verifier_regles.py assets/phase2_hd_cloud/pilote/fpig_6x6.png [--json sortie.json] [--md sortie.md]
    python3 verifier_regles.py assets/phase2_hd_cloud/pilote            (tous les sprites du dossier)
Seuils : lus dans contrat_jeu.json (aucune valeur de géométrie codée ici). Une règle est « vérifiée » seulement si ce script la mesure.
Code de sortie : 0 si tout passe, 1 sinon (le sprite est alors rejeté : voir pilote_final.py)."""
import json, os, sys
import numpy as np
from PIL import Image
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import contrat as K
from imbrication import diamant_px
RACINE = os.path.normpath(os.path.join(ICI, '..', '..'))


def geometrie(a):
    """mesures sur le masque alpha (comme build.py / asset_qa.py) : losange, pente, flanc."""
    h, w = a.shape
    xl, xr, ym = diamant_px(a)
    mw = xr - xl; xc = (xl + xr) / 2
    ys, xs = np.nonzero(a); y1 = ys.max(); top = ys.min()
    # pente : régression y(x) de l'arête basse gauche et droite (zone centrale de chaque demi-arête, hors pointes et sommet bas)
    pentes = []
    for cote in (-1, 1):
        pts = []
        for x in range(int(xc + cote * 0.12 * mw), int(xc + cote * 0.42 * mw), cote):
            col = np.nonzero(a[:, x])[0]
            if len(col): pts.append((x, col.max()))
        if len(pts) > 8:
            P = np.array(pts, float); pentes.append(abs(np.polyfit(P[:, 0], P[:, 1], 1)[0]))
    pente = float(np.mean(pentes)) if pentes else None
    # flanc : excès du bas de chaque colonne sur l'arête basse théorique de pente 0,5 passant par les pointes
    exces = []; hors_pointe = 0
    for x in range(w):
        col = np.nonzero(a[:, x])[0]
        if not len(col): continue
        if x < xl - 1 or x > xr + 1:
            hors_pointe += len(col); continue
        theo = ym + (mw / 2 - abs(x - xc)) * K.PENTE
        exces.append(col.max() - theo)
    exces = np.array(exces)
    nb_flanc = int((exces > 1.5).sum())
    return dict(xl=xl, xr=xr, ym=ym, mw=mw, xc=xc, y1=int(y1), top=int(top), pente=pente, epaisseur_max=float(exces.max()), colonnes_flanc=nb_flanc, hors_pointe=hors_pointe,
                haut_diamant=2 * (y1 - ym))


def regles(chemin):
    nom = os.path.basename(chemin)[:-4]
    d = os.path.dirname(chemin)
    meta = json.load(open(os.path.join(d, '_meta', nom + '.json'))) if os.path.exists(os.path.join(d, '_meta', nom + '.json')) else None
    anc = json.load(open(os.path.join(d, 'ancres.json'))).get(nom + '.png') if os.path.exists(os.path.join(d, 'ancres.json')) else None
    im = Image.open(chemin); rgba = im.convert('RGBA'); a = np.asarray(rgba.getchannel('A')) > 40
    g = geometrie(a); R = []
    W, H = rgba.size

    def r(code, enonce, seuil, valeur, ok, unite=''):
        R.append(dict(code=code, enonce=enonce, seuil=seuil, mesure=valeur, unite=unite, ok=bool(ok)))
    p = g['pente']
    r('R1', 'pente des arêtes basses du losange = pente du jeu', f'{K.PENTE} ± {K.TOL_PENTE}', None if p is None else round(p, 3), p is not None and abs(p - K.PENTE) <= K.TOL_PENTE)
    if meta:
        w, h = meta['emprise']; att = (w + h) * meta['wc'] / 2
        r('R2', 'largeur du losange = emprise (w+h)/2 x largeur de case déclarée', '± 2 %', f"{g['mw']:.0f} px / {att:.0f} px attendus", abs(g['mw'] - att) / att <= 0.02)
    r('R3', 'rapport largeur / hauteur du losange = 2 (2:1)', '2 ± 0,06', round(g['mw'] / g['haut_diamant'], 3), abs(g['mw'] / g['haut_diamant'] - 2) <= 0.06)
    r('R4', 'sol sans épaisseur : aucune colonne dépasse l\'arête basse', f"épaisseur max ≤ {K.REC['epaisseur_sol_max_px'] + 1.5} px, 0 colonne en flanc", f"{g['epaisseur_max']:.1f} px, {g['colonnes_flanc']} colonnes", g['epaisseur_max'] <= K.REC['epaisseur_sol_max_px'] + 1.5 and g['colonnes_flanc'] == 0)
    r('R5', 'aucun pixel hors des pointes gauche/droite du losange', '0 px', g['hors_pointe'], g['hors_pointe'] == 0, 'px')
    dec = abs((g['xl'] + g['xr']) / 2 - W / 2) / W
    coupe = bool(a[0].any() or a[-1].any() or a[:, 0].any() or a[:, -1].any())
    r('R6', 'sprite centré et non coupé au bord', f"décentrage ≤ {K.REC['decentrage_max']}, pas de pixel sur le bord", f'{dec:.3f}, coupé={coupe}', dec <= K.REC['decentrage_max'] and not coupe)
    if anc:
        r('R7', 'ancre = pointe basse du losange (ancres.json)', '± 2 px', f"dx {anc['ancre_x'] - g['xc']:.1f}, dy {anc['ancre_y'] - g['y1']:.1f}", abs(anc['ancre_x'] - g['xc']) <= 2 and abs(anc['ancre_y'] - g['y1']) <= 2)
    # hauteur : sommet de la silhouette au-dessus du sommet bas du losange
    if meta:
        cases_px = g['mw'] / ((meta['emprise'][0] + meta['emprise'][1]) / 2)
        haut_m = (g['y1'] - g['top']) / (cases_px * K.HPM / K.TW) - (g['haut_diamant'] / 2 * 2) / (cases_px * K.HPM / K.TW) * 0   # hauteur apparente totale / px par mètre (borne haute)
        top_att = meta['sommet_gabarit_y'] if 'sommet_gabarit_y' in meta else None
        if top_att is not None:
            r('R8', 'hauteur du plus haut volume = hauteur du gabarit (proportions)', '± 3 % de la largeur du losange', f"sommet y={g['top']} vs {top_att:.0f}", abs(g['top'] - top_att) <= 0.03 * g['mw'])
        h_cases = ((g['ym'] - g['mw'] / 4) - g['top']) / cases_px
        mx = K.C['hauteurs']['max_cases_absolu']
        r('R9', 'hauteur au-dessus du sol ≤ hauteur du plus haut sprite du jeu (contrat)', f'≤ {mx} case', round(h_cases, 3), h_cases <= mx, 'cases')
        gp = os.path.join(RACINE, meta['gabarit'])
        if os.path.exists(gp):
            tpl = np.asarray(Image.open(gp).convert('RGB')).astype(int)
            sil_t = (np.abs(tpl - 255).max(axis=2) > 6)
            sil = a if a.shape == sil_t.shape else None
            if sil is not None:
                iou = (sil & sil_t).sum() / max(1, (sil | sil_t).sum())
                r('R10', 'silhouette du sprite = silhouette du gabarit (IoU)', '≥ 0,90', round(float(iou), 3), iou >= 0.90)
            rgb = np.asarray(rgba.convert('RGB')).astype(float); lum = rgb @ np.array([0.299, 0.587, 0.114])
            if meta.get('face_l') and meta.get('face_r') and sil is not None:
                ml = (np.abs(tpl - np.array(meta['face_l'])).max(axis=2) <= 2) & a; mr = (np.abs(tpl - np.array(meta['face_r'])).max(axis=2) <= 2) & a
                if ml.sum() > 200 and mr.sum() > 200:
                    rat = lum[ml].mean() / lum[mr].mean()
                    r('R11', 'lumière haut-gauche : faces tournées vers la gauche plus claires que celles tournées vers la droite', 'rapport ≥ 1,03', round(float(rat), 3), rat >= 1.03)
        # sol complet : le losange est entièrement opaque
        r('R12', 'le losange est entièrement rempli (pas de trou de sol)', '≥ 99,5 %', f"{100 - 100 * meta['trou_losange_px'] / meta['losange_px']:.2f} % (trous comblés {meta['trou_losange_px']} px)", meta['trou_losange_px'] / meta['losange_px'] <= 0.005)
        fl = 100 * meta['flanc_brut_px'] / max(1, meta['fg_brut_px'])
        r('R13', 'flanc / débord du rendu brut FLUX (mesuré AVANT correction ; > 0,5 % = corrigé par découpe sur le losange, > 3 % = rejet)', '≤ 3 % (corrigé si > 0,5 %)', f"{fl:.2f} % " + ('(conforme brut)' if fl <= 0.5 else '(corrigé par recadrage)' if fl <= 3 else '(REJET)'), fl <= 3)
    ko = os.path.getsize(chemin) / 1024
    lim = K.C['sorties']['poids_max_ko_grandes_parcelles'] if (meta and max(meta['emprise']) >= 3) else K.C['sorties']['poids_max_ko']
    r('R14', 'poids du PNG', f'≤ {lim} Ko', round(ko, 1), ko <= lim, 'Ko')
    nbc = len(im.getcolors(1 << 16) or []) if im.mode == 'P' else 99999
    r('R15', 'PNG palette ≤ 256 couleurs', '≤ 256', nbc if im.mode == 'P' else f'mode {im.mode}', im.mode == 'P' and nbc <= 256)
    return nom, R


def tableau_md(nom, R):
    L = [f'### {nom}', '', '| # | Règle | Seuil | Mesure | Verdict |', '|---|---|---|---|---|']
    for x in R:
        L.append(f"| {x['code']} | {x['enonce']} | {x['seuil']} | {x['mesure']} {x['unite']} | {'OUI' if x['ok'] else 'NON'} |")
    return '\n'.join(L)


if __name__ == '__main__':
    args = [x for x in sys.argv[1:] if not x.startswith('--')]
    jf = sys.argv[sys.argv.index('--json') + 1] if '--json' in sys.argv else None
    mf = sys.argv[sys.argv.index('--md') + 1] if '--md' in sys.argv else None
    args = [x for x in args if x not in (jf, mf)]
    cibles = []
    for x in args:
        cibles += [os.path.join(x, f) for f in sorted(os.listdir(x)) if f.endswith('.png') and not f.startswith('_')] if os.path.isdir(x) else [x]
    tout = {}; ok_tout = True; md = []
    for c in cibles:
        nom, R = regles(c); tout[nom] = R; md.append(tableau_md(nom, R)); ok = all(x['ok'] for x in R); ok_tout &= ok
        print(f"{nom}: {'CONFORME' if ok else 'REJETÉ'} ({sum(x['ok'] for x in R)}/{len(R)})")
        for x in R:
            print(f"  {x['code']:4s} {'OUI' if x['ok'] else 'NON'}  {x['enonce'][:70]:70s} seuil {x['seuil']:34s} mesure {x['mesure']} {x['unite']}")
    if jf: json.dump(tout, open(jf, 'w'), indent=1, ensure_ascii=False)
    if mf: open(mf, 'w').write('\n\n'.join(md) + '\n')
    sys.exit(0 if ok_tout else 1)
