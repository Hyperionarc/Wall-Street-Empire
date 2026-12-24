#!/usr/bin/env python3
"""Usine f2 « confection » (habillement) : PLAN (source unique, en mètres) + équipements propres à la chaîne textile.
Chaîne (recherche S6-S8) : rouleaux de tissu reçus en D1 -> étalage et coupe (table de 3,6 m) -> paquets sur chariots -> ligne de couture (5 postes, opératrices assises) -> repassage vapeur -> contrôle / pliage -> cartons -> palettes -> D2.
Flux en U, réception et expédition sur la même face +u, comme les deux autres types."""
import math, random
import usine_commun as C
from usine_commun import FZ
import usine_equip as E
import usine_base as BA
import usine_pain as PN
import blender_guichets_lib as L

NOM = 'Atelier de confection (habillement)'
PALETTE = dict(brique1='#c9a57c', brique2='#b58d63', bardage='#ece4cf', bardage2='#f3ecd9', toit='#9b5a47', accent='#2f8f8f', accent2='#e0a21f', dado='#4d8d8a', mur_int='#f1ece0', socle='#b4ac9c', sol_int='#a9aea2', crepi='#efe4c9')
PLAN = BA.plan_f2('confection', NOM, PALETTE, jeu=dict(rec={'in': {'fabric': 1}, 'out': {'tshirt': 1}}, jobs=16, note='confection : in fabric, out tshirt ; effectif visible 12 sur 16'),
                  echelle=dict(humain_m=1.75, compression='5 postes de couture sur 40 à 60 réels (S6, S8) ; table de coupe de 3,6 m (15 à 30 m réels) ; objets à taille réelle'),
                  points_extra={'pick_rouleau': (9.6, 2.35), 'poste_ct': (7.0, 3.75), 'poste_cut_out': (4.55, 3.85), 'c1': (1.5, 3.85), 'c2': (2.65, 3.85), 'c3': (3.8, 3.85), 'c4': (4.95, 3.85), 'c5': (6.1, 3.85),
                                'poste_press': (7.6, 6.15), 'poste_qt': (9.05, 6.15), 'poste_mnt': (3.2, 6.15), 'pick_pal1': (9.55, 6.95)})
EXTERIEUR = ('camion', 'silo', 'transformateur', 'compresseur', 'voiture', 'arbre')
EXTERIEUR_IDS = ('benne_ext',)
EQ = []


def eq(**k):
    EQ.append(k); return k


eq(id='T1', type='camion', kind_c='caisse', u=11.0, v=2.7, hd=0, cab='#5a7f4a', body='#efece2', bande='#2f8f8f', quai='D1', fonction='livre les rouleaux de tissu sur palettes', raison='livre les rouleaux de tissu au quai D1 (fourgon à rideau latéral relevé, en cours de déchargement)', obstacle=False,
   charges=[(5.4, -0.85, 'rouleaux', 1.0, 0), (5.4, 0.0, 'rouleaux', 1.0, 0), (5.4, 0.85, 'rouleaux', 0.75, 0), (4.1, -0.85, 'rouleaux', 1.0, 0), (4.1, 0.0, 'rouleaux', 0.5, 0)])
eq(id='T2', type='camion', kind_c='caisse', u=11.0, v=6.35, hd=0, cab='#b33a2b', body='#efece2', bande='#2f8f8f', quai='D2', fonction='emporte les vêtements en cartons vers les magasins', raison='emporte les palettes de cartons de vêtements, en cours de chargement au quai D2', obstacle=False,
   charges=[(5.4, -0.85, 'tshirts', 1.0, 0), (5.4, 0.0, 'tshirts', 1.0, 0), (5.4, 0.85, 'tshirts', 1.0, 0), (4.1, -0.85, 'tshirts', 1.0, 0), (4.1, 0.0, 'tshirts', 0.75, 0)])
