#!/usr/bin/env python3
"""Livraison d'un type d'usine : rend ext + int en jour / ombre / émission (un rendu à la fois), étalonne, réduit à 396 ppc (livrable) + garde le HD, écrit meta.json, ancres, preuve de flux (flèches) et planche avant / après.
Usage : python3 usine_livraison.py pain [ppc_hd=792] [samples=20] [etapes=ext,int]   (module bpy requis)."""
import os, sys, json, time, importlib, shutil
HERE = os.path.dirname(os.path.abspath(__file__)); FA = os.path.dirname(HERE); sys.path.insert(0, FA); sys.path.insert(0, HERE)
from PIL import Image
import usine_post as PO
import usine_flux as F

REPO = os.path.dirname(os.path.dirname(FA))
SORTIE = os.path.join(REPO, 'assets', 'phase2_hd_cloud', 'pilote')
BRUT = os.path.join(FA, 'travail', 'usines')


def rendre_passe(mod, mode, passe, ppc, samples, threads=2):
    import usine_commun as C
    S = C.Scene(mod.PLAN, mode=mode, ppc=ppc, samples=samples if passe != 'emission' else max(8, samples // 2), threads=threads, passe=passe)
    ok, info = S.verifier_projection(); assert ok, info
    mod.construire(S); S.finish()
    p = os.path.join(BRUT, '%s_%s_%s.png' % (mod.PLAN['id'], mode, passe)); t = time.time(); S.rendre(p); print('  %s %s %s : %.0f s' % (mod.PLAN['id'], mode, passe, time.time() - t), flush=True)
    return S, p


def livrer(typ, ppc=792, samples=20, etapes=('ext', 'int')):
    mod = importlib.import_module('usine_' + typ); os.makedirs(BRUT, exist_ok=True); os.makedirs(SORTIE, exist_ok=True); nom = mod.PLAN['id']; ok, rap = F.verifier_flux(mod.PLAN); res = {}
    for mode in etapes:
        S, pj = rendre_passe(mod, mode, 'jour', ppc, samples)
        meta_els = S.meta
        O, U_, V_, Z_ = S.pix_plan(0, 0, 0), S.pix_plan(10, 0, 0), S.pix_plan(0, 10, 0), S.pix_plan(0, 0, 10)      # projection orthographique = application affine (la scène sera détruite par les passes suivantes)
        proj = lambda u, v, z: (O[0] + (U_[0] - O[0]) * u / 10 + (V_[0] - O[0]) * v / 10 + (Z_[0] - O[0]) * z / 10, O[1] + (U_[1] - O[1]) * u / 10 + (V_[1] - O[1]) * v / 10 + (Z_[1] - O[1]) * z / 10)
        pts = {'centre': proj(10, 5, 0), 'bas': proj(20, 10, 0)}
        po = rendre_passe(mod, mode, 'ombre', ppc, max(8, samples // 2))[1]
        pe = rendre_passe(mod, mode, 'emission', ppc, samples)[1]
        jour = Image.open(pj).convert('RGBA'); jour = PO.graduer(jour); bb0 = jour.getchannel('A').getbbox()
        # recadrage commun aux 3 calques (ombre étendue : on garde le cadre de l'image de jour)
        jc, bb = PO.recadrer(jour, bb0, 2); em = PO.emission_alpha(Image.open(pe)).crop(bb); om = Image.open(po).convert('RGBA').crop(bb)
        hd = os.path.join(SORTIE, '%s_%s_v2_hd.png' % (nom, mode)); jc.save(hd, optimize=True)
        k = 396.0 / ppc; sz = (round(jc.width * k), round(jc.height * k))
        fin = jc.resize(sz, Image.LANCZOS); fin.save(os.path.join(SORTIE, '%s_%s_v2.png' % (nom, mode)), optimize=True)
        em.resize(sz, Image.LANCZOS).save(os.path.join(SORTIE, '%s_%s_v2_emission.png' % (nom, mode)), optimize=True); om.resize(sz, Image.LANCZOS).save(os.path.join(SORTIE, '%s_%s_v2_ombre.png' % (nom, mode)), optimize=True)
        dec = lambda p: ((p[0] - bb[0]) * k, (p[1] - bb[1]) * k)
        ancres = dict(largeur=sz[0], hauteur=sz[1], ancre_x=round(dec(pts['bas'])[0], 1), ancre_y=round(dec(pts['bas'])[1], 1), ancre_centre_x=round(dec(pts['centre'])[0], 1), ancre_centre_y=round(dec(pts['centre'])[1], 1),
                      px_par_case=396.0, emprise_cases=[2, 1], recadrage_px_hd=list(bb), echelle_reduction=k, source='Blender Cycles, projection exacte du jeu (blender_iso_gabarit), 1 case = 10 m')
        meta = dict(id=nom, vue=mode, parcelle_m=[20, 10], echelle='B : 1 case = 10 m, objets à taille réelle', ancres=ancres, elements=meta_els, compression=mod.NARRATIF['compression'], flux=rap['resume'])
        for e in meta['elements']:
            x, y = dec(proj(e['u'], e['v'], e['z'])); e['px'] = [round(x, 1), round(y, 1)]
        json.dump(meta, open(os.path.join(SORTIE, '%s_%s_v2_meta.json' % (nom, mode)), 'w'), ensure_ascii=False, indent=1)
        fl = PO.fleches(mod.PLAN, rap, lambda u, v, z: dec(proj(u, v, z)), fin, '%s %s : flux prouvés (%s)' % (nom, mode, rap['resume']), echelle=1.0)
        fl.save(os.path.join(SORTIE, '%s_%s_v2_flux_F9.jpg' % (nom, mode)), quality=90)
        res[mode] = ancres; print('livré', nom, mode, sz, flush=True)
    anc = json.load(open(os.path.join(SORTIE, 'ancres.json'))) if os.path.exists(os.path.join(SORTIE, 'ancres.json')) else {}
    for mode, a in res.items(): anc['%s_%s_v2.png' % (nom, mode)] = a
    json.dump(anc, open(os.path.join(SORTIE, 'ancres.json'), 'w'), ensure_ascii=False, indent=1)
    if set(etapes) >= {'ext', 'int'}:
        av = Image.open(os.path.join(REPO, 'assets', 'phase2_hd_cloud', 'usine_moyenne_f2.png')).convert('RGBA')
        PO.planche_avant_apres(av, Image.open(os.path.join(SORTIE, '%s_ext_v2.png' % nom)), Image.open(os.path.join(SORTIE, '%s_int_v2.png' % nom)), os.path.join(SORTIE, '%s_avant_apres.png' % nom), mod.PLAN['nom'])
    return res


if __name__ == '__main__':
    a = sys.argv[1:]; livrer(a[0], int(a[1]) if len(a) > 1 else 792, int(a[2]) if len(a) > 2 else 20, tuple((a[3] if len(a) > 3 else 'ext,int').split(',')))
