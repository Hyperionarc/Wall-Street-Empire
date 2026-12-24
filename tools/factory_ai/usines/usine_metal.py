#!/usr/bin/env python3
"""Usine f2 « outillage / métal » : PLAN (source unique, en mètres) + équipements propres à l'atelier de transformation du métal.
Chaîne (recherche S9-S11) : barres et tôles reçues en D1 -> sciage -> découpe laser -> pliage -> soudage (cellule robot + poste manuel) -> peinture poudre + cuisson -> assemblage / contrôle -> palettes -> D2.
Flux en U comme les deux autres types : réception et expédition sur la même face +u ; les pièces circulent en bacs sur chariots (atelier de sous-traitance : pas de convoyeur continu)."""
import math, random
import usine_commun as C
from usine_commun import FZ
import usine_equip as E
import usine_base as BA
import usine_pain as PN
import blender_guichets_lib as L

NOM = 'Atelier de métallerie / outillage'
PALETTE = dict(brique1='#7d7468', brique2='#675f55', bardage='#8da0b3', bardage2='#a3b2c1', toit='#4f5861', accent='#e07d1a', accent2='#e8b81a', dado='#5f7f9e', mur_int='#e3e3de', socle='#8f9399', sol_int='#8f969c')
PLAN = BA.plan_f2('metal', NOM, PALETTE, jeu=dict(rec={'in': {'steel': 1}, 'out': {'hardware': 1}}, jobs=16, note='outillage : in steel, out hardware ; effectif visible 10 sur 16'),
                  echelle=dict(humain_m=1.75, compression='1 atelier sur 3 en parallèle (S9 : 3 quais, 9 personnes) ; potence murale de 1 t à la place du pont roulant (hall étroit) ; objets à taille réelle'),
                  points_extra={'pick_stock': (9.6, 2.4), 'poste_sc': (8.3, 3.6), 'poste_ls': (5.9, 3.9), 'poste_pb': (3.5, 3.9), 'poste_rc': (1.7, 6.5), 'poste_wm': (4.1, 6.05), 'poste_cb': (5.9, 6.15), 'poste_at': (9.05, 6.1), 'poste_qual': (8.0, 6.1), 'poste_mnt': (2.9, 6.5),
                                'pick_pal1': (9.55, 6.95)})
PLAN['ventilateurs'] = [3.2, 7.6]
EXTERIEUR = ('camion', 'silo', 'cuve', 'transformateur', 'compresseur', 'voiture', 'arbre', 'filtre')
EXTERIEUR_IDS = ('benne_ext',)
EQ = []


def eq(**k):
    EQ.append(k); return k


# --- extérieur ------------------------------------------------------------------------------------------------------------------------------------------------
eq(id='T1', type='camion', kind_c='plateau', u=11.0, v=2.7, hd=0, cab='#c4402a', body='#d6d2c4', bande='#e07d1a', quai='D1', fonction='livre barres, profilés et paquets de tôles', raison='livre les barres et tôles au quai de réception D1 (camion à plateau, chargement sanglé)', obstacle=False,
   charges=[(5.4, -0.42, 'barres', 1.0, 0), (5.4, 0.42, 'tole', 1.0, 0), (4.1, -0.42, 'barres', 1.0, 0), (4.1, 0.42, 'tole', 1.0, 0), (2.8, 0.42, 'tole', 1.0, 0)])
eq(id='T2', type='camion', kind_c='caisse', u=11.0, v=6.35, hd=0, cab='#2f5f9e', body='#e9e6dc', bande='#e07d1a', quai='D2', fonction='emporte les outils emballés (cartons sur palettes)', raison='emporte les palettes d\'outils emballés, en cours de chargement au quai D2', obstacle=False,
   charges=[(5.4, -0.85, 'cartons_outils', 1.0, 0), (5.4, 0.0, 'cartons_outils', 1.0, 0), (5.4, 0.85, 'cartons_outils', 1.0, 0), (4.1, -0.85, 'cartons_outils', 1.0, 0), (4.1, 0.0, 'cartons_outils', 0.75, 0)])
