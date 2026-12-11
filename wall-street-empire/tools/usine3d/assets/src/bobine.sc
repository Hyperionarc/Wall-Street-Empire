# Bobine de cable : deux joues en plastique noir, fil de cuivre orange enroule, bout de cable libre.
# Script de modelisation maison (licence du jeu). Metres, Z vers le haut (axe de la bobine vertical).
joues = cyl(0.5,0.06,segs=28,z0=0) | add(cyl(0.5,0.06,segs=28,z0=0.54)) | mat("joues", color=(0.12,0.13,0.15), metallic=0.0, roughness=0.6)
fil = cyl(0.4,0.48,segs=28,z0=0.06) | mat("fil", color=(0.95,0.42,0.12), metallic=0.5, roughness=0.35)
noyau = cyl(0.09,0.66,segs=16,z0=0.0) | mat("noyau", color=(0.78,0.8,0.84), metallic=0.5, roughness=0.4)
bout = tube([(0.38,0.0,0.3),(0.62,0.05,0.3),(0.78,0.2,0.2),(0.8,0.4,0.04)], r=0.035) | mat("bout", color=(0.98,0.5,0.15), metallic=0.4, roughness=0.4)
