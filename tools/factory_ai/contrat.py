"""Lecture du contrat de jeu (contrat_jeu.json, produit par extraire_contrat.py). Le générateur et le contrôleur n'utilisent QUE ce module."""
import json, os
ICI = os.path.dirname(os.path.abspath(__file__))
CHEMIN = os.path.join(ICI, 'contrat_jeu.json')
if not os.path.exists(CHEMIN):
    import extraire_contrat
    extraire_contrat.main()
C = json.load(open(CHEMIN, encoding='utf-8'))
TW, TH = C['projection']['TW'], C['projection']['TH']
PENTE = C['projection']['pente']
TOL_PENTE = C['projection']['tolerance_pente']
CASE_M = C['metrage']['case_m_dessin']
HPM = C['metrage']['hauteur_px_par_m']          # px (zoom de base) par mètre de hauteur
REC = C['recouvrement']
EMP = C['emprises']['valeurs']
FERMES = C['fermes_extensibles']
OBJ = C['objets_reels_m']
def emprise(type_jeu, force=None):
    """(w, h) en cases ; `force` seulement pour une ferme extensible (le contrat dit que n x n est valide)."""
    if force and type_jeu in FERMES['types'] and FERMES['taille_min_cases'] <= force[0] <= FERMES['taille_max_cases']:
        return tuple(force)
    return tuple(EMP[type_jeu])
