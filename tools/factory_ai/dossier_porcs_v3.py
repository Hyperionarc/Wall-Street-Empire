#!/usr/bin/env python3
"""DOSSIER DE CONCEPTION du site porcin v3 (dérivé de RECHERCHE_FERMES_REELLES.md). Une seule source de vérité, lue par le gabarit (scenes_porcs3.py),
la pose des sprites (porcs_v3_compose.py) et le contrôleur (verifier_porcs_v3.py).
Repère : plan 6 x 6 cases = 60 x 60 m ; u vers le bas-droite de l'écran, v vers le bas-gauche ; le bâtiment a son long pan avant côté +v (route).
Zones (schéma IFIP / DRAAF, voir la recherche) : ZONE D'ÉLEVAGE = bâtiment + parc (jamais de véhicule) ; ZONE PROFESSIONNELLE = quai, silos, fosse, tonne (véhicules de service) ;
ZONE PUBLIQUE = route, parking, aire d'équarrissage, bureau/sas côté route."""
HERBE = (135, 146, 82)
EMPRISE = (6, 6)
BAT = dict(bu0=4.0, bv0=27.0, L=48.0, W=16.0, egout=3.8, faite=6.8, mur=(172, 100, 78), toit=(122, 128, 126))      # 48 x 16 m : le MÊME bâtiment que la coupe intérieure verrouillée
PORTES_X = [5.0, 18.0, 29.0]                                      # portes sur le long pan avant (x = 5 : porte du sas sanitaire, cachée par le bureau)
QUAI = dict(x0=36.0, x1=46.0, prof=3.5, haut=1.3)                 # quai SURÉLEVÉ (pas de rampe), face verticale, escalier à gauche ; u = 40..50
ROUTE = (0.0, 56.8, 60.0, 59.4)                                   # bande d'asphalte le long du bord bas-gauche (u0, v0, u1, v1)
# SILOS : 3 silos IDENTIQUES alignés en une rangée contre le pignon droit (même emplacement que la v2, approuvé), pas de tailles croissantes
SILOS = [('aliment', 55.7, 30.0, 1.6, 8.4), ('aliment', 55.7, 34.5, 1.6, 8.4), ('aliment', 55.7, 39.0, 1.6, 8.4)]
PARC = [(0.8, 0.8), (59.2, 0.8), (59.2, 25.5), (0.8, 25.5)]      # grand parc de terre battue DERRIÈRE le bâtiment (zone d'élevage), clôturé
ABRI = (8.0, 3.5, 19.0, 10.5)                                     # abri ouvert à toit (u0, v0, u1, v1)
BAUGE = [(36, 11), (42, 9.5), (48, 11.5), (49.5, 16.5), (43, 18.8), (36.5, 16)]
DALLE_AUGES = (20.0, 3.0, 44.0, 6.4)                              # dalle béton + 3 auges d'acier le long du fond (FLUX)
BUREAU = dict(u0=6.0, v0=43.0, u1=13.0, v1=47.5, h=2.9)           # bureau/vestiaire/sas sanitaire collé au long pan avant, porte côté parking (unique entrée du personnel)
FOSSE = dict(u=26.0, v=49.6, r=4.2, h=2.6)                        # fosse à lisier ronde en béton, couverte
STAND_TONNE = (20.0, 52.5, 34.0, 56.8)                            # aire de pompage (béton) contre la route, au pied de la fosse
BETON, ASPHALTE = (176, 176, 170), (92, 94, 98)
PAD_EQUARRISSAGE = (0.6, 49.5, 6.4, 56.8)                         # dalle béton de l'aire d'équarrissage, près de l'entrée (zone publique)
PARKING = (7.6, 49.5, 19.6, 56.8)
SENTIER = (8.4, 47.5, 10.4, 49.5)                                 # cheminement parking -> bureau
APRON_QUAI = (38.6, 46.5, 51.6, 56.8)                             # asphalte devant le quai (camion de porcs)
COULOIR_ALIMENT = (56.2, 41.0, 59.6, 56.8)                        # voie du camion d'aliment, le long des silos
# --- véhicules (sprites) : (nom, u, v, cap, facteur)
VEHICULES = [('camion_betail', 45.0, 51.6, 'v', 1.05),            # UNE cabine, l'arrière collé à la face du quai (v = 46,5) ; le chargement va du quai à la caisse
             ('camion_citerne', 58.0, 48.8, 'v', 1.0),            # camion d'aliment : livre aux silos (tuyau souple de l'arrière du camion au raccord du dernier silo)
             ('tracteur_tonne', 28.5, 55.7, 'u', 1.0)]            # tracteur + tonne à lisier garés au pied de la fosse
VOITURES = [('voiture_a', 10.3, 53.0, 'v'), ('voiture_b', 13.3, 53.2, 'v'), ('voiture_c', 16.3, 52.9, 'v')]
BACS = [('bac_equarrissage', 5.5, 52.2), ('bac_equarrissage', 3.6, 53.5)]
OUVRIERS = [('ouvrier', 41.4, 44.6, 1.3, 'quai'), ('ouvrier_marche', 9.4, 48.6, 0.0, 'sas'), ('ouvrier_orange', 54.8, 53.6, 0.0, 'silos'), ('ouvrier', 30.8, 52.6, 0.0, 'fosse'), ('ouvrier', 1.9, 51.4, 0.0, 'equarrissage')]
EFFECTIF_PARC = (45, 60)
E_PORC = 2.0
# --- règles F vérifiables (seuils) : voir verifier_porcs_v3.py
REGLES = dict(silos_identiques=True, silos_max=3, silos_min=2, parc_min_pct=38.0, vide_max_pct=6.0, vide_rayon_max_m=6.5, elements_logistiques_min=8, ouvriers_min=3,
              engins_min=3, porcs_min=45, porcs_max=60, iou_min=0.90)