eq(id='transfo', type='transformateur', u=17.0, v=9.0, hd=0, raison='transforme le courant haute tension en basse tension pour la coupe, les machines à coudre et les presses')
eq(id='compresseur', type='compresseur', u=19.0, v=9.1, hd=0, raison='air comprimé pour la table de coupe (aspiration du matelas) et les presses')
eq(id='voiture1', type='voiture', u=13.7, v=9.0, hd=0, kind='citadine', col='#b33a32', raison='voiture de la responsable d\'atelier, sur sa place', obstacle=False)
eq(id='benne_ext', type='benne', u=8.7, v=9.35, hd=0, col='#2f6aa5', contenu='rebuts', col_rebut='#c9d3dd', raison='benne à déchets textiles : chutes de coupe, cartons et films (tri vers le recyclage)')
eq(id='arbre1', type='arbre', u=1.2, v=9.95, h=4.0, r=1.2, raison='arbre d\'alignement (décor)', obstacle=False)
eq(id='arbre2', type='arbre', u=19.0, v=0.4, h=4.5, r=1.3, raison='arbre au fond de la parcelle (décor)', obstacle=False)
eq(id='pal_rouleaux', type='palette', u=9.85, v=1.35, hd=0, charge='rouleaux', niveau=1.0, seed=1, raison='rouleaux de tissu reçus du camion T1, en attente de la table de coupe')
eq(id='tp1', type='transpalette', u=10.3, v=2.7, hd=180, charge='rouleaux', niveau=0.7, seed=3, obstacle=False, raison='décharge une palette de rouleaux du camion T1 (poussée par le réceptionnaire)')
eq(id='CT', type='table_coupe', u=7.0, v=2.5, hd=180, fp=(-1.9, 1.9, -0.8, 0.8), ports={'in': (-1.9, 0.0), 'out': (1.9, 0.0)}, raison='table d\'étalage et de coupe de 3,6 m : le matelas de tissu est étalé puis coupé à la lame verticale')
eq(id='CP1', type='chariot_paquets', u=4.4, v=2.5, hd=0, fp=(-0.5, 0.5, -0.4, 0.4), plein=1.0, obstacle=False, raison='chariot de paquets coupés (pièces d\'un lot de t-shirts), en route vers la couture')
eq(id='CP2', type='chariot_paquets', u=3.4, v=2.5, hd=0, fp=(-0.5, 0.5, -0.4, 0.4), plein=0.4, obstacle=False, raison='chariot de paquets coupés, à moitié plein')
for k in range(5):
    eq(id='S%d' % (k + 1), type='poste_couture', u=1.5 + 1.15 * k, v=5.4, hd=0, fp=(-0.5, 0.5, -0.4, 0.4), raison='poste de couture %d : assemble les pièces d\'un t-shirt (surjeteuse / piqueuse plate), opératrice assise' % (k + 1))
eq(id='PRESSE', type='presse_vapeur', u=7.6, v=5.4, hd=0, fp=(-0.7, 0.7, -0.55, 0.55), raison='presse à vapeur : repasse les t-shirts terminés (générateur de vapeur intégré)')
eq(id='QT', type='table_pliage', u=9.05, v=5.4, hd=0, L=0.9, w=0.8, h=0.9, ports={'in': (-0.45, 0.0), 'out': (0.0, 0.0)}, raison='table de contrôle, pliage et mise en cartons')
eq(id='PORT', type='portant', u=4.6, v=7.1, hd=0, fp=(-0.7, 0.7, -0.3, 0.3), obstacle=False, raison='portant roulant : vêtements finis accrochés en attente de mise en carton')
eq(id='pal_exp2', type='palette', u=8.3, v=7.2, hd=0, charge='tshirts', niveau=0.45, seed=1, raison='palette en cours de remplissage : la plieuse y pose les cartons de vêtements')
eq(id='pal_exp1', type='palette', u=6.3, v=7.2, hd=0, charge='tshirts', niveau=1.0, seed=0, raison='palette de cartons finie, filmée, en attente de chargement par le cariste')
eq(id='CH', type='chariot', u=10.25, v=6.35, hd=0, charge='tshirts', niveau=1.0, seed=4, levee=0.15, col='#e07d1a', obstacle=False, raison='charge la palette de cartons sur le camion T2 (le chariot entre sur le plateau par le niveleur)', ports={'out': (1.5, 0.0)})
eq(id='arm1', type='armoire_elec', u=1.25, v=1.5, hd=0, fp=(-0.4, 0.4, -0.25, 0.25), raison='armoire générale : alimente la coupe, la couture et les presses (câbles)')
eq(id='lav1', type='lavabo', u=3.3, v=9.28, hd=0, fp=(-0.4, 0.4, -0.3, 0.3), raison='lavabo : lavage des mains en prenant et en quittant le poste')
eq(id='casiers', type='casiers', u=1.15, v=8.85, hd=90, fp=(-0.65, 0.65, -0.3, 0.3), raison='vestiaire : le personnel y range ses effets personnels')
PLAN['equipements'] = EQ

