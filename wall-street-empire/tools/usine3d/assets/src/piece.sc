# Piece technique : engrenage en plastique oriente, moyeu sombre et axe metallique.
# Script de modelisation maison (licence du jeu). Metres, Z vers le haut.
engrenage = gear(12, module=0.09, h=0.22) | move(0,0,0.11) | mat("engrenage", color=(1.0,0.55,0.05), metallic=0.0, roughness=0.45)
moyeu = cyl(0.22,0.34,segs=20,z0=0.0) | mat("moyeu", color=(0.2,0.22,0.26), metallic=0.1, roughness=0.5)
axe = cyl(0.08,0.4,segs=12,z0=0.0) | mat("axe", color=(0.8,0.82,0.86), metallic=0.6, roughness=0.3)