eq(id='azote', type='cuve', u=14.9, v=1.0, r=0.6, col='#eceff1', raison='réservoir d\'azote / oxygène liquide : gaz d\'assistance de la découpe laser (conduite vers le hall)', ports={'out': (0.0, 0.0)}, meta=dict(contenu='azote'))
eq(id='filtre', type='filtre', u=11.9, v=0.95, hd=0, fp=(-0.7, 0.7, -0.6, 0.6), raison='filtre à manches : aspire les poussières et fumées de découpe et de soudage (gaine vers le hall)')
eq(id='transfo', type='transformateur', u=17.0, v=9.0, hd=0, raison='transforme le courant haute tension en basse tension pour le laser, le robot et les fours')
eq(id='compresseur', type='compresseur', u=19.0, v=9.1, hd=0, raison='air comprimé pour la plieuse, la cabine de peinture et les outils pneumatiques')
eq(id='voiture1', type='voiture', u=13.7, v=9.0, hd=0, kind='utilitaire', col='#d8d8d2', raison='camionnette du chef d\'atelier, sur sa place', obstacle=False)
eq(id='benne_ext', type='benne', u=8.7, v=9.35, hd=0, col='#6a5244', contenu='ferraille', raison='benne à ferraille : chutes de découpe et pièces au rebut (collectées pour recyclage)')
eq(id='arbre1', type='arbre', u=1.2, v=9.95, h=4.0, r=1.2, raison='arbre d\'alignement (décor)', obstacle=False)
# --- réception ------------------------------------------------------------------------------------------------------------------------------------------------
eq(id='pal_tole', type='palette', u=9.85, v=1.45, hd=0, charge='tole', niveau=1.0, seed=1, raison='paquet de tôles reçu du camion T1, en attente de la découpe')
eq(id='tp1', type='transpalette', u=10.3, v=2.7, hd=180, charge='barres', niveau=0.7, seed=3, obstacle=False, raison='décharge un fagot de barres du camion T1 vers la scie (poussé par le réceptionnaire)')
# --- rangée A (flux vers -u) : sciage, découpe laser, pliage ------------------------------------------------------------------------------------------------------------
eq(id='SC', type='scie', u=8.3, v=2.7, hd=180, fp=(-0.9, 0.9, -0.5, 0.5), ports={'in': (-0.9, 0.0), 'out': (0.9, 0.0)}, raison='scie à ruban : débite les barres à longueur')
eq(id='LS', type='laser', u=5.9, v=2.7, hd=180, fp=(-1.3, 1.3, -0.75, 0.75), ports={'in': (-1.3, 0.0), 'out': (1.3, 0.0)}, raison='table de découpe laser : découpe les flans dans les tôles (gaz d\'azote, aspiration)')
eq(id='PB', type='plieuse', u=3.5, v=2.7, hd=180, fp=(-0.9, 0.9, -0.6, 0.6), ports={'in': (-0.9, 0.0), 'out': (0.9, 0.0)}, raison='presse plieuse : plie les flans (commande à pédale)')
eq(id='bac1', type='bacs', u=2.0, v=2.7, hd=0, fp=(-0.5, 0.5, -0.4, 0.4), plein=1.0, obstacle=False, raison='bac sur chariot : flans pliés, en route vers la soudure')
# --- rangée B (flux vers +u) : soudage, peinture poudre, assemblage -------------------------------------------------------------------------------------------------
eq(id='RC', type='cellule_robot', u=2.1, v=5.2, hd=0, fp=(-1.1, 1.1, -0.9, 0.9), ports={'in': (0.0, -0.9), 'out': (1.1, 0.0)}, raison='cellule de soudage robotisée : le robot soude les cadres posés sur le positionneur (barrière immatérielle côté opérateur)')
eq(id='WM', type='poste_soudure', u=4.1, v=5.2, hd=0, fp=(-0.7, 0.7, -0.45, 0.45), ports={'in': (-0.7, 0.0), 'out': (0.7, 0.0)}, raison='poste de soudage manuel : pièces unitaires et reprises (bras d\'aspiration des fumées)')
eq(id='CB', type='cabine_poudre', u=5.9, v=5.2, hd=0, fp=(-0.8, 0.8, -0.7, 0.7), ports={'in': (-0.8, 0.0), 'out': (0.8, 0.0)}, raison='cabine de peinture poudre : le peintre poudre les pièces suspendues au rail')
eq(id='CO', type='four_poudre', u=7.5, v=5.2, hd=0, fp=(-0.8, 0.8, -0.6, 0.6), ports={'in': (-0.8, 0.0), 'out': (0.8, 0.0)}, raison='four de cuisson de la poudre (200 °C, brûleur gaz) : le rail traverse la cabine puis le four')
eq(id='AT', type='table_assemblage', u=9.05, v=5.2, hd=0, L=0.9, w=0.8, h=0.9, ports={'in': (-0.45, 0.0), 'out': (0.0, 0.0)}, raison='table d\'assemblage, contrôle final et emballage des outils')
eq(id='bac2', type='bacs', u=3.2, v=4.0, hd=0, fp=(-0.5, 0.5, -0.4, 0.4), plein=0.5, obstacle=False, raison='bac sur chariot : pièces soudées, à moitié plein, en attente de la peinture')
eq(id='pal_exp2', type='palette', u=8.3, v=7.2, hd=0, charge='cartons_outils', niveau=0.45, seed=1, raison='palette en cours de remplissage : l\'assembleur y pose les cartons d\'outils')
eq(id='pal_exp1', type='palette', u=6.3, v=7.2, hd=0, charge='cartons_outils', niveau=1.0, seed=0, raison='palette de cartons finie, filmée, en attente de chargement par le cariste')
eq(id='CH', type='chariot', u=10.25, v=6.35, hd=0, charge='cartons_outils', niveau=1.0, seed=4, levee=0.15, col='#e07d1a', obstacle=False, raison='charge la palette de cartons sur le camion T2 (le chariot entre sur le plateau par le niveleur)', ports={'out': (1.5, 0.0)})
eq(id='arm1', type='armoire_elec', u=1.25, v=1.5, hd=0, fp=(-0.4, 0.4, -0.25, 0.25), raison='armoire générale : alimente le laser, le robot, la plieuse et les fours (câbles)')
eq(id='lav1', type='lavabo', u=3.3, v=9.28, hd=0, fp=(-0.4, 0.4, -0.3, 0.3), raison='lavabo / douche oculaire : lavage des mains avant de quitter l\'atelier')
eq(id='casiers', type='casiers', u=1.15, v=8.85, hd=90, fp=(-0.65, 0.65, -0.3, 0.3), raison='vestiaire : le personnel y range ses effets et prend ses EPI (casque, gants, lunettes)')
eq(id='pont', type='pont_roulant', u=4.5, v=0.0, hd=0, obstacle=False, raison='potence murale pivotante de 1 t : sert la plieuse et le laser pour poser les flans lourds (crochet au repos)')
PLAN['equipements'] = EQ

