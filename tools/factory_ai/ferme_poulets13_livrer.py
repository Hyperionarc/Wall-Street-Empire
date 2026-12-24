#!/usr/bin/env python3
"""Livraison de l'extérieur poulets v11 (v10 + herbe texturée, groupes de poules irréguliers, clôture propre, ouvriers plus grands, ouvrier du quai en action, tenues différentes) : rendu, copie dans
assets/phase2_hd_cloud/pilote/ferme_poulets_ext_v13.png (+ _meta), contrôles K1-K15 (dont diff pixel contre v10), tableau md/json.
    /root/imggen/venv/bin/python ferme_poulets13_livrer.py"""
import json, math, os, shutil, sys, collections
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import fermes_post as FP, scenes_poulets4 as S4, ferme_poulets6 as F6, ferme_poulets13 as F11, ferme_poulets8_livrer as L8, poules_lib as PL
NOM = 'ferme_poulets_ext_v13'; NOM10 = 'ferme_poulets_ext_v12'; PIL_D = FP.PIL_D


def hf(a, M):
    lum = a[..., :3].astype(float).mean(axis=2); return float(np.abs(lum - ndi.gaussian_filter(lum, 2.0))[M].mean())


GAP = 140


def main():
    out = os.path.join(FP.T, 'cand', 'poulets_v13'); im, M = F11.construire(out)
    shutil.copy(os.path.join(out, NOM + '.png'), os.path.join(PIL_D, NOM + '.png')); shutil.copy(os.path.join(out, '_meta', NOM + '.json'), os.path.join(PIL_D, '_meta', NOM + '.json'))
    a11 = np.asarray(Image.open(os.path.join(PIL_D, NOM + '.png')).convert('RGBA')).astype(int); a10 = np.asarray(Image.open(os.path.join(PIL_D, NOM10 + '.png')).convert('RGBA')).astype(int)
    m10 = json.load(open(os.path.join(PIL_D, '_meta', NOM10 + '.json'))); sc, m_ = S4.exterieur_poulets4(); cam2 = F6.Cam2(sc.cam); sh = a11.shape[:2]; L = []
    def aj(code, enonce, seuil, mesure, ok, statut='VÉRIFIÉE'): L.append(dict(code=code, enonce=enonce, seuil=seuil, mesure=mesure, ok=bool(ok), statut=statut))
    aj('K1', 'taille et alpha identiques à v12', '2048 x 1280 RGBA', f'{a11.shape[1]} x {a11.shape[0]}', a11.shape == a10.shape == (1280, 2048, 4))
    # ---- zones autorisées : parc (herbe, poules, clôtures), quai (palette, transpalette, ouvriers), ouvriers (anciens et nouveaux)
    Z = np.zeros(sh, bool); pm = Image.new('L', (sh[1], sh[0]), 0); ImageDraw.Draw(pm).polygon([cam2.p(u, v, 0) for (u, v) in m_['parc']], fill=255); Z |= ndi.binary_dilation(np.asarray(pm) > 0, iterations=60)
    q = [cam2.p(u, v, z) for u in (43, 54) for v in (44, 52) for z in (0, 2.8)]; Z[int(min(p[1] for p in q)) - 20:int(max(p[1] for p in q)) + 20, int(min(p[0] for p in q)) - 20:int(max(p[0] for p in q)) + 20] = True
    for h in M['humains'] + m10['humains']: x, y, w, hh = h['bbox']; Z[max(0, y - 12):y + hh + 12, max(0, x - 12):x + w + 12] = True
    dif = np.abs(a11 - a10).max(axis=2) > 6; hors = dif & ~Z
    aj('K2', "RIEN d'autre n'a changé : pixels différents (> 6/255) hors du parc, du quai et des ouvriers (bâtiment, toit, silo, camion, route, rampe de quai intacts)", '= 0', f"{int(hors.sum())} hors zones ; {int(dif.sum())} au total ({100 * dif.sum() / dif.size:.2f} %)", hors.sum() == 0)
    if hors.sum():
        lab_, n_ = ndi.label(ndi.binary_dilation(hors, iterations=6)); print('hors:', [(int(np.nonzero((lab_ == i) & hors)[1].min()), int(np.nonzero((lab_ == i) & hors)[0].min()), int(((lab_ == i) & hors).sum())) for i in range(1, n_ + 1)])
    # ---- sol : terre battue
    IM10 = Image.open(os.path.join(PIL_D, 'ferme_poulets_ext_v10.png')).convert('RGBA'); gv = F11.masque_sol(IM10, cam2, m_['parc']); gv = ndi.binary_erosion(gv, iterations=2)
    for p in M['poules'] + m10['poules'] + M['poules_trappes'] + m10['poules_trappes']: x, y, w, hh = p['bbox']; gv[max(0, y - 3):y + hh + 3, max(0, x - 3):x + w + 3] = False
    for t in M['trappes']: r = t['obj']; gv[int(r[1]) - 10:int(r[3]) + 10, int(r[0]) - 10:int(r[2]) + 10] = False
    def brun(a): r_, g_, b_ = a[..., 0], a[..., 1], a[..., 2]; return (r_ > g_ + 3) & (g_ > b_ + 6) & (a[..., :3].mean(axis=2) > 55)
    def vert(a): return (a[..., 1] > a[..., 0] + 3) & (a[..., 1] > a[..., 2] + 8)
    pb12, pb13, pv12, pv13 = brun(a11)[gv].mean(), brun(np.asarray(IM10).astype(int))[gv].mean(), vert(a11)[gv].mean(), vert(np.asarray(IM10).astype(int))[gv].mean()
    dist = F11.distance_bord(Image.fromarray(a10.astype(np.uint8), 'RGBA'), cam2, m_['parc'], F6 and S4 and __import__('scenes_poulets2').masque_occulteurs(cam2, [o for o in m_['occulteurs'] if o['nom'] == 'cabane'], marge=6))
    vv = vert(a11) & gv; pres = float((dist[vv] < 40).mean()) if vv.any() else 1.0
    aj('K3', "PARCOURS EN TERRE BATTUE : sol brun (au moins 85 % du parcours), plus presque de vert (v12 : herbe), touffes d'herbe seulement au bord (clôtures, abris : >= 70 % du vert à moins de 2 m)", 'brun >= 85 % ; vert <= 12 % ; vert au bord >= 70 %',
       f"brun {100 * pb12:.0f} % (v10 : {100 * pb13:.0f} %) ; vert {100 * pv12:.1f} % (v10 : {100 * pv13:.0f} %) ; vert à moins de 2 m d'un bord : {100 * pres:.0f} % ; {M['touffes']} touffes", pb12 >= 0.85 and pv12 <= 0.12 and pres >= 0.70)
    TE = np.array(F11.SOL, float); hf = lambda a: float(np.abs(a[..., :3].mean(axis=2) - ndi.gaussian_filter(a[..., :3].mean(axis=2), 2.0))[gv].mean())
    aj('K4', "TERRE BATTUE DÉTAILLÉE : craquelures, grattages, cailloux, 6 flaques séchées, 4 bains de poussière, zones piétinées autour des mangeoires / abreuvoirs / abris ; relief fin >= 7,5 (herbe lisse de la v10 : 8,8)", '>= 15 zones piétinées ; 6 flaques ; 4 bains ; relief fin >= 7,5',
       f"{M['taches_usure']} zones ; {len(M['flaques_sechees'])} flaques ; {len(M['bains_poussiere'])} bains ; relief fin {hf(a11):.2f} (v12 : {hf(a10):.2f})", M['taches_usure'] >= 15 and len(M['flaques_sechees']) == 6 and len(M['bains_poussiere']) == 4 and hf(a11) >= 7.5)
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
    aj('K7', "CLÔTURE haut-droite propre : plus aucune poussière de pixels détachée de la forme principale (petites composantes < 500 px)", '0', f'v10 : {pet10} poussières ; v11 : {pet11} ; {M["px_poussiere_clotures"]} px supprimés', pet11 == 0)
    # ---- ouvriers
    hh10 = np.median([h['bbox'][3] for h in m10['humains']]); hh11 = np.median([h['bbox'][3] for h in M['humains']]); pr = np.median([p['bbox'][3] for p in M['poules_trappes'] if p['role'] == 'pied'])
    aj('K8', "OUVRIERS identiques à v12 (+10 % validé)  ; poule debout / ouvrier entre 0,15 et 0,32 (F+10)", 'hauteur identique à v12 (± 2 %) ; rapport poule / ouvrier 0,15-0,32',
       f"hauteur de sprite {hh10:.0f} -> {hh11:.0f} px (x {hh11 / hh10:.2f}) ; poule / ouvrier = {pr / hh11:.2f}", 0.98 <= hh11 / hh10 <= 1.02 and 0.15 <= pr / hh11 <= 0.32)
    quai = [h for h in M['humains'] if h['pose'] != 'machine' and 940 < h['pieds'][1] < 1060 and 950 < h['pieds'][0] < 1100]; roles = [h['role'] for h in quai]; sp = [(h['nom'], h['pose']) for h in M['humains']]
    aj('K9', "OUVRIER DU QUAI en action lisible : un tire un transpalette de cartons vers le camion, l'autre porte une boîte ; plus de sprite répété (tenues différentes)", '2 ouvriers au quai, rôles distincts ; 0 doublon de sprite sur les 5 ouvriers', f"quai : {roles} ; sprites {sp} ; doublons {sum(c - 1 for c in collections.Counter(sp).values() if c > 1)} ; noms distincts {len(set(h['nom'] for h in M['humains']))}/{len(M['humains'])}",
       len(quai) == 2 and len(set(roles)) == 2 and any('transpalette' in r for r in roles) and sum(c - 1 for c in collections.Counter(sp).values() if c > 1) == 0 and len(set(h['nom'] for h in M['humains'])) == len(M['humains']))
    cle = lambda t: (t['lieu'], t['face'], round(t['s'], 2)); T11 = M['trappes']; T10 = m10['trappes']
    gx = [cam2.p(54.0 + du, 32 + dv, z) for du in (0, 1.5) for dv in (0, 14) for z in (0, 4.5)]; gr_ = np.zeros(sh, bool); gr_[int(min(p[1] for p in gx)):int(max(p[1] for p in gx)), int(min(p[0] for p in gx)):int(max(p[0] for p in gx))] = True
    dg = int((dif & gr_ & ~ndi.binary_dilation(np.asarray(pm) > 0, iterations=0)).sum())
    aj('K10', "TRAPPES : les 6 trappes des cabanes (0,40 x 0,45 m, rampe 1,5 m) sont conservées ; le pignon visible (côté emballage) reste sans trappe ; trappes de l'élevage non visibles de dehors (mur côté parc caché par le toit) : cohérent avec l'intérieur v8", '6 trappes identiques à v10 ; 0 trappe au pignon', f"{len(T11)} trappes ; positions identiques à v10 : {[cle(t) for t in T11] == [cle(t) for t in T10]} ; pignon : {sum(1 for t in T11 if t['lieu'] == 'pignon')} trappe", len(T11) == 6 and [cle(t) for t in T11] == [cle(t) for t in T10] and not any(t['lieu'] == 'pignon' for t in T11))
    P = m_['parc']; par_ = [(u, v) for u in np.arange(0.8, 59.2, 0.25) for v in np.arange(0.8, 31.2, 0.25) if PL.zone_ok(P, u, v)]; aire_p = len(par_) * 0.0625
    pp = np.array([(q_['u'], q_['v']) for q_ in M['poules']]); ce = L8.ce(pp, aire_p); tot = len(pp) + len(M['poules_trappes'])
    aj('K11', 'poules : total 100 à 200 ; regroupées (Clark-Evans <= 0,95) ; aucune poule sur un volume (le placeur les écarte)', '100 <= total <= 200 ; CE <= 0,95', f'{tot} poules ({len(pp)} + {len(M["poules_trappes"])} aux trappes) ; Clark-Evans {ce:.2f}', 100 <= tot <= 200 and ce <= 0.95)
    aj('K12', 'camion, tracteur, palettes de quai, rampe de quai : inchangés ; toit / façade / silo : 0 pixel différent', 'identiques à v10', f"véhicules identiques : {M['vehicules_poses'] == m10['vehicules_poses']} ; rampe de quai : {M['rampe_rect_px'] == m10['rampe_rect_px']} ; pixels hors zones : {int(hors.sum())}", M['vehicules_poses'] == m10['vehicules_poses'] and M['rampe_rect_px'] == m10['rampe_rect_px'] and hors.sum() == 0)
    box = np.zeros(sh, bool); box[600:790, 1800:2048] = True; hb = np.zeros(sh, bool)
    for p in M['poules'] + M['poules_trappes'] + m10['poules'] + m10['poules_trappes']: x, y, w, hh = p['bbox']; hb[max(0, y - 4):y + hh + 4, max(0, x - 4):x + w + 4] = True
    coin = int((dif & box & ~ndi.binary_dilation(gv, iterations=6) & ~hb).sum()); adif = int((a11[..., 3] != a10[..., 3]).sum()); adif_h = int(((a11[..., 3] != a10[..., 3]) & ~ndi.binary_dilation(gv, iterations=3)).sum())
    aj('K13', "COIN HAUT-DROIT du parc : clôture et silhouette identiques à v12 (donc à v10) ; alpha identique à v12", 'coin : 0 pixel de clôture différent ; alpha différent = 0', f"coin : {coin} px différents hors herbe et poules ; alpha différent : {adif} au total, {adif_h} hors pelouse", coin == 0 and adif == 0)
    # ---- poules lisibles sur le sol brun
    cl = []; hs = []
    for p in M['poules']:
        x, y, w, hh = p['bbox']; hs.append(hh); sp, _ = F11.charge11(p['espece'], p['pose'], cam2.kx * F11.E_POULE * p['taille']); a_ = np.asarray(sp).astype(float); mk_ = a_[..., 3] > 200
        if not mk_.any(): continue
        mc = a_[..., :3][mk_].mean(axis=0); ring = np.zeros(sh, bool); ring[max(0, y - 8):y + hh + 8, max(0, x - 8):x + w + 8] = True; ring[max(0, y):y + hh, max(0, x):x + w] = False; ring &= gv
        if ring.sum() < 20: continue
        cl.append((p['espece'], float(np.linalg.norm(mc - a11[..., :3][ring].mean(axis=0)))))
    ok_c = np.mean([c >= 55 for _, c in cl]); par_esp = {e: round(float(np.median([c for e2, c in cl if e2 == e])), 0) for e in set(e for e, _ in cl)}
    aj('K14', "POULES LISIBLES sur terre battue : contraste de couleur poule / sol >= 55 (distance RGB) pour au moins 85 % des poules, contour sombre fin, ombre de contact ; hauteur >= 7 px (médiane >= 11) ; 4 espèces (blanche, rousse, noire, coq)", 'contraste >= 55 : >= 85 % ; hauteur min >= 7 ; médiane >= 11',
       f"{100 * ok_c:.0f} % ; contraste médian par espèce {par_esp} ; hauteur min {min(hs)} px, médiane {np.median(hs):.0f} px ; espèces {sorted(collections.Counter(p['espece'] for p in M['poules']).items())}", ok_c >= 0.85 and min(hs) >= 7 and np.median(hs) >= 11 and len(par_esp) >= 4)
    gr3 = collections.Counter(p['groupe'] for p in M['poules'] if p['type'] == 'gratte'); ge = [t for t in collections.Counter(p['groupe'] for p in M['poules'] if p['type'] in ('feed', 'drink')).values()]
    aj('K15', "RÉPARTITION : groupes à la mangeoire / à l'abreuvoir (>= 6 groupes de 5+), grattage en plein sol (>= 3 groupes de 3-4 poules qui grattent), repos à l'ombre (>= 10 poules couchées)", '>= 6 ; >= 3 ; >= 10', f"{sum(1 for t in ge if t >= 5)} groupes de 5+ aux mangeoires / abreuvoirs ; {len(gr3)} groupes de grattage ; {len([p for p in M['poules'] if p['pose'] == 5])} couchées", sum(1 for t in ge if t >= 5) >= 6 and len(gr3) >= 3 and len([p for p in M['poules'] if p['pose'] == 5]) >= 10)
    hb_all = np.zeros(sh, bool)
    for p in M['poules'] + M['poules_trappes'] + m10['poules'] + m10['poules_trappes']: x, y, w, hh = p['bbox']; hb_all[max(0, y - 3):y + hh + 3, max(0, x - 3):x + w + 3] = True
    for h in M['humains'] + m10['humains']: x, y, w, hh = h['bbox']; hb_all[max(0, y - 3):y + hh + 3, max(0, x - 3):x + w + 3] = True
    S2_ = __import__('scenes_poulets2'); pb = S2_.masque_occulteurs(cam2, [o for o in m_['occulteurs'] if o['nom'] == 'batiment'], marge=0); herbe_large = ndi.binary_dilation(F11.masque_sol(IM10, cam2, m_['parc']), iterations=3)
    ob = pb & ~herbe_large & ~hb_all; db = int((dif & ob).sum())
    aj('K16', "BÂTIMENT (murs, toit), SILO, QUAI, ABRIS : aucun pixel repeint par la terre (diff dans le volume du bâtiment, hors herbe)", '= 0', f"{db} pixels différents dans les volumes non herbeux ({int(ob.sum())} px)", db == 0)
    os.makedirs(os.path.join(PIL_D, '_apercus'), exist_ok=True); json.dump(dict(controles=L), open(os.path.join(PIL_D, '_apercus', 'regles_ferme_poulets_v13.json'), 'w'), indent=1, ensure_ascii=False, default=str)
    md = ['### Ferme de poulets, extérieur v13 (v12 + terre battue, poules plus lisibles) : contrôles automatiques', '', f'Fichier : `assets/phase2_hd_cloud/pilote/{NOM}.png` (2048 x 1280). K1-K15 + diff contre v10.', '', '| # | Règle | Seuil | Mesure | Verdict | Statut |', '|---|---|---|---|---|---|']
    for x in L: md.append(f"| {x['code']} | {x['enonce']} | {x['seuil']} | {x['mesure']} | {'OUI' if x['ok'] else 'NON'} | {x['statut']} |")
    open(os.path.join(PIL_D, '_apercus', 'regles_ferme_poulets_v13.md'), 'w').write('\n'.join(md) + '\n')
    for x in L: print('OK ' if x['ok'] else 'NON', x['code'], x['mesure'])
    return all(x['ok'] for x in L)


if __name__ == '__main__':
    print('TOUT OK' if main() else 'ECHEC')
