#!/usr/bin/env python3
"""STYLE UNIQUE VERROUILLÉ de la ville : un seul texte de style, une seule lumière, une seule palette pour TOUTES les familles (vaches, terrain, bâtiments, port, équipements).
C'est la parade au « patchwork » : le gabarit Blender impose la géométrie ET les couleurs de base, ce texte impose la matière, la lumière et l'ambiance, identiques partout.
Toute modification de STYLE_VERSION invalide les rendus déjà produits (l'orchestrateur le détecte : le prompt est enregistré avec chaque rendu).

Rien ici n'est envoyé hors du Mac : les prompts sont génériques (aucun nom de projet, de société ni de marque)."""
import hashlib, json

STYLE_VERSION = 3          # v2 (pilote 1 -> 2) : sol sans bord ni socle ; couleurs de base nommées d'après le gabarit

# Même amorce que le cochon héros et les objets validés (prompts_objets.py : PROMPTS['porc_adulte']) : « gabarit 3D -> rendu photoréaliste, même caméra, mêmes proportions ».
TETE = "Transform this simple 3D template into a highly detailed photorealistic 3D game render, from exactly the same camera, isometric angle, proportions and layout. "

# Géométrie : le modèle ne fixe que la matière. Ces phrases limitent l'invention (fenêtres, étages, objets en plus).
GARDE_GEOMETRIE = ("Keep the exact silhouette, height, number of storeys, every wall, window, door, balcony, chimney and roof shape of the template, each at the same place; "
                   "do not add, remove, move or resize any element. Keep the same base colours as the template, only make the materials real. ")
GARDE_SOL = ("Keep every road marking, kerb, crosswalk stripe, paving joint, field row and the exact diamond outline of the template, each at the same place; "
             "the ground is a flat surface that fills the whole diamond up to its edges, with no thickness. It is a piece cut out of a larger endless ground: the texture runs right up to every edge of the diamond as if it continued beyond, "
             "with NO border, NO frame, NO kerb, NO raised rim, NO plinth, NO slab edge and NO side wall that the template does not have. Keep the same base colours as the template, only make the materials real. ")

# Lumière et palette communes (soleil haut-gauche comme le jeu, ombres vers le bas-droite).
LUMIERE = ("Warm afternoon sunlight coming from the upper left, soft shadows falling towards the lower right, soft sky fill light, "
           "natural slightly muted realistic colours, weathered believable materials, fine surface detail, sharp clean edges. ")
FOND = "Plain flat light grey background, no cast shadow on the background, nothing else in the picture. "
INTERDITS = ("No text, no letters, no numbers, no writing, no logo, no brand, no sign, no billboard, no poster, no graffiti, no watermark, no frame, no grid lines. "
             "No people, no vehicles and no animals unless they are in the template. ")

STYLE_COMMUN = LUMIERE + FOND + INTERDITS
STYLE_PALETTE = dict(soleil_xyz=(0.80, 0.35, -0.70), fond_rgb=(205, 205, 205), saturation_cible="naturelle, légèrement désaturée", ombres="vers le bas-droite")


NOMS_TEINTES = [(15, 'red'), (40, 'orange'), (68, 'yellow'), (165, 'green'), (200, 'teal'), (255, 'blue'), (290, 'purple'), (335, 'pink'), (361, 'red')]


def nom_couleur(rgb):
    import colorsys
    r, g, b = [c / 255.0 for c in rgb]; h, s, v = colorsys.rgb_to_hsv(r, g, b); h *= 360
    if v < 0.16: return 'black'
    if s < 0.13: return 'white' if v > 0.88 else 'light grey' if v > 0.68 else 'grey' if v > 0.4 else 'dark grey'
    t = next(n for lim, n in NOMS_TEINTES if h < lim)
    if t in ('orange', 'red') and v < 0.55: t = 'brown' if t == 'orange' else 'dark red'
    elif t == 'orange' and s < 0.4 and v > 0.6: t = 'beige'
    elif t == 'yellow' and s < 0.4: t = 'cream'
    return ('dark ' if v < 0.38 and t not in ('brown', 'dark red') else 'pale ' if s < 0.3 and t not in ('beige', 'cream') else '') + t


