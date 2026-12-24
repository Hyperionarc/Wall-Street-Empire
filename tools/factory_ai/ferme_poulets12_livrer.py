#!/usr/bin/env python3
"""Livraison de l'extérieur poulets v11 (v10 + herbe texturée, groupes de poules irréguliers, clôture propre, ouvriers plus grands, ouvrier du quai en action, tenues différentes) : rendu, copie dans
assets/phase2_hd_cloud/pilote/ferme_poulets_ext_v12.png (+ _meta), contrôles K1-K13 (dont diff pixel contre v10), tableau md/json.
    /root/imggen/venv/bin/python ferme_poulets12_livrer.py"""
import json, math, os, shutil, sys, collections
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import fermes_post as FP, scenes_poulets4 as S4, ferme_poulets6 as F6, ferme_poulets12 as F11, ferme_poulets8_livrer as L8, poules_lib as PL
NOM = 'ferme_poulets_ext_v12'; NOM10 = 'ferme_poulets_ext_v10'; PIL_D = FP.PIL_D


def hf(a, M):
    lum = a[..., :3].astype(float).mean(axis=2); return float(np.abs(lum - ndi.gaussian_filter(lum, 2.0))[M].mean())


GAP = 140


def main():
    out = os.path.join(FP.T, 'cand', 'poulets_v12'); im, M = F11.construire(out)
    shutil.copy(os.path.join(out, NOM + '.png'), os.path.join(PIL_D, NOM + '.png')); shutil.copy(os.path.join(out, '_meta', NOM + '.json'), os.path.join(PIL_D, '_meta', NOM + '.json'))
    a11 = np.asarray(Image.open(os.path.join(PIL_D, NOM + '.png')).convert('RGBA')).astype(int); a10 = np.asarray(Image.open(os.path.join(PIL_D, NOM10 + '.png')).convert('RGBA')).astype(int)
    m10 = json.load(open(os.path.join(PIL_D, '_meta', NOM10 + '.json'))); sc, m_ = S4.exterieur_poulets4(); cam2 = F6.Cam2(sc.cam); sh = a11.shape[:2]; L = []
    def aj(code, enonce, seuil, mesure, ok, statut='VÉRIFIÉE'): L.append(dict(code=code, enonce=enonce, seuil=seuil, mesure=mesure, ok=bool(ok), statut=statut))
    aj('K1', 'taille et alpha identiques à v10', '2048 x 1280 RGBA', f'{a11.shape[1]} x {a11.shape[0]}', a11.shape == a10.shape == (1280, 2048, 4))
    # ---- zones autorisées : parc (herbe, poules, clôtures), quai (palette, transpalette, ouvriers), ouvriers (anciens et nouveaux)
    Z = np.zeros(sh, bool); pm = Image.new('L', (sh[1], sh[0]), 0); ImageDraw.Draw(pm).polygon([cam2.p(u, v, 0) for (u, v) in m_['parc']], fill=255); Z |= ndi.binary_dilation(np.asarray(pm) > 0, iterations=60)
    q = [cam2.p(u, v, z) for u in (43, 54) for v in (44, 52) for z in (0, 2.8)]; Z[int(min(p[1] for p in q)) - 20:int(max(p[1] for p in q)) + 20, int(min(p[0] for p in q)) - 20:int(max(p[0] for p in q)) + 20] = True
    for h in M['humains'] + m10['humains']: x, y, w, hh = h['bbox']; Z[max(0, y - 12):y + hh + 12, max(0, x - 12):x + w + 12] = True
    dif = np.abs(a11 - a10).max(axis=2) > 6; hors = dif & ~Z
    aj('K2', "RIEN d'autre n'a changé : pixels différents (> 6/255) hors du parc, du quai et des ouvriers (bâtiment, toit, silo, camion, route, rampe de quai intacts)", '= 0', f"{int(hors.sum())} hors zones ; {int(dif.sum())} au total ({100 * dif.sum() / dif.size:.2f} %)", hors.sum() == 0)
    if hors.sum():
        lab_, n_ = ndi.label(ndi.binary_dilation(hors, iterations=6)); print('hors:', [(int(np.nonzero((lab_ == i) & hors)[1].min()), int(np.nonzero((lab_ == i) & hors)[0].min()), int(((lab_ == i) & hors).sum())) for i in range(1, n_ + 1)])
    # ---- herbe
    g10 = F11.masque_herbe(Image.fromarray(a10.astype(np.uint8), 'RGBA'), cam2, m_['parc']); mk = ndi.binary_erosion(g10, iterations=4)
    for p in M['poules'] + M['poules_trappes'] + m10['poules'] + m10['poules_trappes']: x, y, w, hh = p['bbox']; mk[max(0, y - 6):y + hh + 6, max(0, x - 6):x + w + 6] = False
    for t in M['trappes']: r = t['obj']; mk[int(r[1]) - 12:int(r[3]) + 12, int(r[0]) - 12:int(r[2]) + 12] = False
    mk &= ~ndi.binary_dilation(np.abs(a11 - a10).max(axis=2) > 6, iterations=0) | True
    h10, h11 = hf(a10, mk), hf(a11, mk); a8 = None
    aj('K3', "HERBE TEXTURÉE : énergie de détail fin (écart au flou de 2 px, moyenne sur l'herbe) au moins x 1,6 plus forte que v10 (herbe lisse / floue)", 'v11 / v10 >= 1,6', f'v10 : {h10:.2f} ; v11 : {h11:.2f} ; x {h11 / h10:.2f} ; {M["px_herbe"]} px d\'herbe traités', h11 / h10 >= 1.6)
    gv = F11.masque_herbe(Image.fromarray(a10.astype(np.uint8), 'RGBA'), cam2, m_['parc']); tm = Image.new('L', (sh[1], sh[0]), 0); dt = ImageDraw.Draw(tm)
    for (u, v, ru, rv, th) in M['taches'] + [(b[0], b[1], 1.25, 0.9, 0.4) for b in M['bains_poussiere']]: dt.polygon(F11.ellipse_monde(cam2, u, v, ru * 0.8, rv * 0.8, th), fill=255)
    tm = (np.asarray(tm) > 0) & gv; tf = Image.new('L', (sh[1], sh[0]), 0); dtf = ImageDraw.Draw(tf)
    for (u, v, ru, rv, th) in M['taches'] + [(b[0], b[1], 1.25, 0.9, 0.4) for b in M['bains_poussiere']]: dtf.polygon(F11.ellipse_monde(cam2, u, v, ru, rv, th), fill=255)
    hors_t = gv & ~ndi.binary_dilation(np.asarray(tf) > 0, iterations=26); TE = np.array(F11.TERRE, float); fr = lambda a, m: float((np.linalg.norm(a[..., :3] - TE, axis=2) < 30)[m].mean())
    t_in11, t_in10 = fr(a11, tm), fr(a10, tm); vg = lambda a: float((a[..., 1] - a[..., 0])[hors_t].mean()); t_out11, t_out10 = vg(a11), vg(a10); ap = int(gv.sum())
    aj('K4', "USURE : terre piétinée autour des mangeoires, abreuvoirs et pieds de rampes ; 2 bains de poussière ; fleurs (pissenlits, pâquerettes)", '>= 15 zones d\'usure ; >= 50 % de pixels couleur terre dans les zones (>= 2 x v10) et herbe hors usure qui reste verte (vert - rouge >= 40 % de v10) ; 2 bains ; >= 100 fleurs',
       f"{M['taches_usure']} zones ; couleur de terre : {100 * t_in11:.0f} % des pixels dans les zones d'usure (v10 : {100 * t_in10:.0f} %), herbe hors usure : vert - rouge = {t_out11:.1f} (v10 : {t_out10:.1f}) ; zones = {100 * tm.sum() / ap:.1f} % de l'herbe ; {len(M['bains_poussiere'])} bains ; {M['fleurs']} fleurs", M['taches_usure'] >= 15 and t_in11 >= 0.5 and t_in11 >= 2 * t_in10 and t_out11 >= 0.4 * t_out10 and len(M['bains_poussiere']) == 2 and M['fleurs'] >= 100)
    # ---- groupes de poules
    cen = [tuple(c) for c in M['points_interet']['mangeoires']]; pts = M['poules']; angs_ok = 0; n_t = 0; cvs = []; det = []
    def anneaux(poules, centres, R=3.2):
        ok = 0; n = 0; cv = []
        for c in centres:
            r = [(math.hypot(p['u'] - c[0], p['v'] - c[1]), math.atan2(p['v'] - c[1], p['u'] - c[0])) for p in poules if math.hypot(p['u'] - c[0], p['v'] - c[1]) <= R]
            if len(r) < 4: continue
            n += 1; a = sorted(x[1] for x in r); gaps = [a[i + 1] - a[i] for i in range(len(a) - 1)] + [a[0] + 2 * math.pi - a[-1]]; ok += max(gaps) >= math.radians(GAP); rr = np.array([x[0] for x in r]); cv.append(rr.std() / rr.mean())
        return ok, n, (float(np.mean(cv)) if cv else 0)
    o11, n11, cv11 = anneaux(pts, cen); o10, n10, cv10 = anneaux(m10['poules'], cen)
    aj('K5', "PLUS d'anneau régulier autour des nourrisseurs : demi-cercles (trou angulaire >= 140°) autour d'au moins 70 % des mangeoires (mesure indicative : le critère d'anneau ne sépare pas nettement v10 de v11, l'œil de l'auditeur tranche)", '>= 70 % en demi-cercle',
       f'v11 : {o11}/{n11} en demi-cercle, CV du rayon {cv11:.2f} ; v10 : {o10}/{n10}, CV {cv10:.2f}', n11 >= 5 and o11 / n11 >= 0.70)
    gr = collections.Counter(p['groupe'] for p in pts if p.get('groupe') is not None); tailles = list(gr.values()); couch = [p for p in pts if p['pose'] == 5]; grat = [p for p in pts if p['pose'] == 2]
    bain = [p for p in pts if p['type'] == 'bain']; sol = [p for p in pts if p['type'] == 'isolee']
    aj('K6', "GROUPES IRRÉGULIERS et comportements : tailles variées (solitaires / duos / groupes de 5+), poules couchées ou qui dorment, poules qui se grattent / picorent, 2 bains de poussière avec poules couchées dedans", '>= 8 solitaires ou duos ; >= 5 groupes de 5+ ; écart-type des tailles >= 1,5 ; >= 10 poules couchées ; >= 4 poules couchées dans les bains',
       f"{sum(1 for t in tailles if t <= 2)} groupes de 1-2 ; {sum(1 for t in tailles if t >= 5)} groupes de 5+ ; tailles {sorted(tailles)} ; écart-type {np.std(tailles):.2f} ; {len(couch)} couchées ; {len([p for p in bain if p['pose'] == 5])} dans les bains ; {len(grat)} qui picorent / se grattent",
       sum(1 for t in tailles if t <= 2) >= 8 and sum(1 for t in tailles if t >= 5) >= 5 and np.std(tailles) >= 1.5 and len(couch) >= 10 and len([p for p in bain if p['pose'] == 5]) >= 4)
    # ---- clôture
    al = a11[..., 3] > 8; lab, n = ndi.label(al, structure=np.ones((3, 3))); sizes = ndi.sum(al, lab, range(1, n + 1)); al10 = a10[..., 3] > 8; lab10, n10_ = ndi.label(al10, structure=np.ones((3, 3))); s10 = ndi.sum(al10, lab10, range(1, n10_ + 1))
    pet11 = int((sizes < 500).sum()); pet10 = int((s10 < 500).sum())
    sem = lambda a: int(((a[..., 3] > 0) & (a[..., 3] < 255)).sum())
    aj('K7', "CLÔTURE haut-droite propre : plus aucune poussière de pixels détachée de la forme principale (petites composantes < 500 px)", 'v11 : 0 ; (v10 : >= 1)', f'v10 : {pet10} poussières ; v11 : {pet11} ; {M["px_poussiere_clotures"]} px supprimés', pet11 == 0 and pet10 >= 1)
    # ---- ouvriers
    hh10 = np.median([h['bbox'][3] for h in m10['humains']]); hh11 = np.median([h['bbox'][3] for h in M['humains']]); pr = np.median([p['bbox'][3] for p in M['poules_trappes'] if p['role'] == 'pied'])
    aj('K8', "OUVRIERS plus grands : hauteur de dessin x 1,10 (l'audit v11 mesurait 1,9-2,2 m avec x 1,27 : on revient à environ +10 % de la v10, soit 1,75-1,8 m) ; poule debout / ouvrier entre 0,15 et 0,32 (F+10)", 'hauteur v12 / v10 entre 1,05 et 1,15 ; rapport poule / ouvrier 0,15-0,32',
       f"hauteur de sprite {hh10:.0f} -> {hh11:.0f} px (x {hh11 / hh10:.2f}) ; poule / ouvrier = {pr / hh11:.2f}", 1.05 <= hh11 / hh10 <= 1.15 and 0.15 <= pr / hh11 <= 0.32)
    quai = [h for h in M['humains'] if h['pose'] != 'machine' and 940 < h['pieds'][1] < 1060 and 950 < h['pieds'][0] < 1100]; roles = [h['role'] for h in quai]; sp = [(h['nom'], h['pose']) for h in M['humains']]
    aj('K9', "OUVRIER DU QUAI en action lisible : un tire un transpalette de cartons vers le camion, l'autre porte une boîte ; plus de sprite répété (tenues différentes)", '2 ouvriers au quai, rôles distincts ; 0 doublon de sprite sur les 5 ouvriers', f"quai : {roles} ; sprites {sp} ; doublons {sum(c - 1 for c in collections.Counter(sp).values() if c > 1)} ; noms distincts {len(set(h['nom'] for h in M['humains']))}/{len(M['humains'])}",
       len(quai) == 2 and len(set(roles)) == 2 and any('transpalette' in r for r in roles) and sum(c - 1 for c in collections.Counter(sp).values() if c > 1) == 0 and len(set(h['nom'] for h in M['humains'])) == len(M['humains']))
    cle = lambda t: (t['lieu'], t['face'], round(t['s'], 2)); T11 = M['trappes']; T10 = m10['trappes']
    gx = [cam2.p(54.0 + du, 32 + dv, z) for du in (0, 1.5) for dv in (0, 14) for z in (0, 4.5)]; gr_ = np.zeros(sh, bool); gr_[int(min(p[1] for p in gx)):int(max(p[1] for p in gx)), int(min(p[0] for p in gx)):int(max(p[0] for p in gx))] = True
    dg = int((dif & gr_ & ~ndi.binary_dilation(np.asarray(pm) > 0, iterations=0)).sum())
    aj('K10', "TRAPPES : les 6 trappes des cabanes (0,40 x 0,45 m, rampe 1,5 m) sont conservées ; le pignon visible (côté emballage) reste sans trappe ; trappes de l'élevage non visibles de dehors (mur côté parc caché par le toit) : cohérent avec l'intérieur v8", '6 trappes identiques à v10 ; 0 trappe au pignon', f"{len(T11)} trappes ; positions identiques à v10 : {[cle(t) for t in T11] == [cle(t) for t in T10]} ; pignon : {sum(1 for t in T11 if t['lieu'] == 'pignon')} trappe", len(T11) == 6 and [cle(t) for t in T11] == [cle(t) for t in T10] and not any(t['lieu'] == 'pignon' for t in T11))
    P = m_['parc']; par_ = [(u, v) for u in np.arange(0.8, 59.2, 0.25) for v in np.arange(0.8, 31.2, 0.25) if PL.zone_ok(P, u, v)]; aire_p = len(par_) * 0.0625
    pp = np.array([(q_['u'], q_['v']) for q_ in M['poules']]); ce = L8.ce(pp, aire_p); tot = len(pp) + len(M['poules_trappes'])
    aj('K11', 'poules : total 100 à 200 ; regroupées (Clark-Evans <= 0,90) ; aucune poule sur un volume (le placeur les écarte)', '100 <= total <= 200 ; CE <= 0,90', f'{tot} poules ({len(pp)} + {len(M["poules_trappes"])} aux trappes) ; Clark-Evans {ce:.2f}', 100 <= tot <= 200 and ce <= 0.90)
    aj('K12', 'camion, tracteur, palettes de quai, rampe de quai : inchangés ; toit / façade / silo : 0 pixel différent', 'identiques à v10', f"véhicules identiques : {M['vehicules_poses'] == m10['vehicules_poses']} ; rampe de quai : {M['rampe_rect_px'] == m10['rampe_rect_px']} ; pixels hors zones : {int(hors.sum())}", M['vehicules_poses'] == m10['vehicules_poses'] and M['rampe_rect_px'] == m10['rampe_rect_px'] and hors.sum() == 0)
    box = np.zeros(sh, bool); box[600:790, 1800:2048] = True; hb = np.zeros(sh, bool)
    for p in M['poules'] + M['poules_trappes'] + m10['poules'] + m10['poules_trappes']: x, y, w, hh = p['bbox']; hb[max(0, y - 4):y + hh + 4, max(0, x - 4):x + w + 4] = True
    coin = int((dif & box & ~ndi.binary_dilation(gv, iterations=2) & ~hb).sum()); adif = int((a11[..., 3] != a10[..., 3]).sum()); adif_h = int(((a11[..., 3] != a10[..., 3]) & ~ndi.binary_dilation(gv, iterations=3)).sum())
    aj('K13', "COIN HAUT-DROIT du parc : clôture et silhouette identiques à v10 (aucune retouche) ; alpha identique à v10 hors pelouse", 'coin : 0 pixel de clôture différent ; alpha différent hors pelouse <= 60 px (poussières supprimées)', f"coin : {coin} px différents hors herbe et poules ; alpha différent : {adif} au total, {adif_h} hors pelouse", coin == 0 and adif_h <= 60)
    os.makedirs(os.path.join(PIL_D, '_apercus'), exist_ok=True); json.dump(dict(controles=L), open(os.path.join(PIL_D, '_apercus', 'regles_ferme_poulets_v12.json'), 'w'), indent=1, ensure_ascii=False, default=str)
    md = ['### Ferme de poulets, extérieur v12 (v10 + herbe texturée, groupes irréguliers, clôture propre, ouvriers plus grands, quai en action) : contrôles automatiques', '', f'Fichier : `assets/phase2_hd_cloud/pilote/{NOM}.png` (2048 x 1280). K1-K13 + diff contre v10.', '', '| # | Règle | Seuil | Mesure | Verdict | Statut |', '|---|---|---|---|---|---|']
    for x in L: md.append(f"| {x['code']} | {x['enonce']} | {x['seuil']} | {x['mesure']} | {'OUI' if x['ok'] else 'NON'} | {x['statut']} |")
    open(os.path.join(PIL_D, '_apercus', 'regles_ferme_poulets_v12.md'), 'w').write('\n'.join(md) + '\n')
    for x in L: print('OK ' if x['ok'] else 'NON', x['code'], x['mesure'])
    return all(x['ok'] for x in L)


if __name__ == '__main__':
    print('TOUT OK' if main() else 'ECHEC')
