# Boitier plastique avec couvercle (produit de l'usine plasturgie).
# Script de modelisation maison (licence du jeu). Metres, Z vers le haut ; le jeu recadre a la taille voulue.
corps = box(1.6,1.1,0.7,z0=0) | bevel(vertical,0.12,3) | shell(0.07,open_top=true) | mat("corps", color=(0.13,0.45,0.85), metallic=0.0, roughness=0.45)
couvercle = box(1.66,1.16,0.1,z0=0.7) | bevel(vertical,0.14,3) | mat("couvercle", color=(0.93,0.95,0.98), metallic=0.0, roughness=0.4)
nervure = box(1.2,0.7,0.05,z0=0.8) | bevel(vertical,0.08,2) | mat("nervure", color=(0.80,0.85,0.92), metallic=0.0, roughness=0.4)
agrafe = box(0.18,0.02,0.16,z0=0.55,at=[(-0.45,-0.58,0),(0.45,-0.58,0),(-0.45,0.58,0),(0.45,0.58,0)]) | mat("agrafe", color=(0.97,0.72,0.1), metallic=0.0, roughness=0.5)
