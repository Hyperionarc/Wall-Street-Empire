# Carton d'expedition : carton kraft ferme, ruban adhesif, etiquette blanche, fleches de manutention.
# Script de modelisation maison (licence du jeu). Metres, Z vers le haut.
carton = box(1.0,0.76,0.56,z0=0) | bevel(vertical,0.03,1) | mat("carton", color=(0.80,0.56,0.30), metallic=0.0, roughness=0.8)
ruban = box(0.16,0.78,0.58,z0=-0.01) | mat("ruban", color=(0.96,0.88,0.6), metallic=0.0, roughness=0.5)
rabat = box(1.0,0.012,0.012,z0=0.56) | mat("rabat", color=(0.55,0.36,0.17), metallic=0.0, roughness=0.8)
etiquette = box(0.3,0.012,0.22,z0=0.18) | move(-0.28,-0.38,0) | mat("etiquette", color=(1.0,1.0,1.0), metallic=0.0, roughness=0.6)
logo = box(0.16,0.014,0.07,z0=0.26) | move(-0.28,-0.38,0) | mat("logo", color=(0.1,0.4,0.85), metallic=0.0, roughness=0.6)