PLAN['flux'] = [
    dict(id='matiere_confection', mode='matiere', entree='route', sortie='route', note='tissu -> matelas -> pièces coupées -> couture -> repassage -> pliage -> cartons -> camion (U)',
         aretes=[('route', 'quai_D1', 'camion'), ('seuil_D1', 'pick_rouleau', 'transpalette'), ('pick_rouleau', 'poste_ct', 'pied'), ('poste_cut_out', 'c5', 'pied'), ('c5', 'c4', 'pied'), ('c4', 'c3', 'pied'), ('c3', 'c2', 'pied'),
                 ('c2', 'c1', 'pied'), ('c1', 'poste_press', 'pied'), ('poste_press', 'poste_qt', 'pied'), ('pick_pal1', 'seuil_D2', 'chariot'), ('quai_D2', 'route', 'camion')]),
    dict(id='personnes_equipe', mode='personnes', entree='parking', sortie='parking', note='parking -> escalier -> annexe (vestiaire, lavabo) -> sas -> postes (coupe, couture, presse, pliage) -> issue -> parking',
         aretes=[('parking', 'vestiaire', 'pied'), ('vestiaire', 'sas_hall', 'pied'), ('sas_hall', 'poste_ct', 'pied'), ('sas_hall', 'poste_press', 'pied'), ('sas_hall', 'poste_qt', 'pied'), ('sas_hall', 'poste_mnt', 'pied'), ('poste_qt', 'sortie_issue', 'pied'), ('sortie_issue', 'parking', 'pied')]),
    dict(id='vehicules_cour', mode='vehicules', entree='route', sortie='route', note='route -> quais D1 et D2 -> route ; chariot confiné au hall et au quai',
         aretes=[('route', 'quai_D1', 'camion'), ('route', 'quai_D2', 'camion')]),
]
PLAN['acteurs'] = []
GILET = dict(extras=['vest_hv'], vest_col='#e8641a')
ACTEURS = [
    dict(id='a_cariste', spec=('ouvrier_usine', dict(extras=['vest_hv', 'casque'], hat_col='#f0f0ec', skin='#8a5a3c')), pose='assis', siege='CH', ctx=dict(volant=True, volant_visible=True, siege=0.46),
         verbe='charge la palette', poste='CH', outil='chariot élévateur', tenue='casque, gilet HV, chaussures de sécurité', zone='quai D2'),
    dict(id='a_etaleuse', spec=('ouvriere_usine', dict(extras=['blouse'], coat_col='#d9e6e6')), pose='travail_penche', u=8.4, v=3.55, z=FZ, hd=270, frame=0, ctx=dict(outil='main'), verbe='étale le tissu', poste='CT', outil='rouleau de tissu', tenue='blouse, chaussures de sécurité', zone='hall'),
    dict(id='a_coupeur', spec=('ouvrier_usine', dict(extras=['blouse', 'lunettes'], coat_col='#d9e6e6', skin='#c58c62')), pose='machine', u=6.2, v=3.55, z=FZ, hd=270, frame=2, verbe='coupe le matelas', poste='CT', outil='lame verticale', tenue='gant anti-coupure, lunettes, blouse', zone='hall'),
    dict(id='a_mecano', spec=('ouvrier_usine', dict(extras=['vest_hv'])), pose='travail_penche', u=3.2, v=6.15, z=FZ, hd=270, frame=0, ctx=dict(outil='main'), verbe='règle une piqueuse', poste='S2', outil='tournevis', tenue='gilet HV, chaussures de sécurité', zone='hall'),
    dict(id='a_repasseuse', spec=('ouvriere_usine', dict(extras=['blouse'], coat_col='#eceae3', skin='#c48660')), pose='machine', u=7.6, v=6.15, z=FZ, hd=270, frame=1, verbe='repasse les t-shirts', poste='PRESSE', outil='presse à vapeur', tenue='blouse, gants thermiques', zone='hall'),
    dict(id='a_plieuse', spec=('technicienne', dict(extras=['blouse'], coat_col='#eceae3')), pose='porte_caisse', u=9.05, v=6.1, z=FZ, hd=125, frame=1, ctx=dict(carton=True), verbe='plie et met en carton', poste='QT', outil='carton de vêtements', tenue='blouse, chaussures de sécurité', zone='hall'),
    dict(id='a_reception', spec=('ouvrier_usine', dict(extras=['vest_hv', 'casque'], hat_col='#f0f0ec', vest_col='#e8641a')), pose='machine', u=11.02, v=2.7, z=FZ, hd=180, frame=1, verbe='pousse le transpalette', poste='tp1', outil='transpalette', tenue='casque, gilet HV, chaussures de sécurité', zone='quai D1'),
    dict(id='a_chauffeur', spec=('conducteur_camion', dict()), pose='tablette', u=12.2, v=4.5, z=0.0, hd=270, frame=0, ctx=dict(support='presse_papiers'), verbe='signe le bon', poste='T1', outil='presse-papiers', tenue='gilet HV, chaussures de sécurité', zone='cour'),
    dict(id='a_arrivee', spec=('ouvriere_usine', dict(extras=['blouse'], coat_col='#d9e6e6')), pose='marche', u=10.9, v=8.45, z=0.0, hd=180, frame=1, verbe='rejoint son poste', poste='Pa', outil='aucun (arrive du parking)', tenue='blouse', zone='cour'),
]
for k, (sp, sk) in enumerate((('ouvriere_usine', '#e8bd98'), ('technicienne', '#c48660'), ('ouvriere_usine', '#8a5a3c'), ('technicienne', '#f0cfb0'), ('ouvriere_usine', '#d8a276'))):
    ACTEURS.append(dict(id='a_couture%d' % (k + 1), spec=(sp, dict(extras=['blouse'], coat_col=['#d9e6e6', '#f2d7d0', '#e5ebd2', '#d9e6e6', '#f2d7d0'][k], skin=sk)), pose='assis', u=1.5 + 1.15 * k, v=4.5, z=FZ, hd=90, frame=k % 2, ctx=dict(siege=0.46, poste=0.82),
                        verbe='coud un t-shirt', poste='S%d' % (k + 1), outil='machine à coudre', tenue='blouse, chaussures de sécurité', zone='hall'))


