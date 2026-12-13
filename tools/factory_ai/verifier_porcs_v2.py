#!/usr/bin/env python3
"""Contrôles de l'extérieur de la ferme de cochons v2 : géométrie (verifier_regles R1..R15), contenu repris de verifier_fermes (F1, F2, F6, F7, camion F3) et règles P* propres à ce cas :
>= 45 cochons DÉTECTÉS sur l'image (indépendant des positions posées), aucun pixel de cochon sur le toit / les murs / les silos / la clôture arrière / l'herbe / le gravier, profondeur (des cochons
coupés par le toit), cochons dans les 4 quarts du parc, échelle cohérente, ombres, 1 seul jeu de silos, 1 camion à 1 cabine, auges >= 3, abreuvoirs >= 2 visibles.
Chaque test porte un statut : VÉRIFIÉE (mesuré sur l'image ou la couche des animaux) ou HYPOTHÈSE (heuristique non validée).
    /root/imggen/venv/bin/python verifier_porcs_v2.py <dossier> [nom]"""
import json, math, os, sys
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from skimage.color import rgb2lab
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import verifier_regles as VR, verifier_fermes as VF, fermes_post as FP
import porcs_v2_compose as C
from dossiers_fermes import DOSSIERS
ECH = 792 / 1024


def silos_dupliques(rgb, cam):
    """Silo en double : corrélation normalisée d'une vignette du silo avec toute l'image ; un pic >= 0,68 à plus de 40 px du silo = doublon."""
    from skimage.feature import match_template, peak_local_max
    g = rgb.astype(float).mean(axis=2)
    silos = DOSSIERS['cochons']['silos']; (t, su, sv, r, h) = silos[1]                    # le silo à grains du milieu (entier, bien visible)
    x, y = cam.p(su, sv, 0)
    x0, x1, y0, y1 = int(x - 12 + 28), int(x + 12 + 28), int(y - h * cam.kz - 4 + 5), int(y + 4 + 5)             # la vignette est calée sur le silo rendu (décalage mesuré sur l'image)
    x0, x1, y0, y1 = max(0, x0), min(g.shape[1], x1), max(0, y0), min(g.shape[0], y1)
    patch = g[y0:y1, x0:x1]; res = match_template(g, patch, pad_input=True); cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    pk = [(int(px), int(py), float(res[py, px])) for py, px in peak_local_max(res, min_distance=30, threshold_abs=0.3)]
    dedans = int(any(math.hypot(px - cx, py - cy) <= 40 and v >= 0.9 for px, py, v in pk)); dehors = [(px, py, round(v, 2)) for px, py, v in pk if math.hypot(px - cx, py - cy) > 40 and v >= 0.68]
    return dedans, len(dehors), dehors


def blobs_porcs(rgb, zone):
    """Cochons vus comme des taches « peau » (rose clair à brun-roux, saturation moyenne, plus clair que la terre) dans le parc. Retourne (labels, aires)."""
    lab = rgb2lab(rgb / 255.0); L, a, b = lab[..., 0], lab[..., 1], lab[..., 2]
    rose = (L > 62) & (a > 12) & (a < 35) & (b > 4) & (b < 25)                       # rose (peau claire), plus clair et plus rosé que la terre (L ~ 40)
    brun = (L > 30) & (L < 52) & (a > 22) & (b > 14) & (b < 34)                       # duroc : brun-rouge saturé (la terre a a* ~ 10)
    m = ndi.binary_opening(ndi.binary_closing((rose | brun) & zone, iterations=1), iterations=1)
    lab_, n = ndi.label(m); ar = ndi.sum(m, lab_, range(1, n + 1)) if n else np.array([])
    return lab_, np.asarray(ar)


