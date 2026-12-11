# Flacon d'emballage : bouteille en plastique blanc laiteux, etiquette orange, bouchon bleu.
# Script de modelisation maison (licence du jeu). Metres, Z vers le haut.
flacon = revolve([(0.0,0.0),(0.24,0.0),(0.3,0.05),(0.3,0.62),(0.26,0.78),(0.14,0.86),(0.13,0.95),(0.0,0.95)], segs=24) | mat("flacon", color=(0.93,0.96,0.98), metallic=0.0, roughness=0.3)
etiquette = cyl(0.31,0.22,segs=24,z0=0.2) | mat("etiquette", color=(0.98,0.45,0.08), metallic=0.0, roughness=0.5)
bandeau = cyl(0.314,0.07,segs=24,z0=0.28) | mat("bandeau", color=(1.0,0.95,0.85), metallic=0.0, roughness=0.5)
bouchon = cyl(0.17,0.2,segs=20,z0=0.93) | mat("bouchon", color=(0.1,0.35,0.85), metallic=0.0, roughness=0.4)