PLAN['flux'] = [
    dict(id='matiere_metal', mode='matiere', entree='route', sortie='route', note='barres / tôles -> sciage -> laser -> pliage -> soudage -> peinture -> assemblage -> palette -> camion (U)',
         aretes=[('route', 'quai_D1', 'camion'), ('seuil_D1', 'pick_stock', 'transpalette'), ('pick_stock', 'poste_sc', 'pied'), ('SC.out', 'LS.in', 'machine'), ('LS.out', 'PB.in', 'machine'), ('PB.out', 'poste_rc', 'pied'),
                 ('poste_rc', 'poste_wm', 'pied'), ('poste_wm', 'poste_cb', 'pied'), ('CB.out', 'CO.in', 'machine'), ('CO.out', 'AT.in', 'machine'), ('pick_pal1', 'seuil_D2', 'chariot'), ('quai_D2', 'route', 'camion')]),
    dict(id='matiere_gaz', mode='matiere', entree='azote', sortie='LS', note='azote liquide -> conduite -> laser', aretes=[('azote', 'LS.in', 'tuyau')]),
    dict(id='personnes_equipe', mode='personnes', entree='parking', sortie='parking', note='parking -> escalier -> annexe (vestiaire, lavabo) -> sas -> postes -> issue -> parking',
         aretes=[('parking', 'vestiaire', 'pied'), ('vestiaire', 'sas_hall', 'pied'), ('sas_hall', 'poste_pb', 'pied'), ('sas_hall', 'poste_at', 'pied'), ('sas_hall', 'poste_qual', 'pied'), ('sas_hall', 'poste_mnt', 'pied'), ('poste_at', 'sortie_issue', 'pied'), ('sortie_issue', 'parking', 'pied')]),
    dict(id='vehicules_cour', mode='vehicules', entree='route', sortie='route', note='route -> quais D1 et D2 -> route ; chariot confiné au hall et au quai',
         aretes=[('route', 'quai_D1', 'camion'), ('route', 'quai_D2', 'camion')]),
]
PLAN['acteurs'] = []
EPI = dict(extras=['vest_hv', 'casque', 'lunettes'], hat_col='#e8c21a')
ACTEURS = [
    dict(id='a_cariste', spec=('ouvrier_usine', dict(extras=['vest_hv', 'casque'], hat_col='#f0f0ec', skin='#8a5a3c')), pose='assis', siege='CH', ctx=dict(volant=True, volant_visible=True, siege=0.46),
         verbe='charge la palette', poste='CH', outil='chariot élévateur', tenue='casque, gilet HV, chaussures de sécurité', zone='quai D2'),
    dict(id='a_scieur', spec=('ouvrier_usine', dict(EPI)), pose='machine', u=8.3, v=3.55, z=FZ, hd=270, frame=1, verbe='scie les barres', poste='SC', outil='scie à ruban', tenue='casque, lunettes, gilet HV, gants', zone='hall'),
    dict(id='a_laser', spec=('technicienne', dict(extras=['vest_hv', 'lunettes', 'casque'], hat_col='#f0f0ec', vest_col='#e8641a')), pose='tablette', u=5.9, v=3.95, z=FZ, hd=270, frame=0, verbe='programme le laser', poste='LS', outil='tablette de pilotage', tenue='casque, lunettes, gilet HV', zone='hall'),
    dict(id='a_plieur', spec=('ouvrier_usine', dict(EPI, skin='#c58c62')), pose='machine', u=3.5, v=3.9, z=FZ, hd=270, frame=2, verbe='plie les flans', poste='PB', outil='pédale et butée', tenue='casque, lunettes, gilet HV, gants', zone='hall'),
    dict(id='a_soudeur', spec=('ouvrier_usine', dict(extras=['casque', 'lunettes'], hat_col='#3a3f46', skin='#e0b08c')), pose='travail_penche', u=4.1, v=5.95, z=FZ, hd=270, frame=0, ctx=dict(outil='main'), verbe='soude une pièce', poste='WM', outil='torche de soudage', tenue='casque de soudeur, gants, veste en cuir', zone='hall'),
    dict(id='a_peintre', spec=('ouvriere_usine', dict(extras=['blouse', 'casque'], hat_col='#f0f0ec', coat_col='#d9dde0')), pose='machine', u=5.9, v=6.15, z=FZ, hd=270, frame=3, verbe='poudre les pièces', poste='CB', outil='pistolet à poudre', tenue='combinaison, masque, gants', zone='hall'),
    dict(id='a_assembleur', spec=('ouvrier_usine', dict(EPI, skin='#7a4a30')), pose='porte_caisse', u=9.05, v=6.05, z=FZ, hd=125, frame=1, ctx=dict(carton=True), verbe='emballe les outils', poste='AT', outil='carton d\'outils', tenue='lunettes, gilet HV, gants', zone='hall'),
    dict(id='a_qualite', spec=('technicienne', dict(extras=['blouse', 'lunettes'])), pose='tablette', u=8.0, v=6.05, z=FZ, hd=270, frame=0, verbe='contrôle les cotes', poste='AT', outil='tablette + jauge', tenue='blouse, lunettes', zone='hall'),
    dict(id='a_mainteneur', spec=('ouvrier_usine', dict(EPI)), pose='travail_penche', u=2.7, v=6.5, z=FZ, hd=270, frame=0, ctx=dict(outil='main'), verbe='règle le robot', poste='RC', outil='clé à cliquet', tenue='casque, lunettes, gilet HV, gants', zone='hall'),
    dict(id='a_reception', spec=('ouvrier_usine', dict(extras=['vest_hv', 'casque'], hat_col='#f0f0ec', vest_col='#e8641a')), pose='machine', u=11.02, v=2.7, z=FZ, hd=180, frame=1, verbe='pousse le transpalette', poste='tp1', outil='transpalette', tenue='casque, gilet HV, chaussures de sécurité', zone='quai D1'),
    dict(id='a_chauffeur', spec=('conducteur_camion', dict()), pose='tablette', u=12.2, v=4.5, z=0.0, hd=270, frame=0, ctx=dict(support='presse_papiers'), verbe='signe le bon', poste='T1', outil='presse-papiers', tenue='gilet HV, chaussures de sécurité', zone='cour'),
    dict(id='a_arrivee', spec=('technicienne', dict()), pose='marche', u=10.9, v=8.45, z=0.0, hd=180, frame=1, verbe='rejoint son poste', poste='Pa', outil='aucun (arrive du parking)', tenue='blouse, lunettes', zone='cour'),
]


# --- équipements propres au métal ---------------------------------------------------------------------------------------------------------------------------------
def _gris(S): return E.M(S, 'machine_g', '#5c6770', 0.45, coat=0.4, bev=0.012)
def _bleu(S): return E.M(S, 'machine_b', '#2f5f9e', 0.4, coat=0.5, bev=0.012)


def _pieces(S, B, x0, x1, y0, y1, z, n, seed=1):
    rn = random.Random(seed)
    for k in range(n):
        cx = rn.uniform(x0, x1); cy = rn.uniform(y0, y1); a = rn.uniform(0.05, 0.12); b = rn.uniform(0.03, 0.08)
        with B.at(cx, cy, z, yaw=rn.uniform(0, 90)): B.box(E.M(S, 'piece_m', ['#9aa0a6', '#7d848b', '#b9bec2'][k % 3], 0.35, metal=0.9, bev=0.003), -a, a, -b, b, 0, 0.03 + 0.02 * (k % 3))


def scie(S, e):
    g = _gris(S); bleu = _bleu(S); inox = S.mats['inox']; fonce = S.mats['acier_fonce']
    with S.at(e['u'], e['v'], e['z'], e['hd']) as B:
        B.box(bleu, -0.4, 0.4, -0.45, 0.45, 0.0, 0.8); B.box(fonce, -0.42, 0.42, -0.47, 0.47, 0.0, 0.08)
        B.box(g, -0.4, 0.4, -0.45, 0.45, 0.8, 0.86)
        for zc in (1.0, 1.8): B.cyl(g, (-0.05, 0.36, zc), (-0.05, 0.52, zc), 0.32, 0.32, 20)                              # carters des volants
        B.box(g, -0.37, 0.27, 0.36, 0.52, 1.0, 1.8)
        B.box(fonce, 0.0, 0.015, 0.05, 0.36, 0.86, 1.8) if False else B.box(fonce, -0.05, -0.035, -0.3, 0.36, 0.86, 1.0)  # lame (bande) en descente vers l'étau
        B.box(E.M(S, 'etau', '#3a3f46', 0.5, metal=0.7, bev=0.005), 0.1, 0.35, -0.3, 0.1, 0.86, 1.0)                        # étau
        B.cyl(E.M(S, 'acier_brut', '#6f747a', 0.45, metal=0.9, bev=0.004), (-0.1, -0.15, 0.93), (1.4, -0.15, 0.93), 0.045, 0.045, 10)  # barre en cours de sciage (dépasse sur les rouleaux)
        for k in range(5): B.cyl(inox, (0.5 + k * 0.2, -0.4, 0.78), (0.5 + k * 0.2, 0.1, 0.78), 0.03, 0.03, 8)               # table à rouleaux
        B.box(fonce, 0.45, 1.05, -0.43, -0.4, 0.5, 0.8); B.box(fonce, 0.45, 1.05, 0.1, 0.13, 0.5, 0.8)
        B.box(E.M(S, 'panneau_cmd', '#26313d', 0.4, bev=0.01), -0.3, -0.05, -0.47, -0.44, 0.9, 1.2); B.box(S.mats['glow_vert'], -0.2, -0.15, -0.475, -0.46, 1.1, 1.15)
    S.reg(e['id'], 'machine', e['u'], e['v'], e['z'], e['hd'], raison=e['raison'], role='scie à ruban', amont='stock barres', aval='LS', ports=e.get('ports'), taille_m=[1.8, 1.0, 1.9])


