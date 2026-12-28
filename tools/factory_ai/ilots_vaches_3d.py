#!/usr/bin/env python3
"""Contrôle 3D des vaches de la scène (à appeler dans Blender, après Vaches3D.peupler) : îlots de maillage par vache.
Pour chaque vache (racine + enfants) : îlots connexes (arêtes) de tous les maillages ; chaque petit îlot est comparé au plus gros : distance minimale (m).
Une distance > 2 mm sans contact = pièce FLOTTANTE (lèvre, langue, oreille, œil détaché). Écrit un JSON + résumé."""
import json, bpy
import numpy as np
from mathutils import kdtree


def ilots(me):
    n = len(me.vertices); e = np.empty(len(me.edges) * 2, np.int64); me.edges.foreach_get('vertices', e); e = e.reshape(-1, 2)
    parent = np.arange(n)
    def find(x):
        while parent[x] != x: parent[x] = parent[parent[x]]; x = parent[x]
        return x
    for a, b in e.tolist():
        ra, rb = find(a), find(b)
        if ra != rb: parent[ra] = rb
    return np.array([find(i) for i in range(n)])


def analyser(col_nom='vaches3d', sortie=None, seuil_gap=0.01):
    """Par modèle unique : (1) îlots du maillage de robe hors du plus gros (morceaux détachés du corps) avec leur distance au plus gros ;
    (2) pour chaque autre pièce (œil, museau, langue, sabot, corne... d'après le nom du matériau) : distance de chaque îlot à la robe ; > seuil_gap = flottant."""
    col = bpy.data.collections[col_nom]; vus = {}; rapport = []; nb = 0
    roots = [o for o in col.objects if o.parent is None]
    for r in roots:
        nb += 1
        cle = tuple(sorted(c.data.name for c in r.children if c.type == 'MESH'))
        if cle in vus: continue
        robes = []; autres = []
        for c in r.children:
            if c.type != 'MESH' or not len(c.data.vertices): continue
            kind = c.data.materials[0].name if c.data.materials else '?'
            L = ilots(c.data); u, inv = np.unique(L, return_inverse=True)
            co = np.empty(len(c.data.vertices) * 3, np.float64); c.data.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
            M = np.array(c.matrix_world); co = co @ M[:3, :3].T + M[:3, 3]
            (robes if kind.startswith('robe') else autres).append((c.name, kind, co, inv, len(u)))
        if not robes: continue
        # (1) îlots de robe
        P = np.vstack([x[2] for x in robes]); lab = np.concatenate([x[3] + sum(y[4] for y in robes[:k]) for k, x in enumerate(robes)]); cnt = np.bincount(lab); big = int(np.argmax(cnt))
        kd = kdtree.KDTree(len(P)); [kd.insert(tuple(p), k) for k, p in enumerate(P)]; kd.balance()
        kdb = kdtree.KDTree(int(cnt[big])); [kdb.insert(tuple(p), k) for k, p in enumerate(P[lab == big])]; kdb.balance()
        det = []
        for j in range(len(cnt)):
            if j == big or cnt[j] == 0: continue
            Q = P[lab == j]; d = min(kdb.find(tuple(p))[2] for p in Q[:: max(1, len(Q) // 300)])
            det.append(dict(sommets=int(cnt[j]), gap_m=round(float(d), 4), centre=[round(float(x), 2) for x in Q.mean(0)], taille_m=[round(float(x), 3) for x in (Q.max(0) - Q.min(0))]))
        # (2) autres pièces
        pieces = {}
        for (nom, kind, co, inv, nu) in autres:
            for j in range(nu):
                Q = co[inv == j]; d = min(kd.find(tuple(p))[2] for p in Q[:: max(1, len(Q) // 200)])
                e = pieces.setdefault(kind, dict(ilots=0, flottants=0, gap_max_m=0.0)); e['ilots'] += 1; e['gap_max_m'] = max(e['gap_max_m'], round(float(d), 4)); e['flottants'] += int(d > seuil_gap)
        vus[cle] = dict(racine=r.name, robe_ilots_detaches=det, pieces=pieces)
    flot_robe = [dict(racine=v['racine'], **i) for v in vus.values() for i in v['robe_ilots_detaches'] if i['gap_m'] > 0.002]
    flot_pieces = [dict(racine=v['racine'], kind=k, **e) for v in vus.values() for k, e in v['pieces'].items() if e['flottants']]
    res = dict(vaches=nb, modeles_uniques=len(vus), robe_ilots_detaches=flot_robe, pieces_flottantes=flot_pieces, seuil_pieces_m=seuil_gap)
    if sortie: json.dump(dict(resume=res, detail=list(vus.values())), open(sortie, 'w'))
    print('ILOTS : %d vaches, %d modeles uniques ; ilots de robe detaches (gap > 2 mm) : %d ; pieces (oeil, museau, langue...) a plus de %.0f mm de la robe : %d' % (nb, len(vus), len(flot_robe), seuil_gap * 1000, len(flot_pieces)))
    kinds = {}
    for v in vus.values():
        for k, e in v['pieces'].items(): z = kinds.setdefault(k, [0, 0, 0.0]); z[0] += e['ilots']; z[1] += e['flottants']; z[2] = max(z[2], e['gap_max_m'])
    for k, (n_, f_, g_) in sorted(kinds.items()): print('  piece %-12s %4d ilots, %3d flottants, ecart max a la robe %.1f mm' % (k, n_, f_, g_ * 1000))
    for f in flot_robe[:15]: print('  ROBE-DETACHE', f)
    return res
