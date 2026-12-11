#!/usr/bin/env python3
"""Construit manifest_cloud.json : sprites produits par le PRODUCTEUR CLOUD dans assets/factory_hd_cloud/ et assets/phase2_hd_cloud/
(mêmes noms de fichiers que le jeu, canevas et ancre du sprite d'origine via `ref`). Ne pas écraser les sprites du Mac.
Les prompts passent par regles_prompt.prompt (REGLES_PROMPT.md). Lots : p1 (priorité 1 de AUDIT_ASSETS.md), p2a (gisements), ..."""
import json, os
from regles_prompt import prompt

ICI = os.path.dirname(os.path.abspath(__file__))
M = []


def p2(nom, sujet, genre, lot, ref=None, cand=3, **kw):
    """Sprite de phase2 (assets/phase2_hd/<ref>.png donne canevas et ancre)."""
    M.append({'nom': nom, 'lot': lot, 'gabarit': None, 'sujet': prompt(sujet, genre), 'genre': genre, 'candidats': cand,
              'ref': f'assets/phase2_hd/{ref or nom}.png', 'sortie': 'phase2_hd_cloud', 'largeur': 408, 'contenu_px': 400, 'echelle_px_par_m': 64.0, **kw})


def f1(nom, sujet, genre, lot, ref=None, cand=3, largeur=256, **kw):
    """Sprite de factory_hd (assets/factory_hd/<ref>.png donne canevas et ancre, sinon largeur libre)."""
    e = {'nom': nom, 'lot': lot, 'gabarit': None, 'sujet': prompt(sujet, genre), 'genre': genre, 'candidats': cand,
         'sortie': 'factory_hd_cloud', 'largeur': largeur, 'contenu_px': largeur - 8, 'echelle_px_par_m': 64.0, **kw}
    if ref:
        e['ref'] = f'assets/factory_hd/{ref}.png'
    M.append(e)


# ---------------------------------------------------------------- p1 : puits de pétrole et de gaz, gisements d'hydrocarbures
p2('puits_petrole', 'oil well drilling derrick: a tall red and white steel lattice derrick tower with a drilling platform, a rotary table, a travelling block with cables, stacks of drill pipes lying beside it, mud tanks and a mud pump, a small control cabin, thick pipes with valves, dark oil-stained soil with a few black puddles', 'terrain', 'p1')
p2('puits_petrole_pompe', 'oil pumpjack well: a large blue and orange steel pumpjack with a rocking horse head beam and counterweights on a concrete base, a wellhead with pipes and valves, two white storage tanks with a ladder, a small pump house, dark oil-stained soil with black puddles', 'terrain', 'p1', ref='puits_petrole')
p2('puits_gaz', 'natural gas wellhead site: a heavy steel christmas tree wellhead with blue valves and gauges, a pipeline manifold with silver pipes, two horizontal white pressure vessels on supports, a tall thin flare stack with a small flame, a small control cabin, dry sandy soil', 'terrain', 'p1')
p2('gisement_petrole', 'oil field ground: dark oil-soaked soil with several glossy black oil pools and puddles, a small black oil seep bubbling, two tiny working pumpjacks in the background, patches of dry cracked earth, a short pipeline with valves', 'terrain', 'p1')
p2('gisement_gaz', 'natural gas field ground: dry cracked pale earth and rock, three small steel wellheads with pipes and valves, a short silver pipeline, a small yellow warning marker, a faint shimmering heat haze above one vent and a small flare flame', 'terrain', 'p1')

# ---------------------------------------------------------------- p2a : gisements (affleurements, veines, tas)
G = {
 'argile': 'clay deposit: wet orange-brown clay banks with smooth cut faces and a small shallow excavated pit, a heap of lumpy raw clay',
 'bauxite': 'bauxite deposit: crumbly red-brown and pinkish bauxite rock outcrops and piles of rounded red stones in rust coloured earth',
 'charbon': 'coal deposit: a black coal seam outcrop with shiny layered black coal blocks and a heap of coal lumps in dark brown earth',
 'cuivre': 'copper ore deposit: grey rock outcrop with bright green and turquoise malachite veins and orange-brown copper stains, chunks of copper ore on the ground',
 'fer': 'iron ore deposit: a banded rust-red and dark grey iron ore outcrop with heaps of rusty red ore lumps',
 'graphite': 'graphite deposit: dark grey metallic flaky graphite rock outcrop with silvery shiny layers and loose dark grey chunks',
 'lithium': 'lithium brine flats: shallow evaporation pools with turquoise and milky blue brine separated by low pale earth dikes and a white salt crust',
 'nickel_chrome': 'nickel and chromium deposit: greenish-grey serpentine rock outcrop with dark metallic chromite veins and green nickel-stained stones',
 'or': 'gold deposit: a grey quartz rock outcrop with thick white quartz veins carrying bright glittering yellow gold flecks and a few small gold nuggets',
 'phosphate': 'phosphate deposit: layered beige and brown phosphate rock banks with pale grey pebble beds and loose rounded phosphate nodules',
 'potasse': 'potash deposit: pink and orange crystalline potash salt rock outcrop with translucent crystals and loose pinkish chunks',
 'sel': 'rock salt deposit: white and pale pink salt crystal formations and cut salt blocks with sparkling cubic crystals',
 'silice': 'silica sand deposit: pale cream and white silica sand dunes with a quartz rock outcrop and a heap of fine white sand',
 'zinc': 'zinc ore deposit: dark blue-grey rock outcrop with shiny dark brown sphalerite crystals and pale grey zinc stained stones',
}
for k, v in G.items():
    p2('gisement_' + k, v, 'terrain', 'p2a', cand=2)

if __name__ == '__main__':
    json.dump({'sprites': M}, open(os.path.join(ICI, 'manifest_cloud.json'), 'w'), indent=1, ensure_ascii=False)
    print(len(M), 'sprites cloud')
