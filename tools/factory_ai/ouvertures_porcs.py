#!/usr/bin/env python3
"""Ouvertures de la porcherie, definies UNE fois en coordonnees EXTERIEURES (u, v du monde de l'ext) : l'exterieur v11 et l'interieur v10 les lisent toutes les deux (jumelles).
Interieur : u_int = u_ext - 4 ; v_int = v_ext - 27 (face avant ext v = 43 <-> v_int = 16 ; pignon u_ext = 52 <-> u_int = 48)."""
BU, BV = 4.0, 27.0
# face avant (sud, v=43), visible depuis l'ext : (u0, u1, z0, z1)
FEN_AVANT = [(14.5, 15.9, 2.2, 3.0), (28.4, 29.9, 2.2, 3.0)]
PORTES_AVANT = [(22.0, 24.6, 2.3), (33.1, 35.8, 2.4)]                  # portes de service a deux battants (u0, u1, hauteur)
QUAI = (43.3, 47.8)                                                      # porte du quai (rideau), deja dans la base de l'ext
PORTE_PIGNON = dict(u=52.0, v0=41.0, v1=42.5)                             # trappe a porcs du pignon (couloir exterieur)
# fenetres de toit : centre u, v (haut -> bas de pente), largeur (u), longueur le long de la pente
VELUX = [(14.0, 39.1), (23.0, 39.1), (32.0, 39.1), (41.0, 39.1)]
VX_L, VX_P = 1.2, 1.05
# cote interieur seulement (murs invisibles de l'ext) : fenetres du mur nord (fond), fenetres du pignon ouest, trappes de sortie vers le parc
FEN_NORD_INT = [(10.8, 12.3), (22.5, 24.0), (34.0, 35.5), (45.3, 46.8)]
FEN_OUEST_INT = [(2.0, 3.5), (12.6, 14.1)]                                # (v0, v1) sur le mur u=0
TRAPPES_NORD_INT = [(17.0, 18.0), (27.0, 28.0)]


def toit_z(v): return 3.8 + (43.0 - v) * 0.375                           # plan du pan visible (egout v=43 z 3,8 ; faite v=35 z 6,8)


def int_de_ext(u, v=None): return (u - BU, None if v is None else v - BV)
