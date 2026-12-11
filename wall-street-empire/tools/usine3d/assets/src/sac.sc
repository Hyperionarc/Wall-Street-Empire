# Sac de granules de resine : sac blanc coussin, bande bleue, quelques granules poses dessus.
# Script de modelisation maison (licence du jeu). Metres, Z vers le haut.
sac = box(1.0,0.64,0.36,z0=0) | bevel(all,0.14,3) | mat("sac", color=(0.95,0.93,0.86), metallic=0.0, roughness=0.7)
bande = box(0.32,0.68,0.37,z0=-0.005) | bevel(all,0.1,3) | mat("bande", color=(0.1,0.4,0.85), metallic=0.0, roughness=0.6)
etiquette = box(0.18,0.3,0.02,z0=0.365) | move(0,0,0) | mat("etiquette", color=(1.0,1.0,1.0), metallic=0.0, roughness=0.6)
granules = sphere(0.04,segs=6,rings=4,at=[(0.2+0.07*(i%3),-0.1+0.08*floor(i/3),0.34+0.01*(i%2)) for i in range(6)]) | mat("granules", color=(1.0,0.9,0.4), metallic=0.0, roughness=0.3)