def laser(S, e):
    g = _gris(S); jaune = S.mats['jaune']; fonce = S.mats['acier_fonce']; inox = S.mats['inox']; tole = E.M(S, 'tole_brute', '#aab0b6', 0.3, metal=0.95, bev=0.003)
    glow = C.glow('#9fd0ff', 9.0)
    with S.at(e['u'], e['v'], e['z'], e['hd']) as B:
        B.box(g, -1.2, 1.2, -0.7, 0.7, 0.1, 0.8); B.box(fonce, -1.22, 1.22, -0.72, 0.72, 0.0, 0.1)                       # bâti
        B.box(tole, -1.05, 1.05, -0.58, 0.58, 0.8, 0.84)                                                                    # tôle posée sur le caillebotis
        for k in range(9): B.box(E.M(S, 'decoupe', '#2a2d31', 0.8, bev=0), -0.9 + k * 0.22, -0.9 + k * 0.22 + 0.12, -0.45, 0.2, 0.841, 0.845)    # flans découpés (silhouettes sombres)
        for sd in (-1, 1): B.box(g, -1.15, 1.15, sd * 0.64 - 0.04, sd * 0.64 + 0.04, 0.84, 1.15)                           # rails du portique
        B.box(g, 0.1, 0.3, -0.68, 0.68, 1.1, 1.3); B.box(fonce, 0.12, 0.28, -0.1, 0.1, 0.92, 1.1); B.box(glow, 0.19, 0.21, -0.02, 0.02, 0.86, 0.92)   # portique + tête + point de coupe
        for (a, b) in ((-1.2, 1.2),): B.box(L.paint('#d8dde0', 0.35, alpha=0.3, bev=0, name='carter_laser'), a, b, 0.7, 0.72, 0.84, 1.5)
        B.box(g, -1.2, 1.2, -0.72, -0.7, 0.84, 1.5) if False else None
        for (x, y) in ((-1.2, 0.7), (1.2, 0.7), (-1.2, -0.7), (1.2, -0.7)): B.box(jaune, x - 0.03, x + 0.03, y - 0.03, y + 0.03, 0.84, 1.5)
        B.box(g, -1.0, -0.4, -0.5, -0.9 + 1.2 - 1.2, 0.0, 0.0) if False else None
        B.box(E.M(S, 'panneau_cmd', '#26313d', 0.4, bev=0.01), 0.9, 1.15, 0.72, 0.9, 0.95, 1.35); B.box(S.mats['glow_vert'], 0.95, 1.0, 0.9, 0.905, 1.25, 1.3)      # pupitre côté opérateur
        B.tube(E.M(S, 'tuyau_n', '#3a6ea5', 0.4, bev=0), [(1.2, -0.3, 0.3), (1.35, -0.3, 0.3), (1.35, -0.6, 1.2)], 0.03, seg=6)  # arrivée d'azote
    S.reg(e['id'], 'machine', e['u'], e['v'], e['z'], e['hd'], raison=e['raison'], role='découpe laser fibre 3 x 1,5 m (compressée)', amont='SC', aval='PB', ports=e.get('ports'), taille_m=[2.6, 1.5, 1.5])


def plieuse(S, e):
    bleu = _bleu(S); fonce = S.mats['acier_fonce']; inox = S.mats['inox']; tole = E.M(S, 'tole_brute', '#aab0b6', 0.3, metal=0.95, bev=0.003)
    with S.at(e['u'], e['v'], e['z'], e['hd']) as B:
        for sd in (-1, 1): B.prism_xz(bleu, [(-0.3, 0.0), (-0.3, 2.0), (0.3, 2.0), (0.3, 1.5), (0.0, 1.45), (0.0, 0.6), (0.3, 0.55), (0.3, 0.0)], sd * 0.75 - 0.08, sd * 0.75 + 0.08) if False else B.prism_xz(bleu, [(-0.35, 0.0), (-0.35, 2.0), (0.3, 2.0), (0.3, 1.6), (0.0, 1.55), (0.0, 0.0)], sd * 0.5 - 0.08, sd * 0.5 + 0.08)   # flancs en C
        B.box(fonce, -0.1, 0.25, -0.5, 0.5, 0.8, 0.95); B.box(inox, 0.0, 0.1, -0.5, 0.5, 0.95, 1.05)                          # table + matrice
        B.box(bleu, -0.2, 0.3, -0.5, 0.5, 1.5, 1.7); B.box(inox, 0.02, 0.1, -0.5, 0.5, 1.2, 1.5)                               # coulisseau + poinçon
        B.box(tole, -0.1, 0.9, -0.45, 0.45, 0.96, 0.975); B.prism_xz(tole, [(0.9, 0.975), (1.0, 0.975), (1.0, 0.5), (0.97, 0.5)] if False else [(0.9, 0.96), (0.93, 0.96), (0.93, 0.75), (0.9, 0.75)], -0.45, 0.45)   # tôle posée, une aile déjà pliée vers le bas
        B.box(S.mats['jaune'], 0.0, 0.5, 0.55, 0.75, 0.0, 0.08); B.box(fonce, 0.3, 0.52, 0.6, 0.7, 0.08, 0.3)                    # pédale + support
        B.box(E.M(S, 'panneau_cmd', '#26313d', 0.4, bev=0.01), -0.3, -0.1, -0.7, -0.5, 1.0, 1.3); B.box(S.mats['glow_ambre'], -0.25, -0.2, -0.7, -0.69, 1.2, 1.25) if False else None
        B.box(S.mats['jaune'], -0.35, 0.4, -0.52, -0.5, 0.0, 0.1)
        B.box(L.paint('#f4d12a', 0.5, alpha=0.35, bev=0, name='barriere_optique'), 0.35, 0.37, -0.45, 0.45, 0.85, 1.5)      # rideau lumineux
    S.reg(e['id'], 'machine', e['u'], e['v'], e['z'], e['hd'], raison=e['raison'], role='presse plieuse 100 t', amont='LS', aval='RC', ports=e.get('ports'), taille_m=[1.0, 1.2, 2.0])


def bacs(S, e):
    bleu = E.M(S, 'bac_b', '#2f6aa5', 0.45, bev=0.012)
    with S.at(e['u'], e['v'], e['z'], e['hd']) as B:
        for sx in (-0.35, 0.35):
            for sy in (-0.25, 0.25): B.box(S.mats['acier_fonce'], sx - 0.03, sx + 0.03, sy - 0.03, sy + 0.03, 0.0, 0.1)
        B.box(S.mats['acier_fonce'], -0.4, 0.4, -0.3, 0.3, 0.1, 0.16)
        B.box(bleu, -0.38, 0.38, -0.28, 0.28, 0.16, 0.55); B.box(E.M(S, 'bac_in', '#1e2a38', 0.8, bev=0), -0.34, 0.34, -0.24, 0.24, 0.5, 0.552)
        _pieces(S, B, -0.3, 0.3, -0.2, 0.2, 0.52 if e.get('plein', 1) > 0.7 else 0.3, int(10 * e.get('plein', 1)), seed=int(e['u'] * 10))
        B.box(S.mats['acier_fonce'], -0.45, -0.38, -0.3, 0.3, 0.45, 1.0); B.box(S.mats['acier_fonce'], -0.5, -0.36, -0.28, 0.28, 0.98, 1.02)
    S.reg(e['id'], 'chariot_bacs', e['u'], e['v'], e['z'], e['hd'], raison=e['raison'], plein=e.get('plein'), taille_m=[0.9, 0.6, 1.0])