def couleurs_gabarit(gab_alpha_png, k=4):
    """Couleurs dominantes (noms) de la silhouette du gabarit : ajoutées au prompt pour empêcher la dérive de teinte (constatée au pilote : tour bleu-vert -> beige)."""
    import numpy as np
    from PIL import Image
    from scipy.cluster.vq import kmeans2
    a = np.asarray(Image.open(gab_alpha_png).convert('RGBA')); px = a[a[..., 3] > 200][:, :3].astype(float)
    if len(px) < 200: return ''
    px = px[np.random.RandomState(0).choice(len(px), min(len(px), 6000), replace=False)]
    np.random.seed(0); cen, lab = kmeans2(px, k, minit='++', seed=0); poids = np.bincount(lab, minlength=k) / len(lab)
    noms = []
    for i in np.argsort(-poids):
        if poids[i] < 0.07: continue
        n = nom_couleur(cen[i])
        if n not in noms: noms.append(n)
    i0 = int(np.argmax(poids)); r0, g0, b0 = [int(x) for x in cen[i0]]
    return ("Keep the template's colours: the dominant colours are " + ', '.join(noms[:4]) + f" (the largest area is about rgb({r0},{g0},{b0})). Do not shift the colours towards beige, brown, green or grey. ") if noms else ''


def prompt(sujet, famille='batiment'):
    """Prompt complet = amorce + sujet + garde de géométrie + style commun. `famille` choisit la garde (sol ou volume)."""
    garde = GARDE_SOL if famille == 'terrain' else GARDE_GEOMETRIE
    return TETE + "Subject: " + sujet.strip().rstrip('.') + ". " + garde + STYLE_COMMUN


def empreinte(p):
    return hashlib.sha1((str(STYLE_VERSION) + p).encode('utf-8')).hexdigest()[:10]


# ------------------------------------------------------------------------------------------------------------------------------ vaches
ANATOMIE_VACHE = ("a realistic adult Holstein dairy cow, anatomically exact: four legs ending in two cloven hooves each, ONE single pink udder with exactly FOUR teats between the hind legs (never two udders, never six or eight teats), exactly one head with two ears, exactly one tail and exactly four legs with nothing extra, merged or ghost-like, "
                  "short smooth hair with natural fine sheen, a long muzzle with a moist wet nose and nostrils, a cow's eye with a dark iris and long lashes, "
                  "two ears, a long tail with a tuft, well covered with flesh, hip bones not protruding. BODY: a robust, heavy, well-fed adult dairy cow in prime condition, deep barrel-shaped body with a deep chest and ribcage, broad wide rump, full heavy udder, thick sturdy strong legs, thick neck; never thin, never lean, never bony, never slender or leggy. HEAD: always the same broad head, black with a white blaze down the front of the face and a pink muzzle; the mouth is CLOSED, no tongue, no teeth, no drool, no saliva; one udder only, four teats only, no extra limb, no second udder, no second head or ear; "
                  "one yellow ear tag on one ear only; the broad white patch on the flank is part of the coat pattern, not an ear or a wing")
ROBES_TXT = {
    'r01': "classic black and white Holstein coat with sharp irregular patches, white legs and white tail tip",
    'r02': "brown and white coat with a white blaze on the face",
    'r03': "uniform slate grey coat with a pale muzzle",
    'r04': "black coat with large white patches",
    'r05': "roan red coat",
    'r06': "white coat with a black rump",
    'r07': "uniform light fawn Jersey coat with a dark muzzle",
    'r08': "almost entirely black coat",
    'r09': "mahogany red and white coat with a red head",
    'r10': "uniform cream blond coat with a pink muzzle",
    'r11': "white coat with large orange patches and a white head",
    'r12': "uniform chestnut brown coat",
}
POSES_TXT = {
    'debout': "standing still in a relaxed pose",
    'broute': "grazing, head lowered to the ground, eating grass",
    'couchee': "lying down resting with legs folded under the body, chewing the cud",
    'marche': "walking, one leg raised mid-stride",
}


