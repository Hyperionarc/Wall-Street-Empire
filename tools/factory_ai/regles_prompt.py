#!/usr/bin/env python3
"""Règles de prompt du PRODUCTEUR CLOUD, appliquées automatiquement (voir REGLES_PROMPT.md : ce qui marche, ce qui rate).
    prompt(sujet, genre) -> sujet + queue de style et de contraintes selon le genre.
Genres : objet, haut (objet très haut sur petit socle), batiment, ferme (annexes p5), vehicule, terrain (diorama sur dalle de sol en losange, comme les gisements/mines de phase2), personnage."""

STYLE = ("highly detailed realistic 3D game render in the style of a modern isometric real-time strategy game, rich believable materials, "
         "warm afternoon sunlight from the upper left, strong readable silhouette, seen from high above in isometric view with a 2:1 camera, "
         "no lettering, no logo, no text, no flags")

GENRES = {
    # un seul sujet, aucun sol : BiRefNet découpe mal les dalles claires (morceaux irréguliers)
    'objet': "single isolated object, no floor, no base slab, nothing else around it, ",
    'batiment': "no ground, no plot, no fence, no road, nothing around it, only the building itself on a thin flat plain base, realistic industrial scale (a delivery truck is about one tenth of the building length), ",
    'vehicule': ("the long axis of the vehicle runs from the upper left to the lower right of the image, the cab is at the lower right end and the rear at the upper left end, "
                 "alone, no road, no ground, no floor, nothing around it, "),
    # tuile de diorama : la dalle de terre en losange fait partie du sprite (emprise d'une case du jeu), bords nets, épaisseur visible
    'terrain': ("standing on a single square diorama ground tile seen as a diamond, with crisp straight edges and a visible thickness showing a cross-section of soil and rock below, "
                "the whole scene stays inside the diamond, nothing outside the tile, no sky, no horizon, "),
    # annexe de ferme p5 : un seul bâtiment compact qui tient sur UN losange de 512 px (= 1 case de 10 m, ~33 px/m), sans dalle ni bête ni tracteur
    'ferme': ("single compact farm building, small realistic scale, no ground, no floor, no base slab, no grass, no fence, no yard, no tractor, no animals, "
              "nothing around it, the walls stand directly on the plain background, its footprint fits inside a 2:1 diamond, "),
    # objet très haut (éolienne) : petit socle compact en losange, l'objet dépasse largement de la dalle
    'haut': ("single isolated tall object standing on a small compact diorama base tile seen as a diamond, with crisp straight edges and a visible thickness, "
             "the object rises far above the tile, nothing else around it, no sky, no horizon, "),
    # planche d'ouvriers i1 : quatre silhouettes du MEME personnage côte à côte (le découpage est fait par batch.spr_planche)
    'planche': ("a horizontal row of exactly four separate full-body figures of the very same worker, evenly spaced with clear empty gaps between them so that they never touch or overlap, "
                "each figure fully visible from head to feet, all four at the same size, all facing the lower right, nothing else in the image, no floor, no base slab, "),
    'planche_animal': ("a horizontal row of exactly four separate full-body views of the very same animal, evenly spaced with clear empty gaps between them so that they never touch or overlap, "
                       "each animal fully visible from head to feet, all four at the same scale, no floor, no base slab, no grass, no fence, nothing else in the image, "),
    'personnage': "a single person, full body, in the correct place and pose described, no floor, no base slab, nothing else around, ",
}


# texture de sol (lot i1) : vue de dessus, plane, sans perspective ; batch.spr_texture la rend sans bord puis la couche en losange 2:1
TAIL_SOL = ("flat orthographic top-down view filling the entire frame edge to edge, perfectly even soft lighting, no cast shadows, no objects, no people, no perspective, "
            "seamless tileable surface texture, highly detailed realistic material, no lettering, no logo, no text")


def prompt(sujet, genre='objet'):
    if genre == 'sol':
        return sujet.rstrip(' ,.') + ', ' + TAIL_SOL
    return sujet.rstrip(' ,.') + ', ' + GENRES[genre] + STYLE
