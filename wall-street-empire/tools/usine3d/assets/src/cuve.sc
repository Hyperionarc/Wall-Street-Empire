# Cuve de naphta et reacteur : cuve verticale a fond bombe, bande rouge de securite, echelle, passerelle, tuyauterie.
# Script de modelisation maison (licence du jeu). Metres, Z vers le haut.
cuve = revolve([(0.0,0.5),(0.8,0.5),(0.95,0.62),(0.95,2.8),(0.8,3.15),(0.45,3.4),(0.0,3.5)], segs=20) | mat("cuve", color=(0.92,0.94,0.96), metallic=0.3, roughness=0.35)
bande = cyl(0.965,0.4,segs=20,z0=1.7) | mat("bande", color=(0.9,0.15,0.1), metallic=0.0, roughness=0.5)
pieds = box(0.14,0.14,0.55,z0=0.0,at=[(0.65,0.65,0),(-0.65,0.65,0),(0.65,-0.65,0),(-0.65,-0.65,0)]) | mat("pieds", color=(0.3,0.33,0.38), metallic=0.3, roughness=0.5)
echelle = box(0.06,0.04,3.0,z0=0.3,at=[(1.0,-0.12,0),(1.0,0.12,0)]) | mat("echelle", color=(0.99,0.78,0.08), metallic=0.0, roughness=0.5)
barreaux = box(0.06,0.28,0.04,z0=0.5,at=[(1.0,0.0,0.3*i) for i in range(9)]) | mat("barreaux", color=(0.99,0.78,0.08), metallic=0.0, roughness=0.5)
passerelle = pipe(1.15,0.96,0.05,segs=20) | move(0,0,3.05) | mat("passerelle", color=(0.99,0.78,0.08), metallic=0.0, roughness=0.5)
event = cyl(0.07,0.5,segs=8,z0=3.45) | mat("event", color=(0.3,0.33,0.38), metallic=0.4, roughness=0.4)
tuyau = cyl(0.09,1.2,segs=10,axis=x,at=[(-1.5,0,0.9)]) | mat("tuyau", color=(0.2,0.5,0.9), metallic=0.3, roughness=0.4)
vanne = cyl(0.16,0.12,segs=10,axis=y,at=[(-1.7,0,0.9)]) | mat("vanne", color=(0.9,0.15,0.1), metallic=0.2, roughness=0.5)