def _tissu_col(k): return ['#2f5f9e', '#c4402a', '#e6e0cf', '#3d7a4f', '#d9a21b'][k % 5]


def table_coupe(S, e):
    blanc = E.M(S, 'plateau_l', '#e8ece9', 0.35, bev=0.008); fonce = S.mats['acier_fonce']; inox = S.mats['inox']; g = E.M(S, 'machine_g', '#5c6770', 0.45, coat=0.4, bev=0.012)
    with S.at(e['u'], e['v'], e['z'], e['hd']) as B:
        B.box(blanc, -1.8, 1.8, -0.75, 0.75, 0.80, 0.86)
        for sx in (-1.7, 0, 1.7):
            for sy in (-0.65, 0.65): B.box(fonce, sx - 0.04, sx + 0.04, sy - 0.04, sy + 0.04, 0.0, 0.8)
        B.box(fonce, -1.7, 1.7, -0.65, 0.65, 0.25, 0.28)
        for sd in (-1, 1): B.box(inox, -1.85, 1.85, sd * 0.78 - 0.03, sd * 0.78 + 0.03, 0.78, 0.9)                          # rails de guidage du chariot d'étalage
        for k in range(10): B.box(E.M(S, 'tissu_c', _tissu_col(2), 0.9, bev=0.002, spec=0.1), -1.5, 1.2, -0.62, 0.62, 0.86 + k * 0.011, 0.86 + (k + 1) * 0.011)   # matelas : 10 plis (zone déjà étalée)
        B.box(E.M(S, 'tissu_s', '#2f5f9e', 0.9, bev=0.002, spec=0.1), -1.5, 1.2, -0.62, 0.62, 0.97, 0.98)
        for k in range(6): B.box(E.M(S, 'patron', '#f4f1e8', 0.7, bev=0), -1.3 + k * 0.42, -1.3 + k * 0.42 + 0.34, -0.5, 0.5, 0.981, 0.984)   # papier de coupe avec tracé des pièces
        # chariot d'étalage à l'extrémité +x : cadre + rouleau de tissu en cours de déroulement
        B.box(g, 1.15, 1.45, -0.82, 0.82, 0.95, 1.05); B.cyl(E.M(S, 'tissu_r', '#2f5f9e', 0.9, bev=0, spec=0.1), (1.3, -0.6, 1.25), (1.3, 0.6, 1.25), 0.2, 0.2, 20); B.cyl(S.mats['carton'], (1.3, -0.62, 1.25), (1.3, 0.62, 1.25), 0.05, 0.05, 8)
        for sd in (-1, 1): B.box(g, 1.2, 1.4, sd * 0.8 - 0.03, sd * 0.8 + 0.03, 0.9, 1.5)
        # tête de coupe sur pont (x = -0.8) : lame verticale
        B.box(g, -0.9, -0.7, -0.85, 0.85, 1.1, 1.4); B.box(inox, -0.86, -0.74, -0.1, 0.1, 0.9, 1.1); B.box(S.mats['rouge'], -0.9, -0.7, 0.7, 0.85, 0.9, 1.1)
        B.box(S.mats['glow_vert'], -0.95, -0.92, 0.6, 0.65, 1.25, 1.3)
        for sd in (-1, 1): B.box(g, -0.92, -0.68, sd * 0.85 - 0.04, sd * 0.85 + 0.04, 0.85, 1.4)
        B.cyl(S.mats['inox'], (-1.8, 0.78, 0.55), (-1.8, 1.1, 0.55), 0.1, 0.1, 12) if False else None
        B.box(E.M(S, 'aspir', '#5c6770', 0.5, bev=0.01), 1.4, 1.75, 0.8, 1.1, 0.0, 0.6) if False else None
    S.reg(e['id'], 'machine', e['u'], e['v'], e['z'], e['hd'], raison=e['raison'], role='table d\'étalage et de coupe (compressée : 3,6 m)', amont='tp1 / rouleaux', aval='CP1', ports=e.get('ports'), taille_m=[3.8, 1.6, 1.4])


