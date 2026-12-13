"""Prompts du pilote aligné. Le gabarit est passé en image de référence : le texte décrit la matière, JAMAIS la géométrie (la géométrie vient du gabarit)."""
BLANC = "Plain pure white background."
MAGENTA = "Keep the flat plain light grey background exactly as in the template, nothing else in the background."


def sol(fond):
    return ("The ground is a perfectly flat surface of zero thickness that stops sharply and cleanly at the edge of the diamond: absolutely no soil cross-section, "
            "no earth layer, no rock side, no thickness, no cliff, no underground, nothing below the diamond edge. " + fond +
            " Realistic materials, warm afternoon sunlight from the upper left, soft shadows falling to the lower right. No text, no logo.")


TETE = ("Transform this simple 3D layout template into a highly detailed photorealistic 3D game render, from exactly the same camera, the same isometric angle, "
        "the same diamond-shaped ground footprint, the same building positions, sizes and proportions. ")
PROMPTS = {
    'fpig_6x6': TETE + ("Subject: a large modern pig farm on a flat square plot of olive-green grass. Two very long low red brick pig barns with dark grey corrugated roofs and small windows, "
                        "a smaller brick farrowing barn, a small brick technical building, two tall metal grain silos, a white feed truck parked on a concrete pad, gravel lanes, "
                        "six empty fenced pens with straw and bare earth, one fenced paddock, plenty of free open space between all the buildings. No animals, no people. ") + sol(BLANC),
    'usine_petite_f1': TETE + ("Subject: a small factory workshop on a flat square plot. One single compact industrial building with grey ribbed steel cladding walls and a low pitched roof with "
                               "skylights, a brick chimney, a small office annex, a loading door, a few pallets beside it, a concrete yard that covers the whole plot. ") + sol(MAGENTA),
    'eolienne': TETE + ("Subject: one wind turbine on a small flat square plot: a slender white tubular tower with a nacelle, a hub and three white blades, a small concrete base pad "
                        "and a small grey transformer cabin, short green grass on the rest of the plot. ") + sol(MAGENTA),
}

# CONTRÔLE NÉGATIF (preuve) : même prompt de la ferme SANS la phrase « sol plat d'épaisseur nulle » -> mesure du flanc brut
PROMPTS['fpig_6x6_controle'] = PROMPTS['fpig_6x6'].split('The ground is a perfectly flat surface')[0] + 'Pure white background. Realistic materials, warm afternoon sunlight from the upper left. No text, no logo.'
