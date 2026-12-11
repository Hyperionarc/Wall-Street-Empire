# Jouet : petite voiture a roues (plastique rouge, vitres bleues, roues noires et moyeux jaunes).
# Script de modelisation maison (licence du jeu). Metres, Z vers le haut.
caisse = box(1.6,0.8,0.32,z0=0.18) | bevel(vertical,0.14,3) | mat("caisse", color=(0.9,0.12,0.1), metallic=0.0, roughness=0.4)
vitres = box(0.74,0.62,0.26,z0=0.5) | bevel(vertical,0.16,3) | move(-0.1,0,0) | mat("vitres", color=(0.35,0.7,0.95), metallic=0.0, roughness=0.2)
toit = box(0.86,0.72,0.08,z0=0.76) | bevel(vertical,0.2,3) | move(-0.1,0,0) | mat("toit", color=(0.95,0.2,0.15), metallic=0.0, roughness=0.4)
montants = box(0.08,0.08,0.26,z0=0.5,at=[(-0.45,0.31,0),(-0.45,-0.31,0),(0.15,0.31,0),(0.15,-0.31,0)]) | mat("montants", color=(0.95,0.2,0.15), metallic=0.0, roughness=0.4)
roues = cyl(0.2,0.16,segs=16,axis=y,at=[(0.5,0.45,0.2),(-0.5,0.45,0.2),(0.5,-0.45,0.2),(-0.5,-0.45,0.2)]) | mat("roues", color=(0.08,0.08,0.09), metallic=0.0, roughness=0.8)
moyeux = cyl(0.1,0.18,segs=12,axis=y,at=[(0.5,0.46,0.2),(-0.5,0.46,0.2),(0.5,-0.46,0.2),(-0.5,-0.46,0.2)]) | mat("moyeux", color=(1.0,0.82,0.1), metallic=0.0, roughness=0.4)
phares = box(0.05,0.14,0.1,z0=0.34,at=[(0.8,0.25,0),(0.8,-0.25,0)]) | mat("phares", color=(1.0,0.95,0.6), metallic=0.0, roughness=0.3, emissive=(0.5,0.45,0.2))
