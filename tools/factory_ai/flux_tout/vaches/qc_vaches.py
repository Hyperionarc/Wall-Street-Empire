#!/usr/bin/env python3
"""Contrôle qualité des vaches FLUX : détourage, comptage de taches, cohérence de silhouette ENTRE directions et de robe entre poses.
    python3 qc_vaches.py --flux flux_choisis --refs refs [--robe r01] [--json rapport.json]
    python3 qc_vaches.py --autotest refs          # prend les gabarits Blender eux-mêmes comme « sorties FLUX » : tout doit passer (test du contrôleur)
Par image (famille `vache` de controle_geometrie : IoU, contour, ancre, hauteur, objets en trop, structure, teinte, lumière, texte) PLUS :
  taches_n         composantes connexes sombres (>= 0,6 % de la silhouette) : Holstein attendu 1 à 16 (les grandes plaques fusionnent) ; robe unie 0 à 8 (ombrages) ; 30 miettes est rejetée
  sombre_pct       part de la silhouette en zone sombre : Holstein 25 à 75 %
  echelle          racine du rapport des surfaces (sortie / gabarit) : même taille d'une direction à l'autre (écart <= 12 % à la médiane de la série)
  sombre_ecart_gab écart de part sombre à celle du GABARIT de la même vue (<= 14 points) : même robe dans toutes les directions et poses ; nombre de taches proche de celui du gabarit
  derive_teinte    décalage de teinte (sortie - gabarit de la même vue) des zones sombre / claire : identique dans toutes les vues (écart à la médiane <= 10 dE)
Mesure humaine restante (non automatisable) : pis à 4 trayons, 2 onglons par patte, 4 pattes, oeil de bovin : à regarder sur la planche."""
import argparse, json, os, sys
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ICI, '..')); sys.path.insert(0, ICI)
import controle_geometrie as CG
import declinaison as DC

ATTENDU = {'holstein': dict(taches=(1, 16), sombre=(15, 85)), 'unie': dict(taches=(0, 8), sombre=(0, 100))}
UNIES = {'r03', 'r07', 'r10', 'r12'}


def analyse(rgb, masque):
    """taches_n, sombre_pct, teintes moyennes (Lab) des zones sombre / claire, surface."""
    sp = Image.fromarray(np.dstack([rgb, masque * 255]).astype(np.uint8), 'RGBA')
    sombre, protege, m = DC.zones(sp)
    s = (sombre > 0.5) & m & (protege < 0.5)
    s = ndi.binary_opening(s, iterations=2); lab, n = ndi.label(s)
    aire = m.sum(); tailles = ndi.sum(s, lab, range(1, n + 1)) if n else np.array([])
    taches = int((tailles >= 0.006 * aire).sum())
    L = CG.srgb_lab(rgb)
    c = (~s) & m & (protege < 0.5)
    return dict(taches_n=taches, sombre_pct=round(100 * float(s.sum() / max(aire, 1)), 1), aire=int(aire),
                lab_sombre=L[s].mean(axis=0).round(1).tolist() if s.sum() > 50 else None, lab_clair=L[c].mean(axis=0).round(1).tolist() if c.sum() > 50 else None)


def charge_paire(flux_png, refs, nom_gab):
    gp = os.path.join(refs, nom_gab); ga = gp.replace('.png', '_alpha.png')
    gab = ga if os.path.exists(ga) else gp
    return gab, flux_png


