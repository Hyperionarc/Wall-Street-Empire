"""Catalogue des tuiles du terrain AAA : id -> générateur. Source unique du manifeste (maj_paquet.py) et du pilote de rendu (rendre.py)."""
import routes, sols, lieux

ROAD_SPR = ['route_isolee', 'route_bout_se', 'route_bout_nw', 'route_droite_nw', 'route_bout_sw', 'route_coude_se_sw', 'route_coude_sw_nw', 'route_t_ne',
            'route_bout_ne', 'route_coude_ne_se', 'route_coude_ne_nw', 'route_t_sw', 'route_droite_ne', 'route_t_nw', 'route_t_se', 'route_croix']
NV = {3: 6, 12: 6, 15: 3, 0: 2}
SOLS = [('herbe', sols.herbe_tile, 6), ('terre', sols.terre_tile, 4), ('gravier', sols.gravier_tile, 4), ('beton', sols.beton_tile, 9), ('pave', sols.pave_tile, 9), ('asphalte', sols.asphalte_tile, 6), ('esplanade', lieux.esplanade_tile, 6), ('hopital', lieux.hopital_tile, 5)]


GIS = [('houille', 2), ('roche', 2), ('rouille', 2), ('cuivre', 2), ('or', 2), ('sable', 2), ('petrole', 2)]
CHAMPS = [('nu', 2), ('ble_vert', 2), ('ble_mur', 2), ('mais', 2), ('colza', 2), ('plantation', 2), ('vigne', 2)]


def liste():
    """[(id, famille, variante, fabrique)]"""
    L = []
    for m, n in enumerate(ROAD_SPR):
        nv = NV.get(m, 3 if n.startswith(('route_t_', 'route_coude')) else 2)
        for v in range(nv): L.append(('ta_%s_%d' % (n, v), n, v, lambda m=m, v=v: routes.road_tile(m, v)))
    for nom, f, nv in SOLS:
        for v in range(nv): L.append(('ta_%s_%d' % (nom, v), nom, v, lambda f=f, v=v: f(v)))
    for fam, nv in GIS:
        for v in range(nv): L.append(('ta_gis_%s_%d' % (fam, v), 'gis_' + fam, v, lambda f=fam, v=v: sols.gisement_tile(f, v)))
    for fam, nv in CHAMPS:
        for v in range(nv): L.append(('ta_champ_%s_%d' % (fam, v), 'champ_' + fam, v, lambda f=fam, v=v: sols.champ_tile(f, v)))
    return L