def chariot_paquets(S, e):
    fr = E.M(S, 'chariot_inox', '#c5c9cc', 0.28, metal=0.9, bev=0.006); rn = random.Random(int(e['u'] * 10))
    with S.at(e['u'], e['v'], e['z'], e['hd']) as B:
        for sx in (-0.45, 0.45):
            for sy in (-0.35, 0.35): B.box(fr, sx - 0.015, sx + 0.015, sy - 0.015, sy + 0.015, 0.08, 1.5); B.box(S.mats['caoutchouc'], sx - 0.04, sx + 0.04, sy - 0.04, sy + 0.04, 0.0, 0.08)
        for k, z in enumerate((0.25, 0.7, 1.15)):
            B.box(fr, -0.46, 0.46, -0.36, 0.36, z, z + 0.02)
            if rn.random() < 0.15 + e.get('plein', 1.0) * 0.9:
                for q in range(3): B.box(E.M(S, 'paquet', _tissu_col(q + k), 0.9, bev=0.004, spec=0.1), -0.4 + q * 0.28, -0.4 + q * 0.28 + 0.24, -0.28, 0.28, z + 0.02, z + 0.02 + 0.13 + 0.05 * (q % 2))
    S.reg(e['id'], 'chariot_paquets', e['u'], e['v'], e['z'], e['hd'], raison=e['raison'], plein=e.get('plein'), taille_m=[1.0, 0.8, 1.5])