def cellule_robot(S, e):
    jaune = S.mats['jaune']; noir = S.mats['noir']; orange = E.M(S, 'robot_o', '#e8641a', 0.35, coat=0.5, bev=0.01); gris = _gris(S); arc = C.glow('#bfe0ff', 12.0)
    with S.at(e['u'], e['v'], e['z'], e['hd']) as B:
        B.box(S.mats['acier_fonce'], -1.05, 1.05, -0.85, 0.85, 0.0, 0.05)                                                  # lisse de sol de la cellule
        grille = L.paint('#e8b81a', 0.5, alpha=0.16, bev=0, name='grillage_jaune')
        for (x0, x1, y0, y1) in ((-1.05, 1.05, -0.87, -0.83), (-1.07, -1.03, -0.87, 0.87), (1.03, 1.07, -0.87, 0.87)):  # 3 côtés grillagés (côté +y = opérateur)
            B.box(grille, x0, x1, y0, y1, 0.05, 1.8)
        for (px, py) in ((-1.05, -0.85), (1.05, -0.85), (-1.05, 0.85), (1.05, 0.85), (0.0, -0.85)): B.box(jaune, px - 0.04, px + 0.04, py - 0.04, py + 0.04, 0.0, 1.85)
        B.box(jaune, -1.07, 1.07, -0.89, -0.81, 1.8, 1.85)
        for (px, col) in ((-1.0, 'glow_rouge'), (1.0, 'glow_rouge')): B.box(S.mats[col], px - 0.03, px + 0.03, 0.86, 0.9, 1.5, 1.6)                 # barrière immatérielle (côté ouvert)
        B.box(noir, -1.05, -0.97, 0.84, 0.92, 0.0, 1.7); B.box(noir, 0.97, 1.05, 0.84, 0.92, 0.0, 1.7)
        # robot 6 axes : socle, épaule, bras, poignet, torche
        B.cyl(gris, (0.0, -0.45, 0.05), (0.0, -0.45, 0.5), 0.3, 0.3, 18); B.cyl(orange, (0.0, -0.45, 0.5), (0.0, -0.45, 0.8), 0.22, 0.22, 16)
        B.box(orange, -0.12, 0.12, -0.6, -0.3, 0.7, 1.0)
        B.prism_xz(orange, [(-0.1, 0.9), (0.1, 0.9), (0.55, 1.65), (0.35, 1.7)], -0.52, -0.38)                              # bras inférieur incliné
        B.prism_xz(orange, [(0.3, 1.6), (0.5, 1.7), (0.65, 0.95), (0.5, 0.9)], -0.5, -0.4) if False else B.prism_xz(orange, [(0.35, 1.6), (0.55, 1.68), (0.7, 1.25), (0.55, 1.2)], -0.5, -0.4)
        B.tube(E.M(S, 'torche', '#2a2d31', 0.5, metal=0.5, bev=0), [(0.62, -0.45, 1.25), (0.7, -0.35, 1.0), (0.62, -0.1, 0.85)], 0.025, seg=8)   # torche de soudage vers la pièce
        B.box(arc, 0.58, 0.64, -0.1, -0.04, 0.8, 0.86)                                                                       # arc
        # positionneur + pièce (cadre en tube) à souder
        B.box(gris, 0.25, 1.0, -0.2, 0.5, 0.05, 0.7); B.box(E.M(S, 'plateau_pos', '#8a9096', 0.4, metal=0.8, bev=0.005), 0.3, 0.95, -0.15, 0.45, 0.7, 0.74)
        for (a, b, c, d) in ((0.4, 0.85, -0.1, -0.06), (0.4, 0.85, 0.36, 0.4), (0.4, 0.44, -0.1, 0.4), (0.81, 0.85, -0.1, 0.4)): B.box(E.M(S, 'cadre_t', '#b5bbc0', 0.35, metal=0.9, bev=0.003), a, b, c, d, 0.74, 0.84)
        B.box(E.M(S, 'panneau_cmd', '#26313d', 0.4, bev=0.01), -0.6, -0.2, 0.9, 0.98, 1.0, 1.3); B.box(S.mats['glow_vert'], -0.5, -0.45, 0.98, 0.99, 1.2, 1.25)  # pupitre opérateur
        B.box(S.mats['inox'], -0.5, 0.5, -0.3, 0.3, 1.85, 2.15) if False else None
        B.prism_xz(S.mats['inox'], [(-0.6, 1.85), (0.6, 1.85), (0.4, 2.3), (-0.4, 2.3)], -0.4, 0.4); B.cyl(S.mats['inox'], (0.0, 0.0, 2.3), (0.0, 0.0, 2.9), 0.14, 0.14, 12)   # hotte d'aspiration au-dessus de la cellule
    S.reg(e['id'], 'machine', e['u'], e['v'], e['z'], e['hd'], raison=e['raison'], role='cellule robotisée de soudage MIG', amont='PB', aval='WM', ports=e.get('ports'), taille_m=[2.2, 1.8, 2.3])