def prompt_vache(pose='debout', robe='r01', avec_ref_heros=False):
    """Vache : mêmes mots que le cochon héros (« same pose as the template »), anatomie détaillée. avec_ref_heros : 2e image = le héros retenu (même animal, même peau, même lumière)."""
    sujet = (ANATOMIE_VACHE + ", " + ROBES_TXT.get(robe, ROBES_TXT['r01']) + ", " + POSES_TXT.get(pose, '') + ", same pose and same heading as the template")
    s_extra = (" TOPLINE: the back is a smooth continuous line from withers to rump, with NO lump, NO fin, NO extra bone or second head shape sticking out of the back. TAIL: one long thin black tail with a white tuft at the end hangs clearly visible at the rear of the rump, never cut short, never a stub. LEGS: copy the position of every leg exactly from the template, the front legs too.")
    coh = ("It is the SAME animal as in the second reference image (same coat pattern, same colour, same head, same ears, same robust body, same lighting). IMPORTANT: the second image gives ONLY the identity of the animal; the camera angle, the heading of the body and the pose MUST be copied exactly from the FIRST image (the template), never from the second image. " if avec_ref_heros else "")
    return TETE + "Subject: " + sujet + ". " + s_extra + " " + coh + GARDE_GEOMETRIE.replace("every wall, window, door, balcony, chimney and roof shape", "every leg position, head angle and body line") + STYLE_COMMUN


# ------------------------------------------------------------------------------------------------------------------------------ terrain
TERRAIN_TXT = {
    'herbe': "a continuous flat ground cover of natural mown meadow grass with fine blades, a little clover and small daisies, slightly dry olive-green turf",
    'terre': "a continuous flat ground cover of bare packed brown earth with small stones and dry cracks",
    'gravier': "a continuous flat ground cover of light grey compacted gravel with small rounded stones",
    'beton': "a continuous flat ground cover of pale poured concrete slab with fine joints, small stains and light weathering",
    'pave': "a continuous flat ground cover of pale paving stones laid in a regular pattern with narrow joints",
    'asphalte': "a continuous flat ground cover of dark grey asphalt with fine aggregate, small cracks and light wear",
    'route': "a continuous flat ground cover of an urban asphalt road with white painted lines, grey concrete kerbs and pale paving-stone sidewalks",
    'gis_houille': "a continuous flat ground cover of ground with a black coal seam outcrop, shiny dark coal lumps among dark earth",
    'gis_roche': "a continuous flat ground cover of ground with a grey rock outcrop, angular stone slabs",
    'gis_rouille': "a continuous flat ground cover of ground with a rust-red iron ore deposit, reddish earth and rocks",
    'gis_cuivre': "a continuous flat ground cover of ground with a copper ore deposit, brown rock with green-blue copper stains",
    'gis_or': "a continuous flat ground cover of ground with a gold ore deposit, grey quartz rock with fine golden veins",
    'gis_sable': "a continuous flat ground cover of pale fine dry sand with soft ripples",
    'gis_petrole': "a continuous flat ground cover of dark oily ground with black tar puddles and stained soil",
    'champ_nu': "a continuous flat ground cover of ploughed bare brown farm field with regular furrows",
    'champ_ble_vert': "a continuous flat ground cover of young green wheat field in neat rows",
    'champ_ble_mur': "a continuous flat ground cover of ripe golden wheat field in neat rows",
    'champ_mais': "a continuous flat ground cover of green maize field in neat rows",
    'champ_colza': "a continuous flat ground cover of yellow flowering rapeseed field",
    'champ_plantation': "a continuous flat ground cover of an orchard plantation with rows of small green trees",
    'champ_vigne': "a continuous flat ground cover of a vineyard with rows of green vines on wires",
}


def sujet_terrain(famille):
    if famille in TERRAIN_TXT: return TERRAIN_TXT[famille]
    if famille.startswith('route'): return TERRAIN_TXT['route']
    return "a flat ground tile"


def prompt_terrain(famille):
    return prompt(sujet_terrain(famille), 'terrain')


def prompt_terrain_texture(famille):
    """Sols stochastiques (herbe, terre, gravier, béton, champs, gisements) : l'amorce « gabarit 3D -> rendu de jeu » fait prendre le losange pour un OBJET (socle, bordure de dalles inventés : constaté au pilote, 2 essais). 
    On donne à FLUX un cadre rectangulaire PLEIN de sol (rognage intérieur de la tuile) et on lui demande un gros plan photographique sans bord ; le résultat sert de détails (méthode C)."""
    sujet = sujet_terrain(famille).replace('a continuous flat ground cover of ', '').replace('a flat ground cover of ', '').replace('a flat tile of ', '')
    return ("Make this a photorealistic close-up photograph of " + sujet + ", seen from slightly above, with exactly the same colours, the same sunlight from the upper left and the same layout as the reference image. "
            "The surface fills the whole picture from edge to edge. No border, no frame, no kerb, no edge of the ground, no object, no horizon, no sky, no background, no shadow of anything. " + INTERDITS)