def poste_couture(S, e):
    """Poste de couture : table, machine (tête + bras + pied presseur + bobine + lampe), bac de paquets à gauche, chaise à vérin ; l'opératrice s'assoit côté -v (local +y)."""
    bois = E.M(S, 'table_c', '#d9d2c0', 0.5, bev=0.01); fonce = S.mats['acier_fonce']; mach = E.M(S, 'machine_coudre', '#d8dde0', 0.35, coat=0.5, bev=0.012); chaise = E.M(S, 'chaise', '#2d2f35', 0.7, bev=0.02)
    with S.at(e['u'], e['v'], e['z'], e['hd']) as B:
        B.box(bois, -0.5, 0.5, -0.4, 0.4, 0.74, 0.78)
        for sx in (-0.45, 0.45):
            for sy in (-0.35, 0.35): B.box(fonce, sx - 0.025, sx + 0.025, sy - 0.025, sy + 0.025, 0.0, 0.74)
        B.box(fonce, -0.45, 0.45, -0.3, 0.3, 0.3, 0.33)
        B.box(mach, -0.2, 0.2, -0.12, 0.12, 0.78, 0.9)                                                                           # socle de la machine
        B.box(mach, -0.2, 0.2, -0.12, -0.04, 0.9, 1.08); B.box(mach, -0.2, 0.2, -0.12, 0.12, 1.02, 1.1)                         # montant + bras
        B.box(mach, 0.12, 0.2, 0.0, 0.1, 0.9, 1.1); B.box(fonce, 0.14, 0.17, 0.05, 0.08, 0.82, 0.92)                              # tête, aiguille / pied presseur
        B.cyl(E.M(S, 'bobine', ['#c4402a', '#2f5f9e', '#e8b81a', '#3d7a4f', '#e6e0cf'][int(e['u'] * 3) % 5], 0.7, bev=0), (-0.1, -0.08, 1.1), (-0.1, -0.08, 1.2), 0.03, 0.03, 8)
        B.tube(fonce, [(0.0, 0.3, 0.78), (0.0, 0.34, 1.1), (0.1, 0.2, 1.3)], 0.012, seg=6); B.box(C.glow('#fff0c8', 5.0), 0.06, 0.2, 0.15, 0.25, 1.28, 1.32)   # lampe flexible
        B.box(E.M(S, 'bac_b', '#2f6aa5', 0.45, bev=0.012), -0.46, -0.26, -0.3, 0.1, 0.78, 0.88)
        for q in range(2): B.box(E.M(S, 'paquet', _tissu_col(int(e['u'] * 2) + q), 0.9, bev=0.004, spec=0.1), -0.45, -0.28, -0.26 + q * 0.18, -0.12 + q * 0.18, 0.88, 0.94)
        yc = 0.78                                                                                                             # chaise côté opératrice
        B.box(chaise, -0.22, 0.22, yc - 0.21, yc + 0.21, 0.42, 0.46); B.cyl(S.mats['acier'], (0, yc, 0.08), (0, yc, 0.42), 0.025, 0.025, 8)
        for k in range(5):
            a = k * 2 * math.pi / 5; B.cyl(S.mats['acier_fonce'], (0, yc, 0.07), (0.22 * math.cos(a), yc + 0.22 * math.sin(a), 0.05), 0.012, 0.012, 5)
        B.box(chaise, -0.2, 0.2, yc + 0.2, yc + 0.24, 0.5, 0.82)
    S.reg(e['id'], 'machine', e['u'], e['v'], e['z'], e['hd'], raison=e['raison'], role='machine à coudre industrielle', ports=e.get('ports'), taille_m=[1.0, 1.6, 1.3])


