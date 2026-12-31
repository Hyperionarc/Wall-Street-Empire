"""Équipements publics, génération v6 : hôpital 3×3 (48 × 48 m). B.fum[0] = centre du bandeau d'enseigne (le nom est écrit par le jeu).
Usage : python3 blender_publics_v6.py [--id hopital] [--samples 32] --out DIR"""
import argparse, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import blender_usines_v5 as U
import blender_ville_v6 as W6
import blender_boutiques_v6 as BO
import blender_iso_commun as C
import blender_bat_lib as L
S, Loc, FX, FY, bf = U.S, U.Loc, U.FX, U.FY, U.boite_f


def facade(B, M, F, W, z0, nf, hf, rng, lames, a=.6, b=None, dalle=True):   # étages de chambres : bandeaux de fenêtres, nez de dalle, brise-soleil verticaux colorés par groupes
    b = b or W - .6
    for k in range(nf):
        z = z0 + hf * k; U.bandeau_fen(B, M, F, a, b, z + .95, z + 2.75, rng, 1.35); bf(B, M.pierre5, F, -.05, W + .05, z - .12, z + .12, -.16, 0) if dalle else None
        u = a + .3
        while u < b - 1.2:
            n = rng.choice((2, 3, 3)); m = rng.choice(lames); [bf(B, m, F, u + .42 * i, u + .42 * i + .12, z + .7, z + 3.0, -.42, -.1) for i in range(n) if u + .42 * i < b - .2]; u += .42 * n + rng.choice((1.6, 2.6, 3.4))


def ambulance(B, M, x, y, r):   # véhicule de secours : fourgon blanc, bande jaune et rouge, rampe bleue
    q = Loc(B, x, y, r); U.fourgon(B, M, x, y, r, M.blanc); q.box(M.jaune6, -2.68, 1.3, -1.0, 1.0, .95, 1.2); q.box(M.rouge6, -2.69, 1.3, -1.01, 1.01, .78, .92); q.box(M.gyro, .35, .75, -.75, .75, 2.36, 2.52)


def panneau_h(B, M, F, u, z, t=1.0):   # panneau bleu à H blanc (signalisation hospitalière)
    bf(B, M.bleu6, F, u - t, u + t, z - t, z + t, -.22, -.02); k = t / 1.0; [bf(B, M.blanc, F, u + s * .5 * k - .13 * k, u + s * .5 * k + .13 * k, z - .65 * k, z + .65 * k, -.27, -.2) for s in (-1, 1)]; bf(B, M.blanc, F, u - .5 * k, u + .5 * k, z - .13 * k, z + .13 * k, -.27, -.2)