def poste_soudure(S, e):
    g = _gris(S); fonce = S.mats['acier_fonce']; inox = S.mats['inox']; arc = C.glow('#bfe0ff', 12.0)
    with S.at(e['u'], e['v'], e['z'], e['hd']) as B:
        B.box(E.M(S, 'plateau_s', '#7d848b', 0.4, metal=0.9, bev=0.006), -0.7, 0.7, -0.45, 0.45, 0.82, 0.88)
        for sx in (-1, 1):
            for sy in (-1, 1): B.box(fonce, sx * 0.64 - 0.04, sx * 0.64 + 0.04, sy * 0.4 - 0.04, sy * 0.4 + 0.04, 0.0, 0.82)
        B.box(fonce, -0.64, 0.64, -0.4, 0.4, 0.2, 0.24)
        for k in range(3): B.box(S.mats['rouge'], -0.4 + k * 0.4, -0.34 + k * 0.4, -0.3, -0.24, 0.88, 0.98)                    # serre-joints
        B.box(E.M(S, 'cadre_t', '#b5bbc0', 0.35, metal=0.9, bev=0.003), -0.3, 0.3, 0.0, 0.04, 0.88, 0.96); B.box(arc, 0.28, 0.33, 0.0, 0.04, 0.9, 0.94)            # pièce + point d'arc
        B.cyl(fonce, (-0.6, 0.35, 0.88), (-0.6, 0.35, 1.9), 0.04, 0.04, 8); B.tube(inox, [(-0.6, 0.35, 1.9), (-0.2, 0.2, 1.75), (0.1, 0.05, 1.3)], 0.075, seg=10); B.cyl(inox, (0.1, 0.05, 1.3), (0.15, 0.04, 1.1), 0.17, 0.17, 12)    # bras d'aspiration des fumées
        B.box(E.M(S, 'poste_soud', '#2f6f4f', 0.4, bev=0.01), -0.6, -0.25, -0.35, -0.0, 0.0, 0.0) if False else B.box(E.M(S, 'poste_soud', '#2f6f4f', 0.4, bev=0.01), 0.45, 0.7, 0.5, 0.82, 0.0, 0.85)   # générateur de soudage
        B.box(E.M(S, 'rideau_soud', '#d8742a', 0.6, alpha=0.5, bev=0, name='rideau_soudeur') if False else L.paint('#d8742a', 0.6, alpha=0.3, bev=0, name='rideau_soudeur'), -0.7, 0.7, -0.5, -0.48, 0.1, 1.9)   # écran orange anti-éclats
        for sx in (-0.72, 0.72): B.box(fonce, sx - 0.03, sx + 0.03, -0.52, -0.46, 0.0, 1.95)
    S.reg(e['id'], 'machine', e['u'], e['v'], e['z'], e['hd'], raison=e['raison'], role='poste de soudage manuel TIG/MIG', amont='RC', aval='CB', ports=e.get('ports'), taille_m=[1.4, 0.9, 1.9])


def cabine_poudre(S, e):
    blanc = E.M(S, 'cabine_b', '#eceeed', 0.4, bev=0.012); inox = S.mats['inox']; fonce = S.mats['acier_fonce']
    with S.at(e['u'], e['v'], e['z'], e['hd']) as B:
        B.box(blanc, -0.8, 0.8, -0.7, 0.7, 0.1, 2.2); B.box(fonce, -0.82, 0.82, -0.72, 0.72, 0.0, 0.1); B.box(inox, -0.82, 0.82, -0.72, 0.72, 2.2, 2.26)
        B.box(E.M(S, 'ouverture', '#16181b', 0.8, bev=0), -0.55, 0.55, 0.7, 0.72, 0.3, 2.0)                                       # ouverture côté opérateur (+y)
        B.box(C.glow('#fff1cf', 3.0), -0.5, 0.5, 0.69, 0.7, 2.0, 2.06)                                                           # éclairage intérieur
        for sd in (-1, 1): B.box(inox, sd * 0.57 - 0.02, sd * 0.57 + 0.02, 0.7, 0.74, 0.28, 2.02)
        B.box(inox, -0.8, 0.8, -0.04, 0.04, 2.0, 2.04)                                                                          # rail aérien (traverse tout : cabine -> four)
        for k in range(4):                                                                                                      # pièces suspendues à poudrer / poudrées
            B.box(inox, -0.6 + k * 0.4 - 0.01, -0.6 + k * 0.4 + 0.01, -0.02, 0.02, 1.4, 2.0)
            B.box(E.M(S, 'poudre', ['#c4402a', '#e07d1a', '#2f5f9e', '#e8b81a'][k], 0.5, bev=0.004), -0.6 + k * 0.4 - 0.12, -0.6 + k * 0.4 + 0.12, -0.03, 0.03, 0.9, 1.4)
        B.box(blanc, 0.82, 1.05, -0.35, 0.35, 0.1, 1.3)                                                                          # bloc de filtration / récupération de poudre
        B.cyl(inox, (0.95, 0.0, 1.3), (0.95, 0.0, 2.7), 0.14, 0.14, 12)
        B.box(E.M(S, 'panneau_cmd', '#26313d', 0.4, bev=0.01), -0.7, -0.4, 0.72, 0.75, 1.0, 1.3); B.box(S.mats['glow_vert'], -0.62, -0.58, 0.75, 0.76, 1.2, 1.25)
        B.tube(E.M(S, 'flexible', '#2a2d31', 0.8, bev=0), [(0.3, 0.7, 1.0), (0.4, 0.95, 0.6), (0.6, 1.0, 0.05)], 0.02, seg=6)       # flexible du pistolet posé au sol
    S.reg(e['id'], 'machine', e['u'], e['v'], e['z'], e['hd'], raison=e['raison'], role='cabine de poudrage électrostatique', amont='WM', aval='CO', ports=e.get('ports'), taille_m=[1.6, 1.4, 2.3])


def four_poudre(S, e):
    gr = E.M(S, 'four_c', '#4a525a', 0.45, metal=0.6, bev=0.015); inox = S.mats['inox']; fonce = S.mats['acier_fonce']
    with S.at(e['u'], e['v'], e['z'], e['hd']) as B:
        B.box(fonce, -0.8, 0.8, -0.6, 0.6, 0.0, 0.2); B.box(gr, -0.8, 0.8, -0.6, 0.6, 0.2, 2.0); B.box(inox, -0.82, 0.82, -0.62, 0.62, 2.0, 2.06)
        for sd in (-1, 1):
            for k in range(3): B.box(inox, -0.7 + k * 0.5, -0.25 + k * 0.5, sd * 0.605 - (0.0 if sd > 0 else 0.01), sd * 0.605 + (0.01 if sd > 0 else 0.0), 0.3, 1.9)
        B.box(S.mats['noir'], -0.81, -0.79, -0.3, 0.3, 1.1, 1.95); B.box(S.mats['noir'], 0.79, 0.81, -0.3, 0.3, 1.1, 1.95)         # tunnel d'entrée / sortie du rail
        B.box(inox, -1.2, -0.8, -0.04, 0.04, 2.0, 2.04) if False else None
        B.box(C.glow('#ff7a1a', 9.0), 0.8, 0.805, -0.2, 0.2, 1.2, 1.22)
        B.box(E.M(S, 'panneau_cmd', '#26313d', 0.4, bev=0.01), -0.2, 0.2, 0.605, 0.63, 1.0, 1.4); B.box(S.mats['glow_ambre'], -0.1, -0.05, 0.63, 0.64, 1.3, 1.35)
        B.tube(E.M(S, 'gaz', '#e0b01a', 0.4, bev=0), [(0.5, -0.6, 0.15), (0.5, -2.28, 0.15)] if False else [(0.5, -0.4, 2.06), (0.5, -0.4, 2.7), (0.5, -2.28, 2.7)], 0.04, seg=8)   # gaz depuis le mur du fond
        B.box(S.mats['acier_fonce'], 0.4, 0.6, -2.31, -2.27, 2.55, 2.85)
        for k in range(2): B.box(E.M(S, 'poudre', ['#e07d1a', '#2f5f9e'][k], 0.5, bev=0.004), -0.3 + k * 0.5 - 0.1, -0.3 + k * 0.5 + 0.1, -0.03, 0.03, 1.3, 1.8)  # pièces visibles à l'entrée
        B.box(inox, -0.3 + 0.5 * 0 - 0.01, -0.29, -0.02, 0.02, 1.8, 2.0) if False else None
    S.reg(e['id'], 'machine', e['u'], e['v'], e['z'], e['hd'], raison=e['raison'], role='four de cuisson 200 °C (compressé)', amont='CB', aval='AT', ports=e.get('ports'), taille_m=[1.6, 1.2, 2.1])
    E.cheminee(S, dict(id='cheminee1', u=e['u'] + 0.0, v=e['v'], z=FZ + 2.06, h=PLAN['hall']['ridge'] + 1.2 - 2.06, r=0.13, source='CO', raison='évacue les gaz de combustion du four de poudre (panache discret)'))