def controle(flux_dir, refs, robe='r01', json_out=None, depuis_gabarits=False):
    """flux_dir : dossier de PNG `flux_<pose>[f<k>]_<DIR>_<robe>.png` (ou, en autotest, les `gab_*.png` eux-mêmes)."""
    pref = 'gab_' if depuis_gabarits else 'flux_'
    fichiers = sorted(f for f in os.listdir(flux_dir) if f.startswith(pref) and f.endswith('.png') and not f.endswith('_alpha.png'))
    rapport = {}; hero = None; echelles = []
    typ = 'unie' if robe in UNIES else 'holstein'
    for f in fichiers:
        nom_gab = 'gab_' + f[len(pref):]
        gab, out = charge_paire(os.path.join(flux_dir, f), refs, nom_gab)
        if not os.path.exists(gab): continue
        r = CG.controle(gab, out, 'vache', ocr=not depuis_gabarits)
        grgb, gm = CG.charge_gabarit(gab); orgb = np.asarray(Image.open(out).convert('RGB')); om = CG.masque_sortie(orgb, gm)
        an = analyse(orgb, om); r['mesures'].update({k: v for k, v in an.items() if k in ('taches_n', 'sombre_pct')})
        r['mesures']['echelle'] = round(float(np.sqrt(om.sum() / max(gm.sum(), 1))), 4); echelles.append(r['mesures']['echelle'])
        typ = 'unie' if f.replace('.png', '').split('_')[-1] in UNIES else 'holstein'; att = ATTENDU[typ]; ag = analyse(grgb, gm)                     # le gabarit porte la même robe sous le même angle : la sortie doit en garder la part sombre et le nombre de taches
        r['mesures']['taches_gab'] = ag['taches_n']; r['mesures']['sombre_gab_pct'] = ag['sombre_pct']
        if not (att['taches'][0] <= an['taches_n'] <= att['taches'][1]): r['raisons'].append(f"taches_n={an['taches_n']} hors {att['taches']}"); r['ok'] = False
        if abs(an['taches_n'] - ag['taches_n']) > max(2, 0.6 * ag['taches_n']): r['raisons'].append(f"taches_n={an['taches_n']} contre {ag['taches_n']} sur le gabarit"); r['ok'] = False
        if not (att['sombre'][0] <= an['sombre_pct'] <= att['sombre'][1]): r['raisons'].append(f"sombre_pct={an['sombre_pct']} hors {att['sombre']}"); r['ok'] = False
        ec = abs(an['sombre_pct'] - ag['sombre_pct']); r['mesures']['sombre_ecart_gab'] = round(ec, 1)
        if typ == 'holstein' and ec > 14: r['raisons'].append(f"sombre_ecart_gab={ec:.1f} > 14 points (robe différente du gabarit)"); r['ok'] = False
        if f.startswith(pref + 'debout_SE'): hero = an
        r['_an'] = an; r['_ag'] = ag; rapport[f] = r
    if echelles:
        med = float(np.median(echelles))
        for f, r in rapport.items():
            e = r['mesures']['echelle'] / med; r['mesures']['echelle_rel'] = round(e, 3)
            if abs(e - 1) > 0.12: r['raisons'].append(f'echelle_rel={e:.2f} (taille incohérente avec les autres directions)'); r['ok'] = False
    # teinte de robe : décalage (sortie - gabarit de la même vue) de la couleur moyenne des zones sombre / claire ; il doit être le MÊME dans toutes les directions et poses
    # (la lumière change avec l'orientation, pas le décalage de teinte que FLUX applique à la robe) : écart à la médiane de la série <= 10 dE
    for k in ('lab_sombre', 'lab_clair'):
        dec = {f: np.array(r['_an'][k]) - np.array(r['_ag'][k]) for f, r in rapport.items() if r['_an'][k] and r['_ag'][k]}
        if len(dec) >= 3:
            med = np.median(np.array(list(dec.values())), axis=0)
            for f, d in dec.items():
                de = float(np.linalg.norm(d - med)); rapport[f]['mesures']['deriveTeinte_' + k[4:]] = round(de, 1)
                if de > 10: rapport[f]['raisons'].append(f'derive_teinte_{k[4:]}={de:.1f} > 10 (robe différente des autres vues)'); rapport[f]['ok'] = False
    for r in rapport.values(): r.pop('_an', None); r.pop('_ag', None)
    if json_out: json.dump(rapport, open(json_out, 'w'), indent=1, ensure_ascii=False)
    return rapport


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--flux'); ap.add_argument('--refs'); ap.add_argument('--robe', default='r01'); ap.add_argument('--json'); ap.add_argument('--autotest')
    a = ap.parse_args()
    if a.autotest: rap = controle(a.autotest, a.autotest, a.robe, a.json, depuis_gabarits=True)
    else: rap = controle(a.flux, a.refs, a.robe, a.json)
    ko = 0
    for f, r in rap.items():
        ko += not r['ok']; print('OK   ' if r['ok'] else 'REJET', f, '' if r['ok'] else '; '.join(r['raisons']))
    print(f'{len(rap) - ko}/{len(rap)} conformes'); sys.exit(0 if ko == 0 else 1)


if __name__ == '__main__':
    main()
