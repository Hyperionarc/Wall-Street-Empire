# Carte electronique : circuit imprime vert, puces noires, condensateurs, connecteur, plots dores.
# Script de modelisation maison (licence du jeu). Metres, Z vers le haut.
circuit = box(1.6,1.1,0.06,z0=0) | bevel(vertical,0.06,2) | mat("circuit", color=(0.05,0.55,0.22), metallic=0.0, roughness=0.5)
puce_a = box(0.36,0.36,0.07,z0=0.06) | mat("puce", color=(0.08,0.08,0.1), metallic=0.0, roughness=0.4)
puce_b = box(0.2,0.2,0.05,z0=0.06,at=[(-0.5,0.3,0),(0.45,-0.3,0)]) | mat("puce2", color=(0.08,0.08,0.1), metallic=0.0, roughness=0.4)
pattes = box(0.44,0.44,0.02,z0=0.06) | mat("pattes", color=(0.85,0.85,0.8), metallic=0.6, roughness=0.3)
condo = cyl(0.07,0.18,segs=16,z0=0.06,at=[(-0.6,-0.3,0),(-0.45,-0.3,0),(-0.3,-0.3,0)]) | mat("condo", color=(0.95,0.5,0.1), metallic=0.0, roughness=0.5)
resist = box(0.1,0.05,0.04,z0=0.06,at=[(0.1,0.4,0),(0.3,0.4,0),(0.5,0.4,0),(0.1,-0.45,0),(0.3,-0.45,0)]) | mat("resist", color=(0.85,0.8,0.65), metallic=0.0, roughness=0.5)
connecteur = box(0.6,0.16,0.14,z0=0.06) | move(0.05,-0.43,0) | mat("connecteur", color=(0.95,0.95,0.92), metallic=0.0, roughness=0.5)
plots = box(0.07,0.07,0.012,z0=0.06,at=[(-0.74,-0.45,0),(-0.74,-0.3,0),(-0.74,-0.15,0),(-0.74,0.0,0),(-0.74,0.15,0),(-0.74,0.3,0),(-0.74,0.45,0)]) | mat("plots", color=(0.95,0.75,0.2), metallic=0.8, roughness=0.3)