def presse_vapeur(S, e):
    bl = E.M(S, 'presse_b', '#e6e9ea', 0.4, coat=0.4, bev=0.012); inox = S.mats['inox']; fonce = S.mats['acier_fonce']
    with S.at(e['u'], e['v'], e['z'], e['hd']) as B:
        B.box(bl, -0.6, 0.6, -0.5, 0.5, 0.0, 0.8); B.box(fonce, -0.62, 0.62, -0.52, 0.52, 0.0, 0.08)
        B.box(E.M(S, 'matelas_p', '#c9b99a', 0.9, bev=0.01), -0.5, 0.4, -0.3, 0.3, 0.8, 0.9)                                      # plateau garni
        B.box(bl, 0.4, 0.62, -0.1, 0.1, 0.8, 1.7); B.prism_xz(bl, [(-0.5, 1.15), (0.55, 1.4), (0.55, 1.65), (-0.5, 1.4)], -0.1, 0.1) if False else B.box(bl, -0.5, 0.62, -0.1, 0.1, 1.45, 1.7)   # colonne + bras
        B.box(inox, -0.5, 0.35, -0.28, 0.28, 0.95, 1.05); B.box(S.mats['rouge'], 0.58, 0.64, 0.1, 0.2, 1.3, 1.4)                  # tête chauffante, bouton d'arrêt
        B.box(S.mats['inox'], 0.0, 0.3, 0.52, 0.55, 0.0, 0.1) if False else None
        B.box(S.mats['jaune'], -0.1, 0.4, 0.55, 0.75, 0.0, 0.08)                                                                  # pédale
        B.box(E.M(S, 'panneau_cmd', '#26313d', 0.4, bev=0.01), -0.4, -0.1, 0.5, 0.53, 0.5, 0.75); B.box(S.mats['glow_vert'], -0.35, -0.3, 0.53, 0.54, 0.65, 0.7)
        B.box(E.M(S, 'tshirt_b', '#e6e0cf', 0.9, bev=0.002, spec=0.1), -0.3, 0.3, -0.2, 0.2, 0.9, 0.93)                              # un t-shirt sous la tête
        B.sph(E.M(S, 'vapeur', '#f6f6f2', 0.95, alpha=0.4, bev=0, name='vapeur') if False else L.paint('#f6f6f2', 0.95, alpha=0.35, bev=0, name='vapeur'), (0.1, -0.05, 1.05), 0.2, 0.25, 0.1, seg=10, rings=4)
    S.reg(e['id'], 'machine', e['u'], e['v'], e['z'], e['hd'], raison=e['raison'], role='presse à vapeur', amont='S5', aval='QT', taille_m=[1.2, 1.0, 1.7])


def table_pliage(S, e):
    E.table_atelier(S, dict(e, z=FZ))
    with S.at(e['u'], e['v'], FZ + 0.9, e['hd']) as B:
        for k in range(3):
            for q in range(3): B.box(E.M(S, 'tshirt_p', ['#e6e0cf', '#2f5f9e', '#c4402a'][k], 0.9, bev=0.003, spec=0.1), -0.38 + k * 0.26, -0.38 + k * 0.26 + 0.22, -0.28, -0.06, q * 0.04, q * 0.04 + 0.035)   # piles de t-shirts pliés
        B.box(E.M(S, 'carton_blanc', '#d8ccae', 0.85, bev=0.006), 0.1, 0.42, 0.0, 0.3, 0.0, 0.16)