def hopital(B, M, rng):   # centre hospitalier : barre d'hospitalisation, aile de consultations sur socle de brique, hall vitré, urgences, héliport
    U.terrain(B, M, 24, 24, None, 1.6); U.entree(B, M, 24, 24, 8.5, 13.5, 1.6); hf = 3.5; V_, O_ = (M.lam_v, M.lam_v, M.lam_c), (M.lam_o, M.lam_o, M.lam_c)
    # barre d'hospitalisation
    x0, x1, y0, y1, hs = -21.6, 21.4, 8.4, 20.6, 4.4; W, D_ = x1 - x0, y1 - y0; H = hs + 4 * hf; A, D = FY(y0, x0), FX(x1, y0)
    U.murs(B, M, M.br_o, x0, x1, y0, y1, hs, M.pierre5, .5); B.cub(M.enduit_b, x0, x1, y0, y1, hs, H, 'zZ'); facade(B, M, A, W, hs, 4, hf, rng, V_, 17.4); facade(B, M, A, 12.0, hs + 2 * hf, 2, hf, rng, V_, .6, 11.4, False); facade(B, M, D, D_, hs, 4, hf, rng, V_); U.vitrage_atelier(B, M, D, 1.0, 5.0, 1.0, 3.4, rng, -.04); U.vitrage_atelier(B, M, D, 6.6, 11.2, 1.0, 3.4, rng, -.04)
    U.plat(B, M, M.enduit_b, x0, x1, y0, y1, H, .9, M.memb_c, M.t_gris)
    # circulation verticale vitrée, au croisement des deux ailes
    cx0, cx1, cy = -9.4, -4.6, 6.6; B.cub(M.t_gris, cx0, cx1, cy, y0 + 3, 0, H + 3.0, 'zZ'); W6.rideau_verre(B, M, FY(cy, cx0), cx1 - cx0, 8.2, H + 2.2, 1.6, hf, None, M.galva, M.t_gris, rng); W6.rideau_verre(B, M, FX(cx1, cy), y0 - cy, 8.2, H + 2.2, 1.8, hf, None, M.galva, M.t_gris, rng); U.plat(B, M, M.t_gris, cx0, cx1, cy, y0 + 3, H + 3.0, .4, M.memb_c); panneau_h(B, M, FY(cy, cx0), 2.4, H + 1.1, 1.15)
    # aile de consultations
    ax0, ax1, ay0, h2 = -21.6, -10.4, -8.6, 4.4 + 2 * hf; w, d = ax1 - ax0, y0 - ay0; P, Q = FY(ay0, ax0), FX(ax1, ay0); U.murs(B, M, M.br_o, ax0, ax1, ay0, y0, hs, M.pierre5, .5); B.cub(M.enduit_b, ax0, ax1, ay0, y0, hs, h2, 'zZ')
    facade(B, M, P, w, hs, 2, hf, rng, O_); facade(B, M, Q, d, hs, 2, hf, rng, O_, .6, d - 2.2); [U.vitrage_atelier(B, M, P, .9 + 3.4 * i, 3.4 + 3.4 * i, 1.0, 3.5, rng, -.04) for i in range(3)]; [U.vitrage_atelier(B, M, Q, .9 + 3.4 * i, 3.4 + 3.4 * i, 1.0, 3.5, rng, -.04) for i in range(2)]
    U.plat(B, M, M.enduit_b, ax0, ax1, ay0, y0, h2, 1.0, M.memb_c, M.t_gris)   # toit-terrasse planté
    B.cub(M.gazon, ax0 + .7, ax1 - .7, ay0 + .7, ay0 + 9.0, h2, h2 + .3); B.cub(M.lames5, ax0 + 3.4, ax1 - 3.4, ay0 + 1.6, ay0 + 8.6, h2 + .3, h2 + .4); [W6.plante(B, M, x, y, h2 + .35, rng) for x in (ax0 + 1.5, ax1 - 1.5) for y in [ay0 + 1.4 + .85 * k for k in range(9)]]; [B.cub(M.bois5, ax0 + 4.4, ax1 - 4.4, ay0 + 2.6 + 2.4 * k, ay0 + 3.1 + 2.4 * k, h2 + .75, h2 + .85) for k in range(3)]; [B.cub(M.gris_f, x, x + .12, ay0 + 2.65 + 2.4 * k, ay0 + 3.05 + 2.4 * k, h2 + .4, h2 + .75) for k in range(3) for x in (ax0 + 4.6, ax1 - 4.75)]
    U.solaire(B, M, ax0 + 1, ax1 - 1, ay0 + 10.2, y0 - 1.0, h2, 2.0)
    # hall d'accueil vitré à toit de bois débordant
    hx0, hx1, hy0, hh = -10.3, 5.6, .6, 6.6; G, K = FY(hy0, hx0), FX(hx1, hy0); BO.salle(B, M, hx0, hx1, hy0, y0, hh, M.parq, M.creme); B.cub(M.bois_c, -4.6, 1.2, 4.6, 5.6, .12, 1.25); [B.cub(M.tis_b, hx0 + 1.4 + 1.5 * i, hx0 + 2.3 + 1.5 * i, 2.6, 3.4, .12, .75) for i in range(3)]; [B.cub(M.tis_b, 1.9 + 1.4 * i, 2.8 + 1.4 * i, 2.6, 3.4, .12, .75) for i in range(2)]; BO.bac(B, M, hx1 - .9, 1.6, rng, .4, .12, True)
    BO.vitre(B, M, G, 0, 6.0, .12, hh, 2.0, M.galva, .1, (3.3,)); BO.vitre(B, M, G, 10.0, hx1 - hx0, .12, hh, 2.0, M.galva, .1, (3.3,)); BO.vitre(B, M, G, 6.0, 10.0, .12, 3.3, 1.33, M.gris_f, .13); BO.vitre(B, M, G, 6.0, 10.0, 3.3, hh, 2.0, M.galva, .1); BO.vitre(B, M, K, 0, y0 - hy0, .12, hh, 2.0, M.galva, .1, (3.3,))
    B.cub(M.lames5, hx0, hx1 + 1.4, hy0 - 3.4, y0, hh + .25, hh + 2.15); B.cub(M.memb_c, hx0 + .1, hx1 + 1.2, hy0 - 3.2, y0, hh + 2.15, hh + 2.2); [B.cyl(M.galva, x, hy0 - 2.7, .02, hh + .25, .14, 12) for x in (-8.6, -3.4, 1.8, 6.2)]; BO.enseigne(B, M, FY(hy0 - 3.4, hx0), 2.0, 15.2, hh + .02, hh + 2.98, M.bleu6, -.2); U.lanterneaux(B, M, hx0 + 1, hx1 - 1, 1.6, 6.0, hh + 2.2, 4, 1, 2.0, 1.4)
    # urgences : volume bas, auvent, ambulances à quai
    ux0, ux1, uy0, uh = 9.0, 21.4, 1.4, 4.6; E, R = FY(uy0, ux0), FX(ux1, uy0); U.murs(B, M, M.br_o, ux0, ux1, uy0, y0, uh, M.pierre5, .4); U.plat(B, M, M.br_o, ux0, ux1, uy0, y0, uh, .6, M.memb_c, M.t_gris); BO.vitre(B, M, E, 4.2, 8.2, .1, 3.2, 1.33, M.gris_f, .12); bf(B, M.v_allumee, E, 4.2, 8.2, .1, 3.2, -.02, .02); [U.vitrage_atelier(B, M, F, a, b, 1.0, 3.2, rng, -.04) for F, a, b in ((E, .8, 3.4), (E, 9.0, 11.6), (R, 1.0, 5.6))]
    B.cub(M.blanc, ux0 + .8, ux1 - .6, uy0 - 5.4, uy0, 3.7, 4.15); B.cub(M.rouge6, ux0 + .78, ux1 - .58, uy0 - 5.44, uy0 - 5.38, 3.74, 4.11); B.cub(M.rouge6, ux1 - .62, ux1 - .56, uy0 - 5.4, uy0, 3.74, 4.11); [B.cyl(M.galva, x, uy0 - 4.9, 0, 3.7, .13, 12) for x in (ux0 + 1.4, ux0 + 6.2, ux1 - 1.2)]
    ambulance(B, M, 12.7, -3.2, 1); ambulance(B, M, 17.6, -3.4, 3); [U.cta(B, M, 11.6 + 4.6 * i, 5.2, uh, 3.2, 1.8, 1.5) for i in range(2)]
    # toiture de la barre : héliport surélevé, locaux techniques
    px, py, r = 13.6, 14.5, 5.7; z = H + 2.3; [B.barre(M.galva, (px + a, py + b, H), (px + a * .9, py + b * .9, z), .28) for a in (-4.0, 4.0) for b in (-4.0, 4.0)]; [B.barre(M.galva, (px - 4, py + b, H + .2), (px + 4, py + b, z - .1), .14) for b in (-4, 4)]; B.cyl(M.t_gris, px, py, z, z + .35, r, 40); B.cyl(M.helip, px, py, z + .35, z + .38, r - .15, 40)
    B.cyl(M.blanc, px, py, z + .38, z + .395, r - .7, 40); B.cyl(M.helip, px, py, z + .395, z + .41, r - 1.05, 40); zt = z + .41; [B.cub(M.blanc, px + s * 1.35 - .32, px + s * 1.35 + .32, py - 2.1, py + 2.1, zt, zt + .02) for s in (-1, 1)]; B.cub(M.blanc, px - 1.03, px + 1.03, py - .32, py + .32, zt, zt + .02)
    B.cub(M.t_gris, 2.4, 6.4, 15.6, 20.0, H, z + 2.6, 'zZ'); U.plat(B, M, M.t_gris, 2.4, 6.4, 15.6, 20.0, z + 2.6, .25, M.memb_c); B.cub(M.t_gris, 6.4, 8.6, 16.6, 18.4, z, z + .3); [B.barre(M.galva, (6.4, y, z + 1.3), (8.4, y, z + 1.3), .07) for y in (16.7, 18.3)]
    [U.cta(B, M, -17.6 + 5.0 * i, 16.4, H, 3.6, 2.0, 1.7) for i in range(3)]; U.solaire(B, M, -20.4, -11.0, 9.8, 14.2, H, 2.0); [W6.ventouse(B, M, -2.0 + 1.1 * i, 18.6, H, 1.8) for i in range(3)]
    # parvis, jardin, parking
    B.cub(M.dalle, -9.4, 7.4, -13.4, .5, 0, .09); B.cub(M.dalle, -4.4, -.2, -22.4, -13.4, 0, .09); U.massif(B, M, rng, -21.8, -10.6, -21.8, -10.2, 0)
    [U.arbre(B, M, x, y, h, h * .29, rng) for x, y, h in ((-19.6, -19.4, 5.4), (-14.6, -20.0, 4.8), (-18.4, -13.6, 5.0), (-12.8, -13.0, 4.6), (-7.0, -19.8, 4.6), (22.6, -8.0, 4.4), (22.6, 4.0, 4.4), (22.6, 14.0, 4.4), (22.6, -20.0, 4.4))]
    [W6.plante(B, M, rng.uniform(-21, -11.4), rng.uniform(-21, -11), .18, rng) for _ in range(16)]; [U.massif(B, M, rng, x, x + 3.0, -11.6, -9.2, 1, 4.2) for x in (-8.6, 3.6)]; [(B.cub(M.bois5, x, x + 2.4, y, y + .5, .5, .58), [B.cub(M.gris_f, x + a, x + a + .12, y + .05, y + .45, .09, .5) for a in (.2, 2.08)]) for x, y in ((-7.6, -6.6), (3.6, -6.6), (-7.6, -14.8))]
    U.places(B, M, rng, 14.0, -21.8, 3, 1, 1); U.places(B, M, rng, 14.0, -13.4, 3, 1, 1, 2.6, 4.6); U.bande(B, M.pb, 11.0, 11.15, -20.0, -17.0); U.bande(B, M.pb, 11.0, 11.15, -14.0, -11.0); U.massif(B, M, rng, 1.0, 7.6, -21.6, -15.4, 2, 4.4)


