#!/usr/bin/env python3
"""Planche avant / après des 4 intérieurs « guichets » (captures du jeu réel : onglet Intérieur) : python3 planche_guichets.py <dossier_captures> <sortie.png>
Attend <dossier>/avant_<type>_panneau.png et <dossier>/apres_<type>_panneau.png pour marina, shipyd, sfuel, scharge (voir cap_guichets.js)."""
import os, sys
from PIL import Image, ImageDraw, ImageFont
T = [('marina', 'Port de plaisance'), ('shipyd', 'Chantier naval'), ('sfuel', 'Station-service'), ('scharge', 'Bornes de recharge')]
d, out = sys.argv[1], sys.argv[2]
fn = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 22); fs = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 16)
rows = []
for k, nom in T:
    a, b = (Image.open(os.path.join(d, '%s_%s_panneau.png' % (p, k))).convert('RGB') for p in ('avant', 'apres')); rows.append((nom, a, b))
W = rows[0][1].width; Hh = rows[0][1].height; pad = 14; head = 70
im = Image.new('RGB', (2 * W + 3 * pad, head + len(rows) * (Hh + 46 + pad)), (10, 12, 28)); g = ImageDraw.Draw(im)
g.text((pad, 16), "Intérieurs « guichets » : avant / après (coupe 3D Blender) — jeu réel, onglet Intérieur", font=fn, fill=(235, 238, 255))
y = head
for nom, a, b in rows:
    g.text((pad, y + 8), nom + ' — avant', font=fs, fill=(190, 196, 230)); g.text((2 * pad + W, y + 8), nom + ' — après', font=fs, fill=(190, 196, 230)); y += 36
    im.paste(a, (pad, y)); im.paste(b, (2 * pad + W, y)); y += Hh + pad
im = im.crop((0, 0, im.width, y)); os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True); im.save(out); print(out, im.size)

# Inventaire F+ (PROTOCOLE_AUDIT §7) : qui fait quoi, quels véhicules, quels gros objets, d'après les .json écrits par blender_guichets.py
if len(sys.argv) > 3:
    import json
    NOMS = {'marina': 'port_plaisance_int_v3', 'shipyd': 'chantier_naval_int_v3', 'sfuel': 'station_service_int_v3', 'scharge': 'station_recharge_int_v3'}
    L = ["# Inventaire des intérieurs « guichets » v2 (généré par planche_guichets.py)", "",
         "Échelle commune : humains 1,75 m (hauteur `h` de blender_guichets_lib.human), mesurée à l'écran = (ppc / 385) × 41 px. Chaque humain a une tâche ; aucun n'est posé sur un établi ou en lévitation (pieds à z du sol / pont / ponton).", ""]
    for k, nom in T:
        m = json.load(open(os.path.join(sys.argv[3], NOMS[k] + '.json')))
        L += ["## %s (%s)" % (nom, NOMS[k]), "", "ppc %.1f px/case ; projection : pente X %.3f, pente Y %.3f ; %d humains, %d véhicules/bateaux ; rendu %.0f s." % (m['ppc'], m['projection']['pente_x'], m['projection']['pente_y'], len(m['humains']), len(m['vehicules']), m['temps_s']), "", "Humains :"]
        L += ["- (%.1f ; %.1f) cap %s° — %s : %s" % (h['x'], h['y'], h['yaw'], h['pose'], h['tache']) for h in m['humains']]
        L += ["", "Véhicules et bateaux :"] + ["- %s (%.1f ; %.1f) cap %s° — %s" % (v['nom'], v['x'], v['y'], v['yaw'], v['role']) for v in m['vehicules']]
        L += ["", "Gros objets :"] + ["- %s%s%s" % (o['nom'], ' ×%d' % o['n'] if o['n'] > 1 else '', ' — ' + o['note'] if o['note'] else '') for o in m['objets']] + [""]
    open(os.path.join(os.path.dirname(os.path.abspath(out)), 'INVENTAIRE.md'), 'w', encoding='utf-8').write('\n'.join(L)); print('INVENTAIRE.md')
