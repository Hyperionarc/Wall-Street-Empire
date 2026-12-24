#!/usr/bin/env python3
"""Génère PLAN_<type>.md (porte P1 : relecture du plan SANS image) depuis le PLAN (source unique) + la preuve de flux. Usage : python3 usine_plan_md.py pain"""
import os, sys, json, importlib, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(HERE))
import usine_flux as F


def main(t):
    mod = importlib.import_module('usine_' + t); P = mod.PLAN; N = mod.NARRATIF
    ok, rap = F.verifier_flux(P, verbose=False)
    out = os.path.join(HERE, t); os.makedirs(out, exist_ok=True)
    F.schema(P, rap, os.path.join(out, 'schema_flux.png')); json.dump(rap, open(os.path.join(out, 'verif_flux.json'), 'w'), ensure_ascii=False, indent=1)
    hl, an = P['hall'], P['annexe']; L = []
    L.append('# PLAN_%s : %s\n' % (t, N['titre']))
    L.append('> Gate P1 (relecture du plan SANS image). Source unique : `tools/factory_ai/usines/usine_%s.py` (dict `PLAN`). Ce fichier est GÉNÉRÉ : `python3 tools/factory_ai/usines/usine_plan_md.py %s`. Recherche : `RECHERCHE_USINES.md`.\n' % (t, t))
    L.append('## 1. Synthèse\n\n' + N['synthese'] + '\n')
    L.append('Parcelle f2 = 20 x 10 m (2 x 1 cases, 1 case = 10 m, échelle B). Hall %.1f x %.1f m, égout +%.1f m, faîtage +%.1f m au-dessus du plancher ; annexe %.1f x %.1f m, hauteur %.1f m ; plancher et quai à +1,15 m (camion sec : 46 pouces, source S4).\n' % (hl['u1'] - hl['u0'], hl['v1'] - hl['v0'], hl['eave'], hl['ridge'], an['u1'] - an['u0'], an['v1'] - an['v0'], an['h']))
    L.append('## 2. Schéma de flux (preuve par grille de marche à 25 cm)\n\n![schéma](%s/schema_flux.png)\n' % t)
    L.append('Résultat de `verifier_flux` : **%s**. Largeur libre minimale mesurée par flux : %s.\n' % (rap['resume'], ', '.join('%s %s m' % (k, v) for k, v in rap['largeur_min_m'].items() if v)))
    L.append('Méthode : plan -> empreintes -> grille 25 cm ; piéton = case libre à 0,30 m de tout obstacle, chariot = 0,70 m ; une arête `machine` exige des ports à moins de 0,6 m, une arête `convoyeur` un convoyeur dont les extrémités touchent les ports (0,45 m). '
             'Limite honnête : la preuve est géométrique sur le plan ; elle ne vérifie pas les hauteurs (passage sous un convoyeur).\n')
    L.append('## 3. Les trois réseaux\n')
    for (n, txt) in N['reseaux']: L.append('- **%s** : %s' % (n, txt))
    L.append('\nDétail des arêtes vérifiées :\n\n| flux | de | vers | moyen | résultat |\n|---|---|---|---|---|')
    for fl in rap['flux']:
        for ar in fl['aretes']: L.append('| %s | %s | %s | %s | %s |' % (fl['id'], ar['a'], ar['b'], ar['moyen'], 'OK' if ar['ok'] else 'RUPTURE : ' + ar['detail']))
    L.append('\n## 4. Inventaire « rien sans raison » (une ligne par élément : ce qu\'il fait, ce qui le porte, d\'où il vient / où il va)\n\n| id | type | position (u, v) m | cap | rôle / raison |\n|---|---|---|---|---|')
    for e in P['equipements']: L.append('| %s | %s | %.2f, %.2f | %s° | %s |' % (e['id'], e['type'], e['u'], e['v'], int(e.get('hd', 0)), e.get('raison', '')))
    L.append('\nÉléments de coque : toit à deux pans (lanterneaux, panneaux PV, solin de cheminée), bardage sur socle brique, 2 gouttières avec descentes, escalier extérieur et auvent de l\'annexe, groupe de ventilation sur le toit de l\'annexe, bornes jaunes, caniveau de quai, marquages.\n')
    L.append('## 5. Portes\n\n' + N['portes'] + '\n')
    L.append('## 6. Acteurs (un verbe, un poste, un outil, une tenue)\n\n| id | métier | verbe | poste | outil | tenue |\n|---|---|---|---|---|---|')
    for a in mod.ACTEURS:
        base = a['spec'][0]; L.append('| %s | %s | %s | %s | %s | %s |' % (a['id'], base, a['verbe'], a['poste'], a['outil'], a['tenue']))
    L.append('\n## 7. États, densité, compression\n\n- **États.** ' + N['etats'] + '\n- **Densité.** ' + N['densite'] + '\n- **Compression (échelle B).** ' + N['compression'] + '\n')
    L.append('## 8. Extérieur / intérieur (même parcelle, même empreinte, mêmes équipements)\n\n| vue | contenu | différence |\n|---|---|---|\n| extérieur | bâtiment fermé, toit, 2 camions, silos, cheminée, utilités, parking | murs et toit complets |\n'
             '| intérieur | coupe isométrique : toit et murs +u / +v ôtés au-dessus de 0,5 m, encadrements de portes conservés, toit du fourgon T1 ôté | seule la coque change : positions, cotes et équipements sont identiques (même `PLAN`) |\n')
    L.append('## 9. Ce que le relecteur P1 doit vérifier (sans image)\n\n1. Chaque flux de matière a une entrée et une sortie ; aucune impasse (tout ce qui entre, ressort : produit, rebut ou emballage).\n2. Chaque zone fermée a une porte (+u ou +v) et chaque porte a un cheminement libre des deux côtés.\n'
             '3. Les trois réseaux (matière, personnes, véhicules) ne se croisent qu\'à des endroits protégés (passage piéton marqué, feu de quai).\n4. Chaque machine a un amont, un aval, une alimentation (électricité / gaz / air) et un opérateur, ou la raison de son absence.\n'
             '5. Les chiffres de la compression sont annoncés ci-dessus et ne contredisent pas la recherche.\n')
    L.append('## 10. Statut\n\nPlan rédigé et prouvé par le producteur ; **relecture P1 indépendante : non effectuée** (aucun relecteur indépendant n\'est joignable depuis ce run). Le rendu a été lancé à titre PROVISOIRE ; tout écart relevé en P1 reprend le dessin.\n')
    open(os.path.join(HERE, 'PLAN_%s.md' % t), 'w').write('\n'.join(L)); print('PLAN_%s.md écrit' % t, rap['resume'])


if __name__ == '__main__': main(sys.argv[1])