def table_assemblage(S, e):
    E.table_atelier(S, dict(e, z=FZ))
    with S.at(e['u'], e['v'], FZ + 0.9, e['hd']) as B:
        for k in range(3):                                                                                               # outils finis : manche coloré + tête métallique, posés sur la table
            with B.at(-0.28 + k * 0.28, 0.0, 0.0, yaw=20 * k - 15):
                B.box(E.M(S, 'manche', ['#c4402a', '#e07d1a', '#2f5f9e'][k], 0.5, bev=0.006), -0.17, 0.17, -0.025, 0.025, 0.0, 0.03); B.box(E.M(S, 'tete', '#9aa0a6', 0.3, metal=0.9, bev=0.004), 0.12, 0.2, -0.06, 0.06, 0.0, 0.05)
        B.box(E.M(S, 'carton_fini', '#9c8a6d', 0.85, bev=0.006), 0.15, 0.45, -0.3, 0.1, 0.0, 0.2) if False else None


def pont_roulant(S, e):
    """Potence murale pivotante de 1 t (dans un hall de 7,4 m de large, une potence adossée au mur du fond dessert la découpe et la plieuse sans barrer la vue ni les allées) :
    colonne scellée au sol et fixée au mur, bras horizontal en profilé bleu, palan orange sur le bras, chaîne et crochet au repos près du sol (aucune charge en l'air)."""
    hl = S.plan['hall']; acier = S.mats['acier_fonce']; jaune = S.mats['jaune']; bleu = _bleu(S); u, v0 = e['u'], hl['v0'] + 0.42
    S.bx(acier, u - 0.25, u + 0.25, v0 - 0.14, v0 + 0.16, FZ, FZ + 0.05)                                                # platine de pied
    S.bx(bleu, u - 0.08, u + 0.08, v0 - 0.08, v0 + 0.08, FZ + 0.05, FZ + 4.3)                                            # colonne (HEA)
    for z in (FZ + 0.7, FZ + 3.6): S.bx(acier, u - 0.1, u + 0.1, hl['v0'] + 0.3, v0 - 0.06, z, z + 0.1)                  # pattes de fixation au mur
    S.bx(jaune, u - 0.12, u + 0.12, v0 - 0.12, v0 + 0.12, FZ + 0.0, FZ + 0.35) if False else None
    S.bx(bleu, u - 0.07, u + 0.07, v0 + 0.08, v0 + 3.1, FZ + 3.95, FZ + 4.15)                                           # bras (profilé en I)
    S.bx(acier, u - 0.05, u + 0.05, v0 + 0.3, v0 + 2.8, FZ + 3.55, FZ + 3.62); S.bx(acier, u - 0.04, u + 0.04, v0 + 0.1, v0 + 0.14, FZ + 3.62, FZ + 3.95)   # tirant de renfort
    vc = v0 + 2.3; S.bx(E.M(S, 'palan', '#e07d1a', 0.4, coat=0.5, bev=0.01), u - 0.14, u + 0.14, vc - 0.22, vc + 0.22, FZ + 3.55, FZ + 3.95)   # palan sous le bras
    S.tube_uv(S.mats['noir'], [(u, vc, FZ + 3.55), (u, vc, FZ + 1.9)], 0.012, seg=5); S.bx(S.mats['jaune'], u - 0.06, u + 0.06, vc - 0.04, vc + 0.04, FZ + 1.7, FZ + 1.92)   # chaîne + crochet
    S.reg(e['id'], 'potence', u, vc, FZ + 3.9, 0, raison=e['raison'], charge_t=1)


def cuve_azote(S, e):
    """Réservoir cryogénique d'azote : cuve verticale blanche à fonds bombés sur 4 pieds, vaporisateur à ailettes, conduite calorifugée vers le mur du hall, plaque de losange (pictogramme, sans texte)."""
    u, v, r = e['u'], e['v'], e['r']; m = E.M(S, 'cuve_n', '#eef1f2', 0.3, metal=0.5, bev=0.01); fonce = S.mats['acier_fonce']; z0, z1 = 0.7, 4.9
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2; S.bx(fonce, u + (r - 0.1) * math.cos(a) - 0.06, u + (r - 0.1) * math.cos(a) + 0.06, v + (r - 0.1) * math.sin(a) - 0.06, v + (r - 0.1) * math.sin(a) + 0.06, 0.0, z0 + 0.3)
    S.cyl_v(m, u, v, z0 + 0.3, z1 - 0.3, r, seg=28)
    S.cyl_v(m, u, v, z0, z0 + 0.3, r * 0.6, r, seg=28); S.cyl_v(m, u, v, z1 - 0.3, z1, r, r * 0.6, seg=28)
    S.cyl_v(E.M(S, 'bande_n', '#2f6aa5', 0.4, bev=0), u, v, z0 + 1.6, z0 + 1.75, r + 0.008, seg=28)
    S.cyl_v(S.mats['acier'], u, v, z1, z1 + 0.35, 0.05, seg=8)
    vx = u + r + 0.9                                                                                               # vaporisateur : 3 colonnes à ailettes
    for k in range(3):
        for sd in (0, 1): S.cyl_v(S.mats['inox'], vx + sd * 0.3, v + (k - 1) * 0.25, 0.1, 2.3, 0.09, seg=10)
    S.tube_uv(E.M(S, 'tuyau_n', '#3a6ea5', 0.4, bev=0), [(u + r, v, 1.2), (vx, v, 1.2), (vx, v - 0.25, 0.9)], 0.035, seg=8)
    S.tube_uv(E.M(S, 'tuyau_n2', '#c9d6e0', 0.5, bev=0), [(vx, v - 0.25, 2.3), (vx, 0.3, 2.3), (5.9, 0.3, 2.3), (5.9, 0.9, 2.3)], 0.035, seg=8)     # conduite inox : longe l'arrière du hall, traverse le mur du fond vers le laser
    for uu in (12.6, 14.4, 16.4): S.bx(fonce, uu - 0.04, uu + 0.04, 0.26, 0.34, 0.0, 2.27)                                                                      # potelets de la conduite
    for uu in (7.0, 9.0, 11.0): S.bx(fonce, uu - 0.03, uu + 0.03, 0.3, 0.5, 2.22, 2.3)                                                                      # consoles au mur
    S.reg(e['id'], 'cuve', u, v, 0.0, 0, raison=e['raison'], diametre_m=2 * r, hauteur_m=z1, **e.get('meta', {}))


