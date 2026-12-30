#!/usr/bin/env python3
"""Correctif du 30/12 (à lancer une fois, sans effet si déjà appliqué) : consigne en POSITIF (le modèle distillé dessine ce qu'on lui interdit), contrôle des panneaux solaires inventés."""
import os, re
F = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
p = os.path.join(F, 'style_ville.py'); s = open(p, encoding='utf-8').read()
if 'TOIT_POSITIF' not in s:
    a = s.index('PLAUSIBILITE_ARCHI = ('); b = s.index('\n\n', a)
    s = s[:a] + '''# TOIT_POSITIF : que des formulations positives. Nommer « panneau solaire », « antenne » ou « climatiseur », même pour l'interdire, les fait apparaître sur tous les toits.
PLAUSIBILITE_ARCHI = ("The architecture is calm and sober, typical of a well-kept Western European city (France, Belgium, Germany), with clean maintained facades. "
                      "The roof is plain and clean, exactly like the template, with only the same few small objects as the template at the same places. ")
TOIT_PLAT = "The flat roof surface is an empty light grey gravel membrane. "''' + s[b:]
    def rep(pre, txt):
        global s
        i = s.index('EXTRA_BAT = ['); n = re.subn(r"\('" + pre + r"', (?:\"[^\"]*\"\s*)+\)", lambda m: "('" + pre + "', " + repr(txt) + ')', s[i:], count=1); assert n[1] == 1, pre; s = s[:i] + n[0]
    rep('tw', "The facade is a perfectly regular grid of identical window bays: deep dark navy blue glass with faint sky reflections, thin frames, and smooth light grey concrete bands between the storeys, in exactly the colours of the template. The top is a clean flat grey roof with a low parapet. ")
    rep('eq_banque', "It is a sober bank of a Western European city: plain light stone facade with regular tall windows, a simple stone door frame, and a clean empty flat grey roof behind the stone parapet. ")
    rep('eq_rd', "It is a plain modern research building: smooth white and light grey facade with regular glazing, a glass entrance door, a dark grey band; the roof carries the same tidy rows of flat blue solar panels as the template. ")
    rep('eq_mairie', "It is a Western European town hall: stone facade, slate roof, a clock tower, a simple stone door frame. ")
    rep('eq_siege', "It is a sober corporate headquarters: deep dark navy blue glass, light concrete frame, regular facade, clean flat grey roof with the same low plant room as the template. ")
    rep('eq_hopital', "The roof is the same clean flat grey roof as the template, with the same low plant room. ")
    k = "    return (p[:i] + ex + p[i:]) if (ex and i >= 0) else (ex + p)"; assert k in s
    s = s.replace(k, "    if ident.startswith(('tw', 'bur', 'eq_')) and not ident.startswith(('eq_agence', 'eq_super', 'eq_hyper', 'eq_mall', 'eq_mairie', 'eq_rd', 'eq_marche')): ex += TOIT_PLAT\n    p = p.replace('weathered believable materials', 'clean well-kept believable materials')\n" + k)
    open(p, 'w', encoding='utf-8').write(s); print('style ok')
p = os.path.join(F, 'controle_geometrie.py'); s = open(p, encoding='utf-8').read()
if 'solaire_invente' not in s:
    k = "    for b in range(12):\n        s = sel"; assert k in s
    s = s.replace(k, "    for b in range(12):\n        if b == 1: continue      # 30-60 degrés = fenêtres allumées et crème au soleil du gabarit : éteintes de jour, ce n'est pas une dérive (faux rejets tw12, eq_rd)\n        s = sel")
    k = "def teinte_conservee("; s = s.replace(k, '''def solaire_invente(gab_rgb, gab_m, out_rgb):
    """Part (%) de la membrane grise du toit du gabarit (plus grande zone unie de la moitié haute) devenue bleu nuit : champ de panneaux solaires inventé. None si pas de toit plat."""
    from scipy import ndimage as ndi
    ht, st, vt = _hsv(gab_rgb); ho, so, vo = _hsv(out_rgb); ys = np.nonzero(gab_m.any(1))[0]
    if not len(ys): return None
    z = gab_m & (st < 0.16) & (vt > 0.33) & (vt < 0.66); z[int(ys[0] + 0.5 * (ys[-1] - ys[0])):] = False
    lab, n = ndi.label(ndi.binary_opening(z, structure=np.ones((9, 9))))
    if not n: return None
    t = np.bincount(lab.ravel()); t[0] = 0; r = lab == t.argmax()
    if r.sum() < 0.02 * gab_m.sum(): return None
    return round(100 * float(((ho[r] > 0.52) & (ho[r] < 0.75) & (so[r] > 0.18) & (vo[r] < 0.55)).mean()), 1)


def teinte_conservee(''', 1)
    k = "            m['toit_hors_palette'] = toit_hors_palette(gab_rgb, gab_m, out_rgb)\n"; assert k in s
    s = s.replace(k, k + "            si = solaire_invente(gab_rgb, gab_m, out_rgb)\n            if si is not None: m['solaire_invente_pct'] = si\n")
    k = "SEUILS['batiment']['toit_hors_palette'] = (None, 1.0)"; assert k in s
    s = s.replace(k, k + "\nSEUILS['batiment']['solaire_invente_pct'] = (None, 12.0)      # panneaux solaires ajoutés par le modèle sur un toit nu (refus du client)")
    open(p, 'w', encoding='utf-8').write(s); print('contrôle ok')