# ------------------------------------------------------------------------------------------------------------------------------ bâtiments
# Libellés INDICATIFS par préfixe d'identifiant (le gabarit porte la vraie forme et les couleurs). Faux ami évité : on ne décrit que ce qui est sûr.
BAT_TXT = [
    ('hau6_pi', "a six-storey Parisian stone apartment building, cream limestone facade, wrought-iron balconies, zinc mansard roof with dormers"),
    ('hau6', "a six-storey Parisian apartment building, facade with tall windows, wrought-iron balconies, zinc mansard roof with dormers and brick chimneys"),
    ('hab_', "a residential apartment building with a pitched roof, many windows and balconies"),
    ('mai_', "a small single-family house with a pitched roof, windows and a front door"),
    ('mdv_', "a three-storey town building with shops or apartments, pitched roof"),
    ('rap3_', "a three-storey apartment block"), ('rap4_co', "a four-storey building with a shop on the ground floor"), ('rap4_', "a four-storey apartment block"), ('rap5_', "a five-storey apartment block"),
    ('res4_', "a four-storey residential building"), ('res5_', "a five-storey residential building"), ('res6_', "a six-storey residential building"),
    ('bou3_', "a three-storey town building with a shopfront on the ground floor"),
    ('eq_agence', "a three-storey estate agency office building"), ('eq_hyper', "a large flat-roofed hypermarket building with a big car park apron"),
    ('eq_mall', "a two-storey shopping mall building"), ('eq_marche', "a covered market hall"), ('eq_super', "a flat-roofed supermarket building"),
    ('bur4_', "a four-storey office building with a glazed facade"), ('eq_banque', "a three-storey bank building with a solid stone facade"),
    ('eq_rd', "a three-storey research laboratory building"), ('eq_siege', "an eleven-storey corporate headquarters tower"),
    ('tw_verre', "a glass skyscraper"), ('tw_vitre', "a glazed mid-rise tower"), ('tw_bur', "an office skyscraper"), ('tw_log', "a residential tower"), ('tw_tech', "a technology office tower"),
    ('tw', "a skyscraper with a regular grid of windows"),
    ('eq_college', "a school building with several wings"), ('eq_creche', "a small nursery building"), ('eq_maternelle', "a small nursery school building"), ('eq_lycee', "a high school building"),
    ('eq_datacenter', "a large flat data centre building with rooftop cooling units"), ('eq_entrepot', "a warehouse with loading doors"), ('eq_hopital', "a six-storey hospital building with several wings"),
    ('eq_mairie', "a town hall building with a clock tower"), ('eq_police', "a police station building"), ('eq_pompiers', "a fire station building with wide garage doors"),
    ('spc_eglise', "a stone church with a bell tower"), ('spc_fonderie', "an industrial foundry building with chimneys"), ('spc_gare', "a railway station building with a canopy"),
    ('spc_gaz', "a gas station canopy and shop"), ('spc_hotel', "an eight-storey hotel building"), ('spc_nuclear', "a nuclear power plant with cooling towers"),
    ('spc_parking', "a multi-storey car park building"), ('spc_plant', "an industrial plant building"), ('spc_port', "a container port terminal with quay cranes and stacked containers"),
    ('spc_puits', "an oil well with a pumpjack"), ('spc_pylon', "a high-voltage electricity pylon"), ('spc_recharge', "an electric vehicle charging station"),
    ('spc_solar', "a solar farm with rows of photovoltaic panels"), ('spc_stade', "a sports stadium"), ('spc_station', "a service station"), ('spc_tv', "a television studio building with a mast"),
    ('spc_usine', "a factory building with a sawtooth roof and chimneys"), ('spc_wind', "a wind turbine"),
]


def sujet_batiment(ident, etages=None):
    for pre, txt in BAT_TXT:
        if ident.startswith(pre):
            return txt + (f", {etages} storeys visible" if etages and etages > 1 and 'storey' not in txt else '')
    return "a building"