def portant(S, e):
    rn = random.Random(7); fr = E.M(S, 'chariot_inox', '#c5c9cc', 0.28, metal=0.9, bev=0.006)
    with S.at(e['u'], e['v'], e['z'], e['hd']) as B:
        for sx in (-0.65, 0.65): B.box(fr, sx - 0.015, sx + 0.015, -0.015, 0.015, 0.08, 1.7); B.box(fr, sx - 0.03, sx + 0.03, -0.25, 0.25, 0.04, 0.08); B.box(S.mats['caoutchouc'], sx - 0.04, sx + 0.04, -0.26, -0.2, 0.0, 0.05); B.box(S.mats['caoutchouc'], sx - 0.04, sx + 0.04, 0.2, 0.26, 0.0, 0.05)
        B.cyl(fr, (-0.65, 0.0, 1.7), (0.65, 0.0, 1.7), 0.015, 0.015, 8)
        for k in range(10):                                                                                                    # t-shirts sur cintres
            x = -0.55 + k * 0.12
            B.box(E.M(S, 'tshirt_s', _tissu_col(k), 0.9, bev=0.003, spec=0.1), x - 0.025, x + 0.025, -0.2, 0.2, 1.0, 1.66)
    S.reg(e['id'], 'portant', e['u'], e['v'], e['z'], e['hd'], raison=e['raison'], taille_m=[1.4, 0.5, 1.7])


BUILD = dict(PN.BUILD)
BUILD.update(dict(table_coupe=table_coupe, chariot_paquets=chariot_paquets, poste_couture=poste_couture, presse_vapeur=presse_vapeur, table_pliage=table_pliage, portant=portant))
BUILD['lavabo'] = PN.lavabo; BUILD['casiers'] = PN.casiers


def decor(S):
    from usine_generique import decor_commun
    decor_commun(S)


def construire(S):
    import usine_generique as G
    return G.construire(S, __import__(__name__))


NARRATIF = dict(
    titre='Atelier de confection (famille 5, type f2) : plan de circulation avant dessin',
    synthese="Un atelier de t-shirts en U dans un hall de 10,3 x 7,4 m sur quai surélevé : les rouleaux de tissu entrent par le quai D1, sont étalés et coupés sur une table de 3,6 m (rangée A, vers le fond), puis les paquets coupés suivent le couloir de circulation jusqu'à la ligne de couture "
             "(rangée B, 5 postes, opératrices assises dos au couloir) ; les t-shirts finis sont repassés à la vapeur, contrôlés, pliés et mis en cartons à l'est, puis sortent par D2 sur la même face. L'annexe est identique aux autres usines (vestiaire, lavabo, sas).",
    reseaux=[
        ('Matière', "rouleaux : camion T1 -> transpalette -> aire de réception -> table de coupe -> paquets sur chariots -> postes de couture 1 à 5 (de la droite vers la gauche dans le couloir, puis retour par la lane sud) -> presse -> table de pliage -> cartons -> palette -> cariste -> camion T2."),
        ('Personnes', "parking -> escalier -> annexe (vestiaire, lavabo) -> sas -> postes ; les couturières sont assises dos au couloir, face à leur table ; le cheminement jaune longe la ligne ; la voie du cariste est traversée au passage piéton marqué."),
        ('Véhicules', "route -> quais D1 et D2 -> route ; chariot élévateur confiné au hall et au quai ; transpalette pour les rouleaux (poussé à la main)."),
    ],
    etats="Sale / propre : peluches et chutes de tissu sous la table de coupe, benne de chutes à moitié pleine ; les cartons à l'aval sont propres. Plein / vide : chariot de paquets plein et chariot à moitié vide, palette de rouleaux pleine et palette entamée, portant garni. "
          "Marche / arrêt : lampes des postes allumées, voyants verts de la table de coupe et de la presse, vapeur discrète sous la tête de presse.",
    densite="14 humains actifs (cariste, étaleuse, coupeur, 5 couturières, mécanicien, repasseuse, plieuse, réceptionnaire, chauffeur) + 1 arrivante pour un effectif jeu de 16 emplois ; tenue : blouse, chaussures de sécurité, gilet haute visibilité pour la manutention, gant anti-coupure et lunettes à la coupe.",
    compression="5 postes de couture au lieu de 40 à 60 (une ligne représentative) ; table de coupe de 3,6 m au lieu de 15 à 30 m ; objets (machine à coudre, chaise, table) à taille réelle ; nombre d'éléments comprimé (échelle B).",
    portes="D1 et D2 : portes sectionnelles de quai 2,6 x 2,8 m ; Pa : porte de l'annexe (escalier de 7 marches) ; Pint : annexe -> hall ; Pissue : issue de secours verte sur la face +v.",
)