def filtre(S, e):
    """Filtre à manches adossé au quai nord : caisson sur pieds, trémie à sacs, ventilateur ; la gaine traverse le mur +u à 4,5 m et longe le mur du fond (fixée par consoles) jusqu'au capot du laser."""
    u, v = e['u'], e['v']; hl = S.plan['hall']; m = E.M(S, 'filtre_c', '#9aa6ad', 0.4, metal=0.5, bev=0.01); fonce = S.mats['acier_fonce']; zd = FZ + 3.3; vd = hl['v0'] + 0.3 + 0.2
    S.bx(m, u - 0.55, u + 0.55, v - 0.45, v + 0.45, 1.6, 5.2); S.bx(fonce, u - 0.57, u + 0.57, v - 0.47, v + 0.47, 5.2, 5.26)
    S.B.prism_xz(m, [(u - 0.55 - C.CX, 1.6), (u + 0.55 - C.CX, 1.6), (u + 0.1 - C.CX, 0.8), (u - 0.1 - C.CX, 0.8)], C.CY - v - 0.45, C.CY - v + 0.45)           # trémie
    S.bx(S.mats['acier'], u - 0.12, u + 0.12, v - 0.12, v + 0.12, 0.3, 0.8)                                                                                   # sac de récupération
    for (px, py) in ((-0.45, -0.38), (0.45, -0.38), (-0.45, 0.38), (0.45, 0.38)): S.bx(fonce, u + px - 0.05, u + px + 0.05, v + py - 0.05, v + py + 0.05, 0.0, 1.6)
    S.bx(E.M(S, 'ventil', '#e07d1a', 0.4, coat=0.5, bev=0.01), u - 0.3, u + 0.3, v - 0.3, v + 0.3, 5.26, 5.8)
    S.cyl_v(S.mats['inox'], u, v, 5.8, 6.4, 0.11, seg=12)
    duct = E.M(S, 'gaine', '#cfd5d9', 0.35, metal=0.7, bev=0.004)
    S.tube_uv(duct, [(u - 0.4, vd, zd), (10.2, vd, zd), (5.9, vd, zd), (5.9, 2.7, zd), (5.9, 2.7, FZ + 1.55)], 0.17, seg=14)
    for uu in (9.6, 8.0, 6.4):                                                                                      # consoles de fixation au mur du fond
        S.bx(fonce, uu - 0.05, uu + 0.05, hl['v0'] + 0.3, vd + 0.1, zd - 0.28, zd - 0.2)
    S.reg(e['id'], 'filtre', u, v, 0.0, 0, raison=e['raison'], debit_m3h=4000)
    S.bx(S.mats['jaune'], u - 0.5, u + 0.5, v + 0.46, v + 0.5, 0.05, 0.35)


BUILD = dict(PN.BUILD)
BUILD.update(dict(scie=scie, laser=laser, plieuse=plieuse, bacs=bacs, cellule_robot=cellule_robot, poste_soudure=poste_soudure, cabine_poudre=cabine_poudre, four_poudre=four_poudre, table_assemblage=table_assemblage,
                  pont_roulant=pont_roulant, filtre=filtre, cuve=cuve_azote, benne=E.benne))
BUILD['lavabo'] = PN.lavabo; BUILD['casiers'] = PN.casiers


def decor(S):
    from usine_generique import decor_commun
    decor_commun(S)
    E.signal(S, 5.0, PLAN['hall']['v0'] + 0.31, FZ + 1.7, 'u', +1, 'danger', 'sig_laser')


def construire(S):
    import usine_generique as G
    return G.construire(S, __import__(__name__))


NARRATIF = dict(
    titre='Atelier de métallerie / outillage (famille 5, type f2) : plan de circulation avant dessin',
    synthese="Un atelier de transformation du métal en U dans un hall de 10,3 x 7,4 m sur quai surélevé : les barres et les tôles arrivent par le quai D1 (camion à plateau), traversent la rangée A (scie -> laser -> plieuse) vers le fond, "
             "repassent par la rangée B (soudage robot + manuel -> cabine de peinture poudre -> four -> assemblage) et sortent emballées par le quai D2 sur la même face. Les pièces circulent en bacs sur chariots (pas de convoyeur continu : atelier de série moyenne, S9). "
             "Une potence murale de 1 t dessert la découpe et la plieuse (le hall de 7,4 m ne justifie pas un pont roulant). Annexe : vestiaire, lavage, sas, comme les autres usines.",
    reseaux=[
        ('Matière', "barres et tôles : camion T1 -> transpalette -> aire de réception -> scie (barres) ou laser (tôles, posées à la potence si lourdes) -> plieuse -> bac sur chariot -> soudage -> peinture poudre (rail aérien) -> four -> table d'assemblage -> cartons -> palette -> cariste -> camion T2. "
                    "Gaz : azote liquide -> conduite -> laser ; poussières : machines -> gaine -> filtre à manches extérieur."),
        ('Personnes', "parking -> escalier -> annexe (vestiaire, lavabo) -> sas -> postes (scie, laser, plieuse, soudage, peinture, assemblage, contrôle) -> issue de secours -> cour ; même cheminement jaune que les autres usines, la voie du cariste est traversée au passage piéton marqué."),
        ('Véhicules', "route -> quais D1 et D2 -> route ; chariot élévateur confiné au hall et au quai ; la potence n'a pas de chemin au sol (crochet au repos entre deux levages)."),
    ],
    etats="Sale / propre : poussières et copeaux sous la scie et le laser, ferraille dans la benne, pièces peintes propres à l'aval. Plein / vide : bac plein devant la plieuse et bac à moitié devant la peinture, palette de cartons pleine et palette entamée, benne à ferraille remplie. "
          "Marche / arrêt : arc du robot et du soudeur allumés, tête laser lumineuse, four en chauffe (bouche orange), voyants verts, crochet de la potence au repos.",
    densite="11 humains actifs (cariste, scieur, opératrice laser, plieur, soudeur, peintre, assembleur, contrôleuse qualité, mainteneur, réceptionnaire, chauffeur) + 1 arrivante pour un effectif jeu de 16 emplois ; 100 % en EPI : casque, lunettes, gants, gilet haute visibilité, chaussures de sécurité, masque et combinaison en peinture, casque de soudeur.",
    compression="Découpe laser : table de 2,6 m (3 x 1,5 m réels) ; four de poudre : 1,6 m au lieu de 6 à 12 m ; 1 cellule robot au lieu d'une ligne ; objets à taille réelle, nombre d'éléments comprimé (échelle B).",
    portes="D1 et D2 : portes sectionnelles de quai 2,6 x 2,8 m ; Pa : porte de l'annexe (escalier de 7 marches) ; Pint : annexe -> hall ; Pissue : issue de secours verte sur la face +v.",
)
