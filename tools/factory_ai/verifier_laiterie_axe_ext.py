#!/usr/bin/env python3
"""Contrôles extérieur laiterie dans l'axe (ext v8) : verifier_laiterie7.verifier_ext sur le plan scenes_laiterie_axe.  verifier_laiterie_axe_ext.py DOSSIER [nom]"""
import os, sys, json
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import scenes_laiterie_axe as SA
sys.modules['scenes_laiterie7'] = SA
import verifier_laiterie7 as V
if __name__ == '__main__':
    d = sys.argv[1]; nom = sys.argv[2] if len(sys.argv) > 2 else 'ferme_bovins_ext_v8'; Rg, L = V.verifier_ext(d, nom)
    for x in Rg + L: print(f"{x['code']:5s} {'OUI' if x['ok'] else 'NON'}  {str(x['mesure'])[:120]}")
    json.dump(dict(geom=Rg, contenu=L), open(os.path.join(d, 'controles.json'), 'w'), indent=1, ensure_ascii=False)
    open(os.path.join(d, 'controles.md'), 'w').write(V.tableau_md("Contrôles de l'extérieur laiterie v8 (dans l'axe)", Rg, L))