LOTS = {'hopital': (3, 3, hopital, 412)}

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--id', default=''); ap.add_argument('--ppc', type=int, default=0); ap.add_argument('--samples', type=int, default=32); ap.add_argument('--out', default='/tmp/pub'); a = ap.parse_args(); os.makedirs(a.out, exist_ok=True); U.CAT.update(LOTS); base = U.matieres
    def mat7():
        M = W6.plus(base()); M.vitre = S('vitre6', (.55, .66, .70), .06, alpha=.20, bevel=0); M.led = S('led6', (1, .93, .80), .5, emission=((1.0, .88, .70), 5.0), bevel=0); M.creme = S('creme6', (.70, .64, .52), .85, bevel=0); M.parq = L.mat_lames('parq6', (.46, .31, .18), (.40, .26, .15), .18); M.bois_c = S('boisc6', (.52, .37, .22), .6)
        M.enduit_b = L.mat_enduit('endb7', (.71, .69, .64), (.66, .64, .59), rug=.85, salete=.14); M.lam_v = S('lamv7', (.13, .27, .22), .55, bevel=0); M.lam_o = S('lamo7', (.50, .30, .11), .55, bevel=0); M.lam_c = S('lamc7', (.60, .57, .50), .55, bevel=0); M.tis_b = S('tisb7', (.09, .19, .34), .8, bevel=0)
        M.rouge6 = S('rou7', (.50, .045, .035), .5, bevel=0); M.jaune6 = S('jau7', (.74, .60, .06), .5, bevel=0); M.gyro = S('gyr7', (.04, .16, .60), .3, emission=((.05, .25, 1.0), 1.2), bevel=0); M.bleu6 = S('ble7', (.02, .10, .36), .5, bevel=0); M.helip = S('hel7', (.17, .24, .22), .85, bevel=0); return M
    U.matieres = mat7
    for i in (a.id.split(',') if a.id else list(LOTS)):
        try: U.rendre(i, a.ppc, a.samples, a.out)
        except Exception as e:
            import traceback; print('ERREUR', i, repr(e)); traceback.print_exc()