# RÈGLE DE PLAUSIBILITÉ ARCHITECTURALE (retour du client sur eq_banque_a / eq_rd_a : « cite-moi un pays qui aurait cette architecture »).
# Ancrage unique : ville d'Europe de l'Ouest (France / Belgique / Allemagne) ; ancien = pierre, brique ou enduit ; moderne = boîtes sobres de verre et de béton.
# Même règle, côté gabarit : batiments_aaa_paquet/src/blender_bat_equip.py (entree_sobre, toit_plat) ; côté audit : docs/GRILLE_VISUELLE_AAA.md (critère BLOQUANT).
PLAUSIBILITE_ARCHI = ("Realistic Western European city architecture (France, Belgium, Germany): no columns, portico or pediment on a facade (entrance = simple frame, at most two square pilasters); "
                      "no mint, turquoise or copper-green roof part or cube; no isolated object on a roof (no lone tilted solar panel, no stacked tanks): roof equipment is only low machinery behind the parapet, small air-conditioners, thin antennas, "
                      "or one regular field of flat solar panels. Nothing without a readable function. ")


# Contraintes SPÉCIFIQUES (audit du pilote : tour -> façade en patchwork + palette dérivée ; commissariat -> fenêtre allumée et vitrine effacées, fonction illisible ; port -> grues bleues devenues béton, mât radar inventé)
EXTRA_BAT = [
    ('tw', "Every window bay of the facade is IDENTICAL: a regular grid of glass panes in thin frames, all the same glass colour as in the template, DARK glass with only faint sky reflections (if the template glass is dark navy it stays deep navy blue, never light green, never turquoise, never beige), no curtains, no blinds, no colour variation from one bay to the next, "
           "no balconies. Keep the glass facade colour and the base exactly as in the template: do not turn the glass beige, brown or teal. Keep the thin antenna at the top if the template has one. "),
    ('eq_agence', "The whole ground floor shopfront is a continuous wall of DARK tinted glass in thin dark aluminium frames with a glass entrance door, soft sky reflections, a little warm light inside: never a solid wall, never plain panels, never bricks, never concrete. Every sign band, fascia, canopy, awning and pylon board stays a plain BLANK solid-colour panel in exactly the template colour: NO letters, NO numbers, NO symbols, NO logos, NO scribbles, NO fake text. Keep every awning, band and canopy colour exactly as in the template (a yellow awning stays yellow, a pink canopy stays pink, never green, never purple, never grey). "),
    ('eq_super', "The whole ground floor shopfront is a continuous wall of DARK tinted glass in thin dark aluminium frames with a glass entrance door, soft sky reflections, a little warm light inside: never a solid wall, never plain panels, never bricks, never concrete. Every sign band, fascia, canopy, awning and pylon board stays a plain BLANK solid-colour panel in exactly the template colour: NO letters, NO numbers, NO symbols, NO logos, NO scribbles, NO fake text. Keep every awning, band and canopy colour exactly as in the template (a yellow awning stays yellow, a pink canopy stays pink, never green, never purple, never grey). The car park is EMPTY: bare asphalt with crisp white parking-bay lines, no cars, no vehicles, no concrete blocks, no steps, no objects on it. "),
    ('eq_hyper', "The whole ground floor shopfront is a continuous wall of DARK tinted glass in thin dark aluminium frames with a glass entrance door, soft sky reflections, a little warm light inside: never a solid wall, never plain panels, never bricks, never concrete. Every sign band, fascia, canopy, awning and pylon board stays a plain BLANK solid-colour panel in exactly the template colour: NO letters, NO numbers, NO symbols, NO logos, NO scribbles, NO fake text. Keep every awning, band and canopy colour exactly as in the template (a yellow awning stays yellow, a pink canopy stays pink, never green, never purple, never grey). The car park is EMPTY: bare asphalt with crisp white parking-bay lines, no cars, no vehicles, no concrete blocks, no steps, no objects on it. "),
    ('eq_mall', "The whole ground floor shopfront is a continuous wall of DARK tinted glass in thin dark aluminium frames with a glass entrance door, soft sky reflections, a little warm light inside: never a solid wall, never plain panels, never bricks, never concrete. Every sign band, fascia, canopy, awning and pylon board stays a plain BLANK solid-colour panel in exactly the template colour: NO letters, NO numbers, NO symbols, NO logos, NO scribbles, NO fake text. Keep every awning, band and canopy colour exactly as in the template (a yellow awning stays yellow, a pink canopy stays pink, never green, never purple, never grey). The car park is EMPTY: bare asphalt with crisp white parking-bay lines, no cars, no vehicles, no concrete blocks, no steps, no objects on it. "),
    ('bou3_', "The shop awning keeps exactly the colour and stripes of the template (a yellow awning stays yellow), the shopfront stays a dark glass window with a door, the sign band is a plain blank panel with NO letters, NO symbols, NO scribbles; keep the roof structures of the template and do not add any. "),
    ('eq_banque', "It is a sober bank of a Western European city: a plain stone facade with regular tall windows and a simple stone door frame with at most two plain square pilasters; NO columns, NO pediment, NO portico, NO canopy on columns; the roof is a clean flat roof behind the stone parapet, grey, with no cube, no cap and no colour accent on it. "),
    ('eq_rd', "It is a plain modern research building: smooth white and grey facade with regular glazing, a glass entrance door, a dark grey band; the roof carries only ONE regular field of solar panels laid almost flat in tidy rows covering most of the roof, nothing else on it (no water tanks, no isolated tilted panel, no stacked cylinders). "),
    ('eq_mairie', "It is a Western European town hall: stone facade, slate roof, a clock tower; the entrance is a simple stone door frame, NO columns and NO pediment. "),
    ('eq_siege', "It is a sober corporate headquarters of glass and concrete, regular facade, flat roof with only a low plant room behind the parapet, no coloured roof parts, no columns or pediment. "),
    ('eq_hopital', "Keep the roof exactly as in the template: flat grey roof with a low plant room, no coloured cap, no dome, no added object. "),
    ('eq_police', "Keep the lit warm-yellow window and the glass shopfront at the entrance, keep the dark canopy over the door, the blue band under the first floor and the blue flag on its pole on the roof; "
                  "it is a civic building with a blue band along the ground floor, a blue rotating beacon light on a bracket above the entrance door and a round blue and white shield emblem on the wall beside the door, with no letters at all. No black triangles or stray dark shapes on the walls. "),
    ('spc_port', "It is a real container port terminal seen from the harbour side. A raised light-grey concrete quay with a straight clean edge, a yellow safety line, black cast-iron bollards and black rubber fenders, calm harbour water in front of it with small ripples and a little white foam along the hull; "
                 "a moored container ship with a dark navy hull, a thin red band at the waterline, a white superstructure with a red funnel at the stern, containers stacked on its deck, held to the bollards by mooring ropes; "
                 "two BLUE steel quay gantry cranes, each with four legs and cross bracing, a long lattice boom reaching out over the ship, an A-frame mast with stay cables, a grey machinery house, an operator cabin, thin hoist ropes and a spreader (the left crane lowers one container into the ship); "
                 "neat blocks of corrugated shipping containers in muted colours behind the cranes, a small flat-roofed terminal office building, one slim grey lamp post with a flat lamp head (no radar, no antenna). "
                 "The cranes stay blue steel lattice frames (never concrete, never beige) and every crane, container stack, the ship, the water and the quay stay exactly where they are in the template. "),
    ('hab_', "All windows and curved bay windows have real glass panes with soft sky reflections, glazing bars and curtains behind them, never plain black voids. Weathering varies naturally from one part of the facade to another: only light random staining, no repeated identical rust streaks. "),
    ('mai_', "Keep every window and shutter of the template; keep the thin roof antenna. "),
]


def extra_batiment(ident):
    for pre, txt in EXTRA_BAT:
        if ident.startswith(pre): return txt
    return ''


def prompt_batiment(ident, etages=None):
    p = prompt(sujet_batiment(ident, etages), 'batiment'); i = p.find(GARDE_GEOMETRIE[:30])
    ex = extra_batiment(ident)
    if not ident.startswith(('eq_agence', 'eq_super', 'eq_hyper', 'eq_mall', 'spc_port')): ex = ex + PLAUSIBILITE_ARCHI   # ces prompts approchent déjà la limite de 512 jetons
    return (p[:i] + ex + p[i:]) if (ex and i >= 0) else (ex + p)


if __name__ == '__main__':
    print(json.dumps(dict(version=STYLE_VERSION, exemple_vache=prompt_vache('debout'), exemple_terrain=prompt_terrain('herbe'), exemple_batiment=prompt_batiment('hau6_a', 6)), indent=1, ensure_ascii=False))
