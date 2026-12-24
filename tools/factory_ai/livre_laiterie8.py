#!/usr/bin/env python3
"""Livraison laiterie tour 4 : EXT v7 + INT v8 dans assets/phase2_hd_cloud/pilote/ (fichiers NOUVEAUX ; seule l'entrée ferme_bovins_ext_v7.png est ajoutée à ancres.json) + preuves de flux et schéma dans assets/_apercus/audit/laiterie_v8/.
   livre_laiterie8.py SEED_EXT SEED_INT"""
import json, os, shutil, sys, math
from PIL import Image, ImageDraw
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI); RACINE = os.path.normpath(os.path.join(ICI, '..', '..')); PIL_D = os.path.join(RACINE, 'assets', 'phase2_hd_cloud', 'pilote'); C7 = os.path.join(ICI, 'travail', 'v7', 'cand')
AUD = os.path.join(RACINE, 'assets', '_apercus', 'audit', 'laiterie_v8'); os.makedirs(AUD, exist_ok=True)
import scenes_laiterie7 as S7
se, si = sys.argv[1], sys.argv[2]; de = os.path.join(C7, f'laiterie_v7_ext_{se}'); di = os.path.join(C7, f'laiterie_v8_int_{si}')
for sub in ('_meta', '_apercus'): os.makedirs(os.path.join(PIL_D, sub), exist_ok=True)
for d, n in ((de, 'ferme_bovins_ext_v7'), (di, 'ferme_bovins_int_v8')):
    shutil.copy(os.path.join(d, n + '.png'), PIL_D); shutil.copy(os.path.join(d, n + '_sans_vivants.png'), os.path.join(PIL_D, '_meta', n + '_sans_vivants.png'))
    if os.path.exists(os.path.join(d, '_meta', n + '.json')): shutil.copy(os.path.join(d, '_meta', n + '.json'), os.path.join(PIL_D, '_meta'))
for src, dst in (('controles.md', 'regles_ferme_bovins_ext_v7.md'), ('controles.json', 'regles_ferme_bovins_ext_v7.json')):
    if os.path.exists(os.path.join(de, src)): shutil.copy(os.path.join(de, src), os.path.join(PIL_D, '_apercus', dst))
for src, dst in (('controles_int.md', 'regles_ferme_bovins_int_v8.md'), ('controles_int.json', 'regles_ferme_bovins_int_v8.json')):
    if os.path.exists(os.path.join(di, src)): shutil.copy(os.path.join(di, src), os.path.join(PIL_D, '_apercus', dst))
af = os.path.join(PIL_D, 'ancres.json'); A = json.load(open(af)); an = json.load(open(os.path.join(de, 'ancres.json'))); k = 'ferme_bovins_ext_v7.png'
A[k] = an[k]; json.dump(A, open(af, 'w'), indent=1, ensure_ascii=False); open(af, 'a').write('\n')
# preuves
shutil.copy(os.path.join(di, 'preuve_flux.jpg'), os.path.join(AUD, 'flux_interieur_v8.jpg'))
shutil.copy(os.path.join(ICI, 'travail', 'v7', 'schema_circulation.png'), os.path.join(AUD, 'schema_circulation.png'))
shutil.copy(os.path.join(ICI, 'PLAN_CIRCULATION_LAITERIE.md'), os.path.join(AUD, 'PLAN_CIRCULATION_LAITERIE.md'))
im = Image.open(os.path.join(de, 'ferme_bovins_ext_v7.png')).convert('RGB'); s, m = S7.exterieur_laiterie7(); cam = s.cam; d = ImageDraw.Draw(im)
def P(u, v, z=0.1): return cam.p(u, v, z)
def fleche(pts, col, w=4):
    pp = [P(*p) for p in pts]; d.line(pp, fill=col, width=w); (x0, y0), (x1, y1) = pp[-2], pp[-1]; a = math.atan2(y1 - y0, x1 - x0)
    d.polygon([(x1, y1), (x1 - 12 * math.cos(a - 0.4), y1 - 12 * math.sin(a - 0.4)), (x1 - 12 * math.cos(a + 0.4), y1 - 12 * math.sin(a + 0.4))], fill=col)
fleche([(50.0, 51.5), (44.0, 49.5), (44.0, 47.5), (44.0, 45.2)], (255, 90, 0)); fleche([(44.0, 45.2), (44.0, 47.5), (46.5, 50.0)], (20, 150, 40))
d.rectangle([0, 0, 1024, 18], fill=(255, 255, 255)); d.text((6, 3), "Preuve de flux exterieur : orange = paddock -> portail -> couloir cloture -> porte de l'etable ; vert = retour ; 0 rupture", fill=(0, 0, 0)); im.save(os.path.join(AUD, 'flux_exterieur_v7.jpg'), quality=92)
print('livré')