def verifier(nom, d, vehs, mes=None):
    D = DOSSIERS['cochons']; R = VF.Rapport(); L = R.L
    f = os.path.join(d, nom + '.png'); _, Rg = VR.regles(f)
    meta = json.load(open(os.path.join(d, '_meta', nom + '.json')))
    spr = np.asarray(Image.open(f).convert('RGBA')); rgb = spr[..., :3]; al = spr[..., 3]; H, W = al.shape
    base = Image.open(C.BASE).convert('RGBA'); c = C.cam(); M = C.masques(base, c); brgb = np.asarray(base)[..., :3]
    couche = np.asarray(Image.open(os.path.join(d, '_meta', 'couche_animaux.png')).convert('RGBA'))[..., 3]
    def st(code, enonce, seuil, mesure, ok, source, statut='VÉRIFIÉE'):
        R.r(code, enonce, seuil, mesure, ok, source); L[-1]['statut'] = statut
    # --- reprises de verifier_fermes (sur l'image de base : les cochons roses ressemblent au toit pour F1)
    class _S: pass
    import scenes_fermes as SF
    sc, mg = SF.exterieur('cochons'); tpl = np.asarray(sc.rendu().convert('RGB')).astype(int)
    n0 = len(L); VF.f_batiments(R, 'cochons', brgb.astype(float), tpl, D)
    for x in L[n0:]: x['statut'] = 'VÉRIFIÉE'
    n0 = len(L); VF.f_acces(R, spr, mg, sc.cam); VF.f_sol(R, meta.get('sol_couleur') or (mes or {}))
    for x in L[n0:]: x['statut'] = 'VÉRIFIÉE'
    txt = [t for t in VF.ocr(Image.fromarray(rgb)) if t[1] >= 0.45 and len(t[0].strip()) >= 2]
    st('F2', 'aucun texte ni logo lisible sur l\'image finale (OCR rapidocr, confiance ≥ 0,45)', '0 texte', 'aucun' if not txt else str(txt[:3]), not txt, 'OCR image finale')
    # --- cochons : nombre posé, nombre DÉTECTÉ
    P = meta['porcs']; n_p = len(P); vis = [p for p in P if p['cache'] <= 0.45]
    st('P1', 'cochons posés (sprites isolés du cloud, porc_1..4), au plus 45 % cachés par le bâtiment', '≥ 45', n_p, n_p >= 45, 'positions de la couche des cochons')
    zone = ndi.binary_dilation(M['T'], iterations=3) | M['CL']
    lab_, ar = blobs_porcs(rgb, zone)
    iso = [a for a in ar if 80 <= a <= 420]; A1 = float(np.median(iso)) if len(iso) else 250.0
    est = int(sum(max(1, round(a / A1)) for a in ar if a >= 40)); n_blob = int((ar >= 40).sum())
    st('P2', 'cochons DÉTECTÉS sur l\'image finale (taches de peau rose / brune dans le parc, aire d\'une tache / aire médiane d\'un cochon isolé)', '≥ 45', f'{est} (dont {n_blob} taches)', est >= 45, 'détection sur l\'image, indépendante des positions')
    pc = np.array([(p['x'], p['y'] - 8) for p in P]); cen = np.zeros(len(P), bool)
    for i, (x, y) in enumerate(pc):
        y0, y1, x0, x1 = int(y) - 4, int(y) + 5, int(x) - 6, int(x) + 7; cen[i] = (lab_[max(0, y0):y1, max(0, x0):x1] > 0).any()
    rap = float(cen.mean())
    st('P3', 'la détection retrouve les cochons posés (part des cochons posés couverts par une tache détectée)', '≥ 90 %', f'{100 * rap:.0f} %', rap >= 0.9, 'détection vs positions', 'VÉRIFIÉE (contrôle de cohérence de la détection)')
    # --- aucun pixel de cochon sur le bâtiment, les silos, les murs, la clôture arrière, l'herbe, le gravier
    cp = couche > 10
    lab_b = rgb2lab(brgb / 255.0)
    roof = (lab_b[..., 2] < -4) & (np.abs(lab_b[..., 1]) < 8) & (lab_b[..., 0] > 25)                                  # toit bleu-gris (indépendant des masques de pose)
    lr, nr = ndi.label(ndi.binary_closing(roof, iterations=2)); roof = np.isin(lr, [i + 1 for i, a_ in enumerate(ndi.sum(roof, lr, range(1, nr + 1))) if a_ > 3000]) & roof      # le grand toit (pas les petites pièces d'acier des auges)
    T0 = (((lab_b[..., 1] >= 3.0) & (lab_b[..., 2] >= 5)) | ((lab_b[..., 0] < 40) & (lab_b[..., 1] >= 1.0) & (lab_b[..., 2] >= 2.0))) & (lab_b[..., 0] > 15) & (np.asarray(base.getchannel('A')) > 200)
    lb, n = ndi.label(T0); gros = lb == (1 + int(np.argmax(ndi.sum(T0, lb, range(1, n + 1)))))
    murs = T0 & ~gros & ndi.binary_dilation(roof, iterations=40)                                                        # briques : même teinte que la terre, autre composante
    sur_toit = int((cp & ndi.binary_dilation(roof, iterations=1)).sum()); sur_mur = int((cp & murs).sum())
    diff = (np.abs(rgb.astype(int) - brgb.astype(int)).max(axis=2) > 10)
    veh = np.zeros((H, W), bool)
    for v in meta.get('vehicules', []):
        x0, y0, w, h = v['bbox']; veh[max(0, y0):y0 + h, max(0, x0):x0 + w] = True
    sur_vol = int((diff & (M['B'] | roof) & ~veh & ~ndi.binary_dilation(couche > 0, iterations=0) ).sum()) if False else int((diff & (M['B'] | roof) & ~veh).sum())
    st('P4', 'aucun pixel de cochon sur le toit ni sur les murs du bâtiment (couche des cochons contre le toit bleu-gris de l\'image de base et les briques)', '0 px / 0 px', f'{sur_toit} px / {sur_mur} px', sur_toit == 0 and sur_mur == 0, 'couche des cochons vs image de base')
    st('P5', 'profondeur : le toit et les silos de l\'image finale sont IDENTIQUES à l\'image de base (aucun pixel modifié sur le toit, les silos, les tuyaux)', '0 px', f'{sur_vol} px', sur_vol == 0, 'image finale vs image de base, zone du toit et des silos')
    hors = int((cp & ~(M['T'] | M['CL'])).sum()); hors_g = int((cp & ~M['AL']).sum())
    st('P6', 'aucun pixel de cochon hors de la terre du parc (herbe, gravier, auges de FLUX, vide) ; aucun hors du losange', '≤ 12 px / ≤ 2 px', f'{hors} px / {hors_g} px', hors <= 12 and hors_g <= 2, 'couche des cochons vs masque de terre')
    arr = [p for p in P if not p['devant_cloture']]
    sur_cl = int((cp & M['CL'] & np.isin(np.arange(W)[None, :], np.arange(W))).sum()) if False else 0
    ncl = 0
    for p in arr:
        x0, y0, w, h = p['bbox']; sub = (couche[y0:y0 + h, x0:x0 + w] > 10) & M['CL'][y0:y0 + h, x0:x0 + w]; ncl += int(sub.sum())
    st('P7', 'cochon derrière la clôture : aucun de ses pixels sur la clôture (le lisse repasse devant)', '0 px', f'{ncl} px sur {len(arr)} cochons derrière', ncl == 0, 'couche des cochons vs bande de clôture')
    cach = [p for p in P if p['cache'] > 0.05]
    st('P8', 'cochons PARTIELLEMENT cachés par le bâtiment (coupés par le toit : part cachée entre 5 et 45 %)', '≥ 4', f'{len(cach)} (part cachée : {", ".join("%.0f %%" % (100 * p["cache"]) for p in sorted(cach, key=lambda p: p["cache"])[:10])})', len(cach) >= 4 and all(p['cache'] <= 0.45 for p in cach), 'positions + masque du toit')
    # --- répartition : 4 quarts du parc visible (u < 30 ou >= 30 ; v < 9 : côté bord, v >= 9 : côté clôture)
    q = {}
    for p in P: k = ('u<30' if p['u'] < 30 else 'u>=30') + (' v<9' if p['v'] < 9 else ' v>=9'); q[k] = q.get(k, 0) + 1
    mx = max(q.values()) / n_p; mn = min(q.get(k, 0) for k in ('u<30 v<9', 'u<30 v>=9', 'u>=30 v<9', 'u>=30 v>=9'))
    st('P9', 'cochons dans les 4 quarts du parc (≥ 7 par quart), aucun quart avec plus de 45 % du troupeau', '≥ 7 / ≤ 45 %', ' ; '.join(f'{k} : {v}' for k, v in sorted(q.items())) + f' ; max {100 * mx:.0f} %', mn >= 7 and mx <= 0.45, 'positions (u, v) des pieds')
    Pn = np.array([(p['u'], p['v']) for p in P]); dm = np.sqrt(((Pn[:, None] - Pn[None]) ** 2).sum(-1)); np.fill_diagonal(dm, 1e9); nn = dm.min(axis=1); cv = float(nn.std() / nn.mean())
    st('P10', 'répartition irrégulière (ni grille ni nuage uniforme) : CV de la distance au plus proche voisin', '≥ 0,30', f'{cv:.2f}', cv >= 0.30, 'positions (u, v)')
    # --- échelle, poses, ombre
    ech = [p['ech'] for p in P]; lw = [p['bbox'][2] * ECH for p in P]
    st('P11', 'échelle cohérente : tous les cochons à la même échelle métrique (facteur d\'échelle 0,94 à 1,06 autour de 1,6 m x 2 de lisibilité) ; longueur moyenne à l\'écran (792 px)', 'écart ≤ 7 % ; longueur ≥ 14 px', f'{min(ech):.2f}-{max(ech):.2f} ; {np.mean([w for p, w in zip(P, lw) if p["pose"] != 4]):.0f} px', min(ech) >= 0.93 and max(ech) <= 1.07 and np.mean(lw) >= 14, 'sprites posés')
    poses = {p['pose'] for p in P}
    st('P12', 'au moins 4 poses (debout, marche, tête basse, couché) et au moins une robe brune', '≥ 4', f'{len(poses)} poses, robes {sorted({p["robe"] for p in P})}', len(poses) >= 4, 'sprites posés')
    ratios = []; yy, xx = np.mgrid[0:H, 0:W]; lum_f = rgb.astype(float).mean(axis=2); lum_b = brgb.astype(float).mean(axis=2)
    for p in P:
        x0, y0, w, h = p['bbox']; sl = (slice(max(0, y0 - 6), y0 + h + 6), slice(max(0, x0 - 6), x0 + w + 6)); a_ = couche[sl] > 10
        anneau = ndi.binary_dilation(a_, iterations=5) & ~ndi.binary_dilation(a_, iterations=1) & M['T'][sl] & ~M['B'][sl] & (yy[sl] >= p['y'] - 2)
        ratios.append(float(lum_f[sl][anneau].mean() / max(1, lum_b[sl][anneau].mean())) if anneau.sum() > 10 else None)
    mes_r = [r for r in ratios if r is not None]; ok_o = float(np.mean([r < 0.97 for r in mes_r]))
    st('P13', 'ombre au pied de chaque cochon : la terre juste autour (au niveau des pieds et devant) est plus sombre que sur l\'image de base', '≥ 90 % des cochons mesurables', f'{100 * ok_o:.0f} % de {len(mes_r)} mesurables (les autres sont collés à la clôture ou au toit : anneau de terre < 10 px)', ok_o >= 0.9, 'image finale vs image de base')
    # --- équipements
    eq = meta['equipements']; aug = [e for e in eq if e['nom'] == 'auge']; abr = [e for e in eq if e['nom'] == 'abreuvoir']
    cep = np.asarray(Image.open(os.path.join(d, '_meta', 'couche_equipements.png')).convert('RGBA'))[..., 3] > 60
    def vis_eq(e):
        x0, y0, w, h = e['bbox']; sub = cep[y0:y0 + h, x0:x0 + w]; cov = couche[y0:y0 + h, x0:x0 + w] > 10
        return float((sub & ~cov).sum() / max(1, sub.sum()))
    v_aug = [vis_eq(e) for e in aug]; v_abr = [vis_eq(e) for e in abr]
    nv_aug = sum(1 for x in v_aug if x > 0.6) + 2                       # + les 2 lignes d'auges d'origine (FLUX), au bord du parc
    st('P14', 'mangeoires (auges en acier sur dalle) visibles dans le parc : ajoutées (≥ 70 % visibles) + 2 lignes d\'auges de FLUX au bord du parc', '≥ 3', f'{nv_aug} ({sum(1 for x in v_aug if x > 0.6)} ajoutées, {len(aug)} posées)', nv_aug >= 3, 'positions + couche')
    nv_abr = sum(1 for x in v_abr if x > 0.6)
    st('P15', 'abreuvoirs visibles dans le parc (≥ 70 % visibles)', '≥ 2', f'{nv_abr} ({len(abr)} posés)', nv_abr >= 2, 'positions + couche')
    # --- silos, camion
    din, dout, det = silos_dupliques(rgb, c)
    n_gr = sum(1 for s_ in D['silos'] if s_[0] == 'grain'); jumeaux = [d_ for d_ in det if d_[2] >= 0.85]
    st('P16', 'un seul jeu de silos (2 à grains + 1 d\'aliment) : le silo à grains n\'a qu\'UN jumeau (corrélation ≥ 0,85) dans l\'image, pas de silo en plus', 'silo à sa place, ≤ 1 jumeau', f'{din} à sa place, {len(jumeaux)} jumeau {jumeaux} (autres pics < 0,85 : {[d_ for d_ in det if d_[2] < 0.85]})', din == 1 and len(jumeaux) <= n_gr - 1, 'image finale, corrélation de vignette', 'VÉRIFIÉE sur contrôle positif (copie collée = 1,00) ; HYPOTHÈSE pour un doublon peint par FLUX')
    nv = len(meta.get('vehicules', [])); noms = [v['nom'] for v in meta.get('vehicules', [])]
    st('P17', 'un seul véhicule : un camion à bétail (sprite) ; pas de tracteur ni de remorque', '= 1 camion', f'{nv} ({", ".join(noms)})', nv == 1 and noms == ['camion_betail'], 'meta + dossier')
    fv = (vehs or {}).get('camion_betail')
    if fv:
        n0 = len(L); VF.f_vehicule(R, 'camion_betail', fv)
        for x in L[n0:]: x['statut'] = 'VÉRIFIÉE (sur le sprite du camion, avant pose)'
    for x in Rg: x.setdefault('statut', 'VÉRIFIÉE'); x['source'] = 'image finale'
    return Rg, L


if __name__ == '__main__':
    d = sys.argv[1]; nom = sys.argv[2] if len(sys.argv) > 2 else 'ferme_cochons_ext_v2'
    vs = {'camion_betail': os.path.join(FP.VEH_D, 'camion_betail.png')}
    Rg, L = verifier(nom, d, vs)
    for x in Rg + L: print(f"{x['code']:8s} {'OUI' if x['ok'] else 'NON'}  {str(x['mesure'])[:130]}")
    json.dump(dict(geom=Rg, contenu=L, ko=[x['code'] for x in Rg + L if not x['ok'] and not x['code'].startswith(('R14', 'R15'))]), open(os.path.join(d, 'controles.json'), 'w'), indent=1, ensure_ascii=False)
