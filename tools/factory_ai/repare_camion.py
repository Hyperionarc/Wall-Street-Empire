#!/usr/bin/env python3
"""Répare le sprite du camion de ramassage (v4) : le toit de la benne manquait (transparent, et coupé par le haut de l'image) et le bord avait des pixels semi-transparents à l'intérieur de la silhouette.
Écrit pilote/vehicules/camion_betail_plein.png + .json (nouveau nom ; l'original reste intact pour les autres fermes)."""
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as ndi
VD = '/home/user/U2/assets/phase2_hd_cloud/pilote/vehicules'; PAD = 90
P1, P2, P3 = (222, 182), (408, 286), (918, 40)                          # coins du toit de la benne (mesurés sur les arêtes claires du sprite) ; le 4e sort de l'image (y < 0)


def main():
    im = Image.open(os.path.join(VD, 'camion_betail.png')).convert('RGBA'); W, H = im.size
    big = Image.new('RGBA', (W, H + PAD), (0, 0, 0, 0)); big.alpha_composite(im, (0, PAD))
    P4 = (P1[0] + P3[0] - P2[0], P1[1] + P3[1] - P2[1]); pts = [(x, y + PAD) for x, y in (P1, P2, P3, P4)]
    yy, xx = np.mgrid[0:H + PAD, 0:W]
    roof = Image.new('L', big.size, 0); ImageDraw.Draw(roof).polygon(pts, fill=255); rm = np.asarray(roof) > 0
    t = np.clip((xx - 220) / 700.0, 0, 1)                                   # léger dégradé le long de la benne (clair côté cabine)
    col = np.stack([228 - 14 * t, 229 - 14 * t, 231 - 13 * t], -1)
    rng = np.random.RandomState(5); bruit = ndi.gaussian_filter(rng.randn(*rm.shape), 2.0) * 5
    toit = np.dstack([np.clip(col + bruit[..., None], 0, 255), np.where(rm, 255, 0)]).astype('uint8')
    base = Image.fromarray(toit, 'RGBA'); base.alpha_composite(big); out = np.asarray(base).copy()
    # cabine : le coin avant droit (montant de pare-brise, panneau crème) manque : fermeture morphologique locale (disque r = 20) puis remplissage par le pixel opaque voisin
    # cabine : le panneau crème de la face avant (entre le pare-brise et la calandre) et le montant droit manquent (le détourage d'origine les a pris pour le fond) : polygone mesuré, rempli de la couleur crème de la cabine
    a0 = out[..., 3] > 200
    quad = [(30, 462), (205, 445), (194, 560), (180, 592), (148, 619), (44, 534), (27, 512)]
    qm = Image.new('L', big.size, 0); ImageDraw.Draw(qm).polygon([(x, y + PAD) for x, y in quad], fill=255); nouveau = (np.asarray(qm) > 0) & ~a0
    ref = out[PAD + 330:PAD + 380, 120:260, :3].reshape(-1, 3).astype(float); creme = np.median(ref[ref.sum(1) > 600], axis=0)     # crème du toit de cabine
    bruit2 = ndi.gaussian_filter(np.random.RandomState(9).randn(*a0.shape), 2.0) * 3; degr = np.clip((yy - (PAD + 450)) / 180.0, 0, 1) * 14
    for c in range(3): out[..., c] = np.where(nouveau, np.clip(creme[c] - 4 - degr + bruit2, 0, 255), out[..., c])
    out[nouveau, 3] = 255
    al = out[..., 3]; sol = ndi.binary_fill_holes(al > 40)
    interieur = ndi.binary_erosion(sol, iterations=2)
    out[interieur, 3] = 255
    # trous de teinte : pixels intérieurs devenus opaques sans couleur (alpha 0 avant) -> couleur du voisin opaque le plus proche
    sans = interieur & (np.asarray(base)[..., 3] < 20) & ~nouveau
    if sans.any():
        idx = ndi.distance_transform_edt(~(np.asarray(base)[..., 3] > 200), return_indices=True)[1]
        for c in range(3): out[..., c] = np.where(sans, out[idx[0], idx[1], c], out[..., c])
    res = Image.fromarray(out, 'RGBA'); res.save(os.path.join(VD, 'camion_betail_plein.png'))
    M = json.load(open(os.path.join(VD, 'camion_betail.json'))); M['nom'] = 'camion_betail_plein'; M['taille'] = [W, H + PAD]; M['ancre_sol'] = [M['ancre_sol'][0], M['ancre_sol'][1] + PAD]
    M['gabarit_box'] = [M['gabarit_box'][0], M['gabarit_box'][1] + PAD, M['gabarit_box'][2], M['gabarit_box'][3] + PAD]; M['repare'] = 'toit de benne reconstruit (coins %s), intérieur opaque' % (str(pts))
    json.dump(M, open(os.path.join(VD, 'camion_betail_plein.json'), 'w'), indent=1)
    bg = Image.new('RGBA', res.size, (255, 0, 255, 255)); bg.alpha_composite(res); bg.convert('RGB').save('/tmp/claude-0/s/008671911035/scratchpad/truck_plein.png')
    print(res.size, int(rm.sum()))


if __name__ == '__main__':
    main()
