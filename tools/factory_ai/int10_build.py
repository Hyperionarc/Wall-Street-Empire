#!/usr/bin/env python3
"""Interieur cochons v5 : decor de vie + ~110 porcs en 12 enclos + 7 humains en action. Sorties : <sortie>/ferme_cochons_int_v5.png (+ _sans_porcs_ni_humains.png, _meta/*.json)."""
import json, os, random, sys
import numpy as np
from PIL import Image
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import ouvertures_porcs as OV, int10_scene as S, int10_pigs as IP, int5_render as IR, scenes_porcs3_int as SI
NOM = 'ferme_cochons_int_v10'; GRAINE_DECOR = 5; GRAINE = 11
T3 = os.path.join(ICI, 'travail', 'v3', 'int_v10')


def composer(sortie=T3):
    os.makedirs(os.path.join(sortie, '_meta'), exist_ok=True)
    sc, cam, cs, im, rng = S.decor(GRAINE_DECOR); rnd = random.Random(GRAINE)
    im.save(os.path.join(sortie, NOM + '_decor_seul.png'), compress_level=3)
    plan = S.porcs(cam, cs, rnd); items = IP.porcs_items(cam, plan, rnd); occ = IP.occulteurs(cam)
    act, J = S.acteurs(cam, rnd); portes = S.portes(cam); items += act + portes
    out = IR.rendre(im, items, cam, lambda it: [] if it.get('noclip') else IP.clip_polys(cam, occ, it['u'], it['v'], it.get('tough')))
    a0 = np.asarray(im.getchannel('A')); a = np.asarray(out).copy(); a[..., 3] = a0; out = Image.fromarray(a, 'RGBA')            # silhouette inchangee
    out.save(os.path.join(sortie, NOM + '_avant_etalonnage.png'), compress_level=3); out = S.anno(out, cam, cs)
    f = os.path.join(sortie, NOM + '.png'); out.save(f, compress_level=3)
    meta = dict(scene=NOM, canvas=list(out.size), graine_decor=GRAINE_DECOR, graine=GRAINE, etat_cases=S.ETAT,
                porcs=[dict(case=p['case'], u=round(p['u'], 2), v=round(p['v'], 2), pose=p['pose'], robe=list(p['robe']), etat=p['etat'], sprite=it['sprite'], miroir=it['mir'], echelle=it['k'], bbox=[it['pos'][0], it['pos'][1], it['img'].width, it['img'].height]) for p, it in zip(plan, items[:len(plan)])],
                humains=[dict(sprite=it['sprite'], u=round(it['u'], 2), v=round(it['v'], 2), miroir=bool(it['mir']), bbox=[it['pos'][0], it['pos'][1], it['img'].width, it['img'].height]) for it in act if it['kind'] == 'humain'],
                actions=J, accessoires=[dict(kind=it['kind'], u=round(it['u'], 2), v=round(it['v'], 2)) for it in act + portes if it['kind'] != 'humain'], cases=cs, portes_geom=dict(quai_u=[OV.QUAI[0] - OV.BU, OV.QUAI[1] - OV.BU], couloir_v=list(S.PORTE_COULOIR), ouverts=sorted([list(x) for x in S.OUVERTS])))
    meta['ouvertures_int'] = dict(portes_avant=[dict(u=[a - OV.BU, b_ - OV.BU], h=h) for (a, b_, h) in OV.PORTES_AVANT], fenetres_avant=[dict(u=[a - OV.BU, b_ - OV.BU], z=[z0, z1]) for (a, b_, z0, z1) in OV.FEN_AVANT],
                                  quai=[OV.QUAI[0] - OV.BU, OV.QUAI[1] - OV.BU], pignon=dict(u=48.0, v=[OV.PORTE_PIGNON['v0'] - OV.BV, OV.PORTE_PIGNON['v1'] - OV.BV]), fenetres_nord=[list(x) for x in OV.FEN_NORD_INT], fenetres_ouest=[list(x) for x in OV.FEN_OUEST_INT],
                                  trappes_nord=[list(x) for x in OV.TRAPPES_NORD_INT], velux_taches=[dict(u=u - OV.BU, v=v - OV.BV) for (u, v) in OV.VELUX])
    json.dump(meta, open(os.path.join(sortie, '_meta', NOM + '.json'), 'w'), indent=1, ensure_ascii=False)
    return f, meta


if __name__ == '__main__':
    f, m = composer(sys.argv[1] if len(sys.argv) > 1 else T3); print(f, len(m['porcs']), 'porcs', len(m['humains']), 'humains')
