#!/usr/bin/env python3
"""Usine f2 « boulangerie industrielle » (pain) : PLAN (source unique, en mètres) + équipements propres à la ligne pain.
Chaîne : silo de farine + palettes d'ingrédients (réception, porte D1) -> pétrin spirale -> diviseuse-bouleuse -> pousse -> four tunnel -> refroidissement -> trancheuse -> ensacheuse
-> détecteur de métaux -> conditionnement en caisses -> palettes -> quai d'expédition (porte D2) -> camion à plateau.  Flux en U : réception et expédition sur la même face (+u)."""
import math, random
import usine_commun as C
from usine_commun import FZ
import usine_equip as E
import blender_guichets_lib as L

NOM = 'Boulangerie industrielle (pain)'
# --------------------------------------------------------------------------------------------------------------------------------------------------------------
#  PLAN
# --------------------------------------------------------------------------------------------------------------------------------------------------------------
H_ = dict(u0=0.5, u1=10.8, v0=0.5, v1=7.9, eave=6.0, ridge=7.0, th=0.3)
PLAN = dict(
    id='pain', nom=NOM, type_jeu='f2', emprise_cases=[2, 1], parcelle_m=[20, 10], haut_m=14.0,
    jeu=dict(rec={'in': {'wheat->flour': 3}, 'out': {'bread': 10}}, jobs=16, note='pain : in flour (3), out 10 ; effectif visible 8 sur 16 (un échantillon, F+12)'),
    echelle=dict(u_px_par_m_jeu=2.0, humain_m=1.75, compression='1 ligne de production sur 14 réelles (S1) ; four tunnel raccourci à 3,1 m ; objets à leur taille réelle'),
    palette=dict(brique1='#b4603f', brique2='#93482e', bardage='#d8cfb2', bardage2='#e6dfca', toit='#7f6a5c', accent='#c4402a', accent2='#e2a928', dado='#5e8a6a', mur_int='#e9e4d6', socle='#a3a094', sol_int='#a9b0a2'),
    hall=H_, annexe=dict(u0=0.6, u1=4.4, v0=7.9, v1=9.8, h=3.2), parking=(11.5, 15.9, 8.0, 10.0),
    portes_quai=[dict(id='D1', v=2.7, w=2.6, h=2.8, ouverte=True, role='réception des matières (camion T1)'), dict(id='D2', v=6.35, w=2.6, h=2.8, ouverte=True, role='expédition du pain (camion T2)')],
    portes_pieton=[dict(id='Pint', u=2.4, w=0.95, h=2.15, face='+v', zone='hall', role='sas annexe -> hall'), dict(id='Pissue', u=9.0, w=1.0, h=2.15, face='+v', zone='hall', issue=True, role='issue de secours')],
    porte_annexe=dict(id='Pa', v=8.85, w=0.95, h=2.15, ouverte=True),
    escalier=[(4.4, 8.25), (6.5, 8.25), (6.5, 9.45), (4.4, 9.45)],
    points={'route': (19.7, 3.9), 'quai_D1': (11.5, 2.7), 'quai_D2': (11.5, 6.35), 'parking': (12.4, 8.4), 'vestiaire': (2.4, 8.35), 'sas_hall': (2.4, 7.2), 'sortie_issue': (9.0, 8.5),
            'poste_pt': (9.15, 6.0), 'poste_mx': (8.35, 3.9), 'poste_dv': (7.05, 3.9), 'poste_qual': (8.1, 6.0), 'seuil_D1': (10.5, 2.7), 'seuil_D2': (10.5, 6.35),
            'pick_pal1': (9.55, 6.95), 'pick_farine': (9.6, 2.4), 'poste_c3': (3.3, 6.05)},
)

EQ = []


def eq(**k):
    EQ.append(k); return k


# --- extérieur : véhicules, silos, utilités -----------------------------------------------------------------------------------------------------------------
eq(id='T1', type='camion', kind_c='caisse', u=11.0, v=2.7, hd=0, cab='#2f5f9e', body='#ecebe3', bande='#2f5f9e', quai='D1', fonction='livre farine en sacs, levure, sel, huile (palettes)', raison='livre les ingrédients au quai de réception D1 (camion fourgon à rideau latéral relevé, en cours de déchargement)', obstacle=False,
   charges=[(5.4, -0.85, 'sacs', 1.0, 0), (5.4, 0.0, 'sacs', 1.0, 0), (5.4, 0.85, 'sacs', 0.75, 0), (4.1, -0.85, 'sacs', 1.0, 0), (4.1, 0.0, 'sacs', 0.5, 0)])
eq(id='T2', type='camion', kind_c='plateau', u=11.0, v=6.35, hd=0, cab='#b33a2b', body='#e7e1cd', bande='#c4402a', quai='D2', fonction='emporte le pain en caisses vers les magasins', raison='emporte les palettes de caisses de pain, en cours de chargement au quai D2', obstacle=False,
   charges=[(5.2, -0.42, 'caisses', 1.0, 0), (5.2, 0.42, 'caisses', 1.0, 0), (3.9, -0.42, 'caisses', 1.0, 0), (3.9, 0.42, 'caisses', 1.0, 0), (2.6, 0.42, 'caisses', 1.0, 0)])
eq(id='silo1', type='silo', u=12.3, v=0.72, r=0.65, h=8.0, col='#c9ced2', raison='stocke la farine en vrac (reçue par camion-silo pneumatique, prise de remplissage à 1,3 m)', ports={'out': (0.0, 0.0)}, meta=dict(contenu='farine'))
eq(id='silo2', type='silo', u=14.0, v=0.72, r=0.65, h=8.0, col='#c9ced2', raison='second silo identique (farine) : un en service pendant que l\'autre se remplit', ports={'out': (0.0, 0.0)}, meta=dict(contenu='farine'))
eq(id='transfo', type='transformateur', u=17.0, v=9.0, hd=0, raison='transforme le courant haute tension du réseau en basse tension pour le four et les machines')
eq(id='compresseur', type='compresseur', u=19.0, v=9.1, hd=0, raison='air comprimé pour les vérins de la diviseuse et de l\'ensacheuse (tuyau vers le hall)')
eq(id='voiture1', type='voiture', u=13.7, v=9.0, hd=0, kind='citadine', col='#c9b04a', raison='voiture du chef d\'équipe, sur sa place de parking', obstacle=False)
eq(id='benne_ext', type='benne', u=8.7, v=9.35, hd=0, col='#2f6f4f', contenu='rebuts', raison='benne à déchets : emballages, palettes cassées, pain invendable')
eq(id='arbre1', type='arbre', u=1.2, v=9.95, h=4.0, r=1.2, raison='arbre d\'alignement (décor)', obstacle=False)

# --- réception : palettes d'ingrédients, transpalette --------------------------------------------------------------------------------------------------------
eq(id='pal_farine', type='palette', u=9.85, v=1.45, hd=0, charge='sacs', niveau=1.0, col='#efe9d8', seed=1, raison='sacs de farine et d\'ingrédients reçus du camion T1, à verser au pétrin')
eq(id='tp1', type='transpalette', u=10.3, v=2.7, hd=180, charge='sacs', niveau=0.6, col='#efe9d8', seed=3, raison='décharge une palette du camion T1 vers l\'aire de réception (poussée par le réceptionnaire)', obstacle=False)

# --- ligne de production (flux vers -u, hd = 180) -------------------------------------------------------------------------------------------------------------
eq(id='MX', type='petrin', u=8.35, v=2.8, hd=180, fp=(-0.7, 0.7, -0.6, 0.6), ports={'in': (-0.7, 0.0), 'out': (0.7, 0.0)}, raison='pétrit farine, eau, levure : reçoit la farine du silo (tuyau) et les sacs')
eq(id='DV', type='diviseuse', u=7.05, v=2.8, hd=180, fp=(-0.55, 0.55, -0.5, 0.5), ports={'in': (-0.55, 0.0), 'out': (0.55, 0.0)}, raison='divise la pâte en pâtons et les arrondit')
eq(id='PR', type='pousse', u=5.65, v=2.8, hd=180, fp=(-0.75, 0.75, -0.55, 0.55), ports={'in': (-0.75, 0.0), 'out': (0.75, 0.0)}, raison='cabine de pousse : les pâtons lèvent 45 min à 28-40 °C')
eq(id='FO', type='four_tunnel', u=3.25, v=2.8, hd=180, fp=(-1.55, 1.55, -0.72, 0.72), ports={'in': (-1.55, 0.0), 'out': (1.55, 0.0)}, raison='cuit le pain à 230 °C (gaz de ville, conduite jaune par le mur du fond) ; hotte et cheminée vers le toit')
eq(id='C2', type='convoyeur', u=1.25, v=2.8, hd=90, L=2.4, w=0.55, bande='mailles', h=0.9, raison='reprend le pain à la sortie du four et le tourne vers la zone de refroidissement')
eq(id='C3', type='convoyeur', u=1.25, v=5.2, hd=0, L=4.0, w=0.65, bande='mailles', h=0.9, items='pains', raison='refroidit le pain 40 min à l\'air ambiant (convoyeur à mailles ; la spirale réelle est comprimée)')
eq(id='SL', type='trancheuse', u=5.8, v=5.2, hd=0, fp=(-0.45, 0.45, -0.4, 0.4), ports={'in': (-0.45, 0.0), 'out': (0.45, 0.0)}, raison='tranche le pain (lames sous carter transparent)')
eq(id='BG', type='ensacheuse', u=6.95, v=5.2, hd=0, fp=(-0.65, 0.65, -0.45, 0.45), ports={'in': (-0.65, 0.0), 'out': (0.65, 0.0)}, raison='met le pain tranché en sacs (film), soudure à chaud')
eq(id='C4', type='convoyeur', u=7.65, v=5.2, hd=0, L=1.15, w=0.5, bande='noir', h=0.9, raison='amène les sacs sous le détecteur de métaux puis à la table de conditionnement')
eq(id='MD', type='detecteur_metaux', u=8.1, v=5.2, hd=0, fp=(-0.25, 0.25, -0.35, 0.35), obstacle=False, raison='détecte les corps étrangers métalliques avant mise en caisse (contrôle qualité)')
eq(id='PT', type='table', u=9.15, v=5.2, hd=0, L=0.9, w=0.8, h=0.9, dessus='#cfd3d6', ports={'in': (-0.45, 0.0), 'out': (0.0, 0.0)}, raison='table de conditionnement : on met les sacs en caisses')
# --- chariots à plaques, caisses, stocks produit fini ---------------------------------------------------------------------------------------------------------
eq(id='ch_pl1', type='chariot_plaques', u=2.4, v=4.2, hd=0, fp=(-0.45, 0.45, -0.4, 0.4), charge=1.0, raison='chariot à plaques plein de pains en attente (tampon quand le convoyeur de refroidissement est saturé)')
eq(id='ch_pl2', type='chariot_plaques', u=3.6, v=7.15, hd=0, fp=(-0.45, 0.45, -0.4, 0.4), charge=0.0, raison='chariot à plaques vide, en attente de lavage')
eq(id='pal_exp2', type='palette', u=8.3, v=7.15, hd=0, charge='caisses', niveau=0.45, col='#e0a21f', seed=1, raison='palette en cours de remplissage : le conditionneur y pose les caisses de pain')
eq(id='pal_exp1', type='palette', u=6.3, v=7.15, hd=0, charge='caisses', niveau=1.0, col='#c4402a', seed=0, raison='palette de caisses de pain finie, filmée, en attente de chargement par le cariste')
eq(id='CH', type='chariot', u=10.25, v=6.35, hd=0, charge='caisses', niveau=1.0, col_charge='#2f5f9e', seed=4, levee=0.15, col='#e07d1a', obstacle=False, raison='charge la palette de caisses de pain sur le plateau du camion T2 (le chariot entre sur le plateau par le niveleur)', ports={'out': (1.5, 0.0)})
eq(id='arm1', type='armoire_elec', u=1.25, v=1.5, hd=0, fp=(-0.4, 0.4, -0.25, 0.25), raison='armoire de la ligne : alimente le four, le pétrin et les convoyeurs (câbles)')
eq(id='lav1', type='lavabo', u=3.3, v=9.28, hd=0, fp=(-0.4, 0.4, -0.3, 0.3), raison='lavage des mains obligatoire avant d\'entrer en zone alimentaire')
eq(id='casiers', type='casiers', u=1.15, v=8.85, hd=90, fp=(-0.65, 0.65, -0.3, 0.3), raison='vestiaire : le personnel y range ses effets et prend sa blouse')
eq(id='benne_int', type='benne', u=1.45, v=6.7, hd=90, col='#a63a2e', contenu='rebuts', raison='bac à rebuts : pains non conformes retirés au contrôle qualité')
eq(id='tp_exp', type='transpalette', u=4.9, v=7.2, hd=0, charge='vide', raison='transpalette de réserve près du stock fini (à vide)', obstacle=False)
PLAN['equipements'] = EQ

# --- flux (E3) : un flux = une liste d'arêtes (de, vers, moyen) ; le moyen est vérifié par `usine_flux.verifier_flux` --------------------------------------------------
PLAN['flux'] = [
    dict(id='matiere_pain', mode='matiere', entree='route', sortie='route', note='ingrédients -> pâte -> pain -> palettes -> camion (flux en U : réception et expédition sur la même face +u)',
         aretes=[('route', 'quai_D1', 'camion'), ('seuil_D1', 'pick_farine', 'transpalette'), ('pick_farine', 'poste_mx', 'pied'), ('MX.out', 'DV.in', 'machine'), ('DV.out', 'PR.in', 'machine'), ('PR.out', 'FO.in', 'machine'),
                 ('FO.out', 'C2.in', 'machine'), ('C2.in', 'C2.out', 'convoyeur'), ('C2.out', 'C3.in', 'machine'), ('C3.in', 'C3.out', 'convoyeur'), ('C3.out', 'SL.in', 'machine'), ('SL.out', 'BG.in', 'machine'),
                 ('BG.out', 'C4.in', 'machine'), ('C4.in', 'C4.out', 'convoyeur'), ('C4.out', 'PT.in', 'machine'), ('pick_pal1', 'seuil_D2', 'chariot'), ('quai_D2', 'route', 'camion')]),
    dict(id='matiere_farine', mode='matiere', entree='silo1', sortie='MX', note='farine en vrac : camion-silo -> silo -> tuyau -> pétrin',
         aretes=[('silo1', 'MX.in', 'tuyau')]),
    dict(id='personnes_equipe', mode='personnes', entree='parking', sortie='parking', note='parking -> escalier -> annexe (vestiaire, lavabo) -> sas -> postes -> issue -> parking',
         aretes=[('parking', 'vestiaire', 'pied'), ('vestiaire', 'sas_hall', 'pied'), ('sas_hall', 'poste_dv', 'pied'), ('sas_hall', 'poste_pt', 'pied'), ('sas_hall', 'poste_qual', 'pied'), ('sas_hall', 'poste_c3', 'pied'), ('poste_pt', 'sortie_issue', 'pied'), ('sortie_issue', 'parking', 'pied')]),
    dict(id='vehicules_cour', mode='vehicules', entree='route', sortie='route', note='route -> quais D1 (réception) et D2 (expédition) -> route ; chariots confinés au hall et au quai',
         aretes=[('route', 'quai_D1', 'camion'), ('route', 'quai_D2', 'camion')]),
]
PLAN['acteurs'] = []   # rempli par humains()


# --------------------------------------------------------------------------------------------------------------------------------------------------------------
#  Acteurs (E6) : un verbe en 3 mots, un poste, un outil, une tenue, une pose
# --------------------------------------------------------------------------------------------------------------------------------------------------------------
BLANC = dict(hat_col='#f4f4ef')
ACTEURS = [
    # id, spec = (persos, surcharges), pose, position (pieds) + cap, verbe (3 mots), poste, outil, tenue, zone
    dict(id='a_cariste', spec=('ouvrier_usine', dict(extras=['vest_hv', 'bonnet'], hat_col='#f4f4ef', vest_col='#e8641a', skin='#8a5a3c')), pose='assis', siege='CH', ctx=dict(volant=True, volant_visible=True, siege=0.46),
         verbe='charge la palette', poste='CH', outil='chariot élévateur', tenue='charlotte, gilet HV, chaussures de sécurité', zone='quai D2'),
    dict(id='a_petrin', spec=('cuisinier', dict(extras=['tablier', 'bonnet'], hat_col='#f4f4ef')), pose='machine', u=8.35, v=3.85, z=FZ, hd=270, frame=1,
         verbe='alimente le pétrin', poste='MX', outil='sac de farine', tenue='charlotte, blouse blanche, tablier', zone='hall'),
    dict(id='a_diviseuse', spec=('ouvriere_usine', dict(extras=['blouse', 'bonnet'], hat_col='#f4f4ef', coat_col='#eceae3')), pose='machine', u=7.05, v=3.85, z=FZ, hd=270, frame=2,
         verbe='surveille la diviseuse', poste='DV', outil='panneau de commande', tenue='charlotte, blouse blanche', zone='hall'),
    dict(id='a_qualite', spec=('technicienne', dict(extras=['blouse', 'lunettes', 'bonnet'], hat_col='#f4f4ef')), pose='tablette', u=8.1, v=6.0, z=FZ, hd=270, frame=0,
         verbe='contrôle la qualité', poste='MD', outil='tablette', tenue='charlotte, blouse, lunettes', zone='hall'),
    dict(id='a_conditionnement', spec=('cuisinier', dict(skin='#7a4a30', extras=['tablier', 'bonnet'], hat_col='#f4f4ef')), pose='porte_caisse', u=9.15, v=6.0, z=FZ, hd=125, frame=1,
         ctx=dict(carton=False, contenu='oeufs', caisse_col='#c4402a', caisse=(0.6, 0.4, 0.22)), verbe='met en caisses', poste='PT', outil='caisse de pain', tenue='charlotte, tablier', zone='hall'),
    dict(id='a_mainteneur', spec=('ouvrier_usine', dict(extras=['vest_hv', 'casque'])), pose='travail_penche', u=3.3, v=6.05, z=FZ, hd=270, frame=0, ctx=dict(outil='main'),
         verbe='répare le convoyeur', poste='C3', outil='clé plate', tenue='casque, gilet HV, gants', zone='hall'),
    dict(id='a_reception', spec=('ouvrier_usine', dict(extras=['vest_hv', 'casque'], hat_col='#f0f0ec', vest_col='#e8641a')), pose='machine', u=11.02, v=2.7, z=FZ, hd=180, frame=1,
         verbe='pousse le transpalette', poste='tp1', outil='transpalette', tenue='casque, gilet HV, chaussures de sécurité', zone='quai D1'),
    dict(id='a_chauffeur', spec=('conducteur_camion', dict()), pose='tablette', u=12.2, v=4.5, z=0.0, hd=270, frame=0, ctx=dict(support='presse_papiers'),
         verbe='signe le bon', poste='T1', outil='presse-papiers', tenue='gilet HV, chaussures de sécurité', zone='cour'),
    dict(id='a_arrivee', spec=('technicienne', dict()), pose='marche', u=10.9, v=8.45, z=0.0, hd=180, frame=1,
         verbe='rejoint son poste', poste='Pa', outil='aucun (arrive du parking)', tenue='blouse, charlotte', zone='cour'),
]


# --------------------------------------------------------------------------------------------------------------------------------------------------------------
#  Équipements spécifiques
# --------------------------------------------------------------------------------------------------------------------------------------------------------------
def _pain_items(S, B, x0, x1, y, z, n, rn):
    """Pains sur un convoyeur : baguettes / miches dorées (ellipsoïdes allongés), espacement irrégulier."""
    cols = ['#c98b3f', '#b8762f', '#d6a053']
    for k in range(n):
        x = x0 + (x1 - x0) * (k + 0.5) / n + rn.uniform(-0.04, 0.04); yy = y + rn.uniform(-0.05, 0.05)
        c = E.M(S, 'pain', cols[k % 3], 0.65, bev=0, spec=0.3)
        with B.at(x, yy, z, yaw=rn.uniform(-12, 12) + 90):
            B.sph(c, (0, 0, 0.05), 0.05, 0.33, 0.06, seg=10, rings=5, zmin=0.0)
            for q in (-0.15, 0, 0.15): B.box(E.M(S, 'pain_s', '#f0d9a2', 0.6, bev=0), -0.03, 0.03, q - 0.01, q + 0.01, 0.1, 0.108)


def petrin(S, e):
    inox = S.mats['inox']; bleu = E.M(S, 'machine_b', '#3b72a8', 0.4, coat=0.5, bev=0.012)
    with S.at(e['u'], e['v'], e.get('z', FZ), e['hd']) as B:
        B.box(bleu, -0.7, 0.7, -0.55, 0.55, 0.0, 0.5); B.box(S.mats['acier_fonce'], -0.72, 0.72, -0.57, 0.57, 0.0, 0.1)      # bâti
        B.cyl(inox, (0.1, 0.0, 0.5), (0.1, 0.0, 0.95), 0.5, 0.52, 28)                                                         # cuve
        B.cyl(S.mats['acier_fonce'], (0.1, 0.0, 0.62), (0.1, 0.0, 0.66), 0.505, 0.505, 28)
        B.box(bleu, -0.6, -0.3, -0.25, 0.25, 0.5, 1.5)                                                                         # colonne
        B.prism_xz(bleu, [(-0.62, 1.3), (-0.62, 1.6), (0.1, 1.6), (0.35, 1.45), (0.3, 1.25), (-0.1, 1.3)], -0.3, 0.3)         # tête
        B.cyl(inox, (0.1, 0.0, 1.25), (0.1, 0.0, 0.6), 0.04, 0.04, 8); B.sph(inox, (0.1, 0.0, 0.8), 0.18, 0.18, 0.1, seg=12, rings=4)   # outil spirale
        grid = E.M(S, 'grille', '#d9dde0', 0.3, metal=0.9, bev=0)                                                              # protection grillagée (rabattue vers l'arrière)
        for k in range(8):
            a = k * math.pi / 4; B.cyl(grid, (0.1 + 0.5 * math.cos(a), 0.5 * math.sin(a), 0.95), (0.1 + 0.5 * math.cos(a), 0.5 * math.sin(a), 1.2), 0.008, 0.008, 4)
        B.cyl(grid, (0.1, 0.0, 1.2), (0.1, 0.0, 1.21), 0.5, 0.5, 20, caps=False)
        B.box(S.mats['noir'], 0.45, 0.6, -0.1, 0.1, 0.45, 0.85) if False else None
        B.box(E.M(S, 'panneau_cmd', '#26313d', 0.4, bev=0.01), 0.3, 0.55, 0.45, 0.62, 0.9, 1.1); B.box(S.mats['glow_vert'], 0.55, 0.56, 0.5, 0.55, 1.0, 1.05)    # pupitre côté opérateur
        # trémie-balance de farine au-dessus + tuyau d'alimentation depuis le plafond
        B.box(inox, -0.4, 0.2, -0.3, 0.3, 1.9, 2.3) if False else None
        B.prism_xz(inox, [(-0.35, 2.0), (0.15, 2.0), (0.05, 1.7), (-0.25, 1.7)], -0.28, 0.28)
        B.tube(E.M(S, 'tuyau_f', '#b9bdc0', 0.3, metal=0.9, bev=0.004), [(-0.1, 0.0, 2.0), (-0.1, 0.0, 3.0), (-1.2, 0.0, 3.5), (-6.8, -1.0, 3.7)] if False else [(-0.1, 0.0, 2.0), (-0.1, 0.0, 3.3)], 0.06, seg=10)
        # monte-cuve vers la diviseuse (côté sortie +x)
        B.box(inox, 0.65, 0.78, -0.3, -0.18, 0.0, 1.9); B.box(inox, 0.65, 0.78, 0.18, 0.3, 0.0, 1.9); B.box(inox, 0.65, 1.1, -0.3, 0.3, 1.85, 1.95)
        B.cyl(inox, (0.95, 0.0, 1.5), (0.95, 0.0, 1.85), 0.3, 0.35, 18)                                                        # cuve de pâte levée
        B.sph(E.M(S, 'pate', '#e8d8b0', 0.8, bev=0, spec=0.2), (0.95, 0.0, 1.82), 0.3, 0.3, 0.08, seg=14, rings=4)
    # tuyau de farine : du mur +u au-dessus de la trémie (relie le silo)
    S.tube_uv(E.M(S, 'tuyau_f', '#b9bdc0', 0.3, metal=0.9, bev=0.004), [(10.8, 0.75 + 0.0, FZ + 3.3), (10.4, 0.8, FZ + 3.4), (9.6, 1.6, FZ + 3.4), (8.6, 2.5, FZ + 3.3), (8.35 + 0.1, 2.8, FZ + 3.3), (8.45, 2.8, FZ + 2.0)], 0.06, seg=10)
    S.reg(e['id'], 'machine', e['u'], e['v'], FZ, e['hd'], raison=e['raison'], role='pétrin spirale 80 kg', amont='silo1 / pal_farine', aval='DV', taille_m=[1.4, 1.1, 1.6], ports=e.get('ports'))


def diviseuse(S, e):
    inox = S.mats['inox']; bleu = E.M(S, 'machine_b', '#3b72a8', 0.4, coat=0.5, bev=0.012)
    with S.at(e['u'], e['v'], e.get('z', FZ), e['hd']) as B:
        B.box(inox, -0.55, 0.55, -0.5, 0.5, 0.35, 1.25); B.box(S.mats['acier_fonce'], -0.55, 0.55, -0.5, 0.5, 0.0, 0.35)
        B.prism_xz(inox, [(-0.5, 1.25), (0.0, 1.25), (-0.12, 1.9), (-0.42, 1.9)] if False else [(-0.5, 1.25), (0.15, 1.25), (0.02, 1.85), (-0.38, 1.85)], -0.4, 0.4)   # trémie conique
        B.box(bleu, 0.3, 0.55, 0.5, 0.56, 0.7, 1.15); B.box(S.mats['glow_vert'], 0.35, 0.4, 0.56, 0.575, 1.0, 1.05)
        B.box(S.mats['acier_fonce'], 0.55, 0.62, -0.2, 0.2, 0.75, 0.95)                                                       # goulotte de sortie des pâtons
        for k in range(3): B.sph(E.M(S, 'pate', '#e8d8b0', 0.8, bev=0, spec=0.2), (0.7 + k * 0.1, 0.0, 0.88), 0.07, 0.07, 0.06, seg=8, rings=3)
    S.reg(e['id'], 'machine', e['u'], e['v'], FZ, e['hd'], raison=e['raison'], role='diviseuse-bouleuse', amont='MX', aval='PR', taille_m=[1.1, 1.0, 1.9], ports=e.get('ports'))


def pousse(S, e):
    blanc = E.M(S, 'panneau_p', '#eef0ee', 0.45, bev=0.012); inox = S.mats['inox']
    with S.at(e['u'], e['v'], e.get('z', FZ), e['hd']) as B:
        B.box(blanc, -0.75, 0.75, -0.55, 0.55, 0.12, 2.2); B.box(S.mats['acier_fonce'], -0.77, 0.77, -0.57, 0.57, 0.0, 0.12); B.box(inox, -0.77, 0.77, -0.57, 0.57, 2.2, 2.26)
        # porte vitrée côté opérateur (+y) : hublot éclairé
        B.box(S.mats['verre'] if S.passe != 'emission' else S.mats['glow_lampe'], -0.45, 0.45, 0.551, 0.565, 0.8, 1.9) if True else None
        B.box(inox, -0.5, 0.5, 0.56, 0.585, 0.76, 0.8); B.box(inox, -0.5, 0.5, 0.56, 0.585, 1.9, 1.94)
        B.box(S.mats['inox'], 0.38, 0.42, 0.56, 0.6, 0.95, 1.4)                                                                   # poignée
        B.box(E.M(S, 'panneau_cmd', '#26313d', 0.4, bev=0.01), -0.7, -0.5, 0.551, 0.575, 1.2, 1.5); B.box(S.mats['glow_ambre'], -0.64, -0.6, 0.575, 0.58, 1.3, 1.34)
        B.cyl(inox, (-0.4, 0.0, 2.26), (-0.4, 0.0, 2.6), 0.07, 0.07, 10); B.cyl(inox, (0.3, 0.0, 2.26), (0.3, 0.0, 2.5), 0.12, 0.12, 12)   # humidificateur et extraction
        B.tube(E.M(S, 'tuyau_eau', '#3a6ea5', 0.4, bev=0), [(-0.4, 0.0, 2.6), (-0.4, -0.3, 2.9), (-0.9, -0.5, 2.9)], 0.03, seg=6)
    S.reg(e['id'], 'machine', e['u'], e['v'], FZ, e['hd'], raison=e['raison'], role='cabine de pousse', amont='DV', aval='FO', taille_m=[1.5, 1.1, 2.3], ports=e.get('ports'))


def four_tunnel(S, e):
    inox = S.mats['inox']; gr = E.M(S, 'four_c', '#4a525a', 0.45, metal=0.6, bev=0.015); rouge = S.mats['rouge']
    with S.at(e['u'], e['v'], e.get('z', FZ), e['hd']) as B:
        B.box(S.mats['acier_fonce'], -1.55, 1.55, -0.72, 0.72, 0.0, 0.3)                                                      # socle
        B.box(gr, -1.55, 1.55, -0.72, 0.72, 0.3, 1.9)                                                                          # caisson
        for sd in (-1, 1):
            for k in range(6): B.box(inox, -1.45 + k * 0.58, -1.43 + k * 0.58 + 0.5, sd * 0.725 - (0.0 if sd > 0 else 0.015), sd * 0.725 + (0.015 if sd > 0 else 0.0), 0.35, 1.85)   # panneaux d'accès
        B.box(inox, -1.57, 1.57, -0.74, 0.74, 1.9, 1.96)
        # bouches d'entrée (x = -1.55) et de sortie (x = +1.55) : glow orange, tapis de sortie qui dépasse
        B.box(S.mats['noir'], -1.58, -1.55, -0.3, 0.3, 0.55, 0.95); B.box(S.mats['noir'], 1.55, 1.58, -0.3, 0.3, 0.55, 0.95)
        B.box(S.mats['glow_four'], -1.585, -1.57, -0.26, 0.26, 0.6, 0.64); B.box(S.mats['glow_four'], 1.57, 1.585, -0.26, 0.26, 0.6, 0.64)
        B.box(E.M(S, 'bande_four', '#2a2c30', 0.9, bev=0), 1.55, 1.85, -0.3, 0.3, 0.88, 0.9)
        B.box(S.mats['acier'], 1.55, 1.85, -0.34, -0.3, 0.8, 0.9); B.box(S.mats['acier'], 1.55, 1.85, 0.3, 0.34, 0.8, 0.9)
        # panneau de commande + voyants
        B.box(E.M(S, 'panneau_cmd', '#26313d', 0.4, bev=0.01), -1.2, -0.7, 0.725, 0.76, 1.0, 1.5); B.box(S.mats['glow_vert'], -1.1, -1.05, 0.76, 0.77, 1.3, 1.35); B.box(S.mats['glow_ambre'], -0.95, -0.9, 0.76, 0.77, 1.3, 1.35)
        # hotte d'extraction + conduit rectangulaire vers la cheminée
        B.prism_xz(inox, [(-0.8, 1.96), (0.4, 1.96), (0.2, 2.4), (-0.6, 2.4)], -0.5, 0.5); B.box(inox, -0.5, -0.1, -0.2, 0.2, 2.4, 3.4)
        # conduite de gaz (jaune) le long du caisson, vers le mur
        gz = E.M(S, 'gaz', '#e0b01a', 0.4, bev=0)                                                                                # conduite de gaz jaune : mur du fond (v0) -> dessus du four -> brûleurs
        B.tube(gz, [(1.0, -0.5, 1.96), (1.0, -0.5, 2.7), (1.0, -2.28, 2.7)], 0.04, seg=8); B.box(S.mats['acier_fonce'], 0.9, 1.1, -2.31, -2.27, 2.55, 2.85)
        B.box(rouge, 0.5, 0.8, 0.725, 0.74, 0.35, 0.55)                                                                          # arrêt d'urgence
        # pains à l'entrée du four (sur la bande, visibles par la bouche d'entrée) : 5 pâtons
    S.reg(e['id'], 'machine', e['u'], e['v'], FZ, e['hd'], raison=e['raison'], role='four tunnel gaz (compression : 3,1 m au lieu de 12 à 36 m)', amont='PR', aval='C2', taille_m=[3.1, 1.45, 2.4], ports=e.get('ports'), comprime=True)
    # cheminée : part du conduit de la hotte (x local -0.3 -> u = e.u + 0.3 puisque le four est tourné de 180 deg) et dépasse le faîtage de 1,1 m
    hl = S.plan['hall']; z0 = FZ + 3.4; zt = FZ + hl['ridge'] + 1.3
    E.cheminee(S, dict(id='cheminee1', u=e['u'] + 0.3, v=e['v'], z=z0, h=zt - z0, r=0.27, source='FO', raison='évacue les fumées de combustion du four tunnel (relié à la hotte, panache discret)'))
    vm = (hl['v0'] + hl['v1']) / 2; zr = FZ + hl['eave'] + (hl['ridge'] - hl['eave']) * (e['v'] - hl['v0']) / (vm - hl['v0'])
    if S.mode == 'ext': S.cyl_v(S.mats['acier_fonce'], e['u'] + 0.3, e['v'], zr - 0.1, zr + 0.35, 0.42, 0.3, seg=18)     # solin d'étanchéité à la traversée du toit


def trancheuse(S, e):
    inox = S.mats['inox']
    with S.at(e['u'], e['v'], e.get('z', FZ), e['hd']) as B:
        B.box(S.mats['acier_fonce'], -0.45, 0.45, -0.4, 0.4, 0.0, 0.3); B.box(inox, -0.45, 0.45, -0.4, 0.4, 0.3, 1.0)
        B.box(L.paint('#cfe3ea', 0.1, alpha=0.35, bev=0, name='carter_clair'), -0.3, 0.3, -0.3, 0.3, 1.0, 1.35)
        for k in range(5): B.box(S.mats['acier'], -0.25 + k * 0.12, -0.24 + k * 0.12, -0.26, 0.26, 1.02, 1.3)
        B.box(E.M(S, 'panneau_cmd', '#26313d', 0.4, bev=0.01), 0.0, 0.2, 0.4, 0.43, 0.6, 0.9); B.box(S.mats['glow_vert'], 0.05, 0.08, 0.43, 0.44, 0.75, 0.8)
    S.reg(e['id'], 'machine', e['u'], e['v'], FZ, e['hd'], raison=e['raison'], role='trancheuse à lames', amont='C3', aval='BG', taille_m=[0.9, 0.8, 1.35], ports=e.get('ports'))


def ensacheuse(S, e):
    inox = S.mats['inox']; bleu = E.M(S, 'machine_b', '#3b72a8', 0.4, coat=0.5, bev=0.012)
    with S.at(e['u'], e['v'], e.get('z', FZ), e['hd']) as B:
        B.box(S.mats['acier_fonce'], -0.65, 0.65, -0.45, 0.45, 0.0, 0.3); B.box(bleu, -0.65, 0.65, -0.45, 0.45, 0.3, 1.2)
        B.box(inox, -0.2, 0.5, -0.45, 0.45, 1.2, 1.55)
        B.cyl(E.M(S, 'film_rouleau', '#f2f2f0', 0.4, bev=0), (-0.35, -0.2, 1.45), (-0.35, 0.2, 1.45), 0.2, 0.2, 18)        # bobine de film
        B.box(inox, -0.4, -0.3, -0.3, 0.3, 1.2, 1.45)
        B.box(S.mats['verre'] if S.passe != 'emission' else S.mats['glow_lampe'], 0.0, 0.45, 0.452, 0.462, 0.5, 1.05)
        B.box(E.M(S, 'panneau_cmd', '#26313d', 0.4, bev=0.01), -0.5, -0.2, 0.45, 0.475, 0.7, 1.05); B.box(S.mats['glow_ambre'], -0.45, -0.4, 0.475, 0.485, 0.9, 0.95)
        B.tube(E.M(S, 'tuyau_air', '#3a6ea5', 0.4, bev=0), [(-0.5, -0.2, 1.55), (-0.6, -0.4, 2.2), (-1.4, -0.4, 2.6)], 0.025, seg=6)    # air comprimé
    S.reg(e['id'], 'machine', e['u'], e['v'], FZ, e['hd'], raison=e['raison'], role='ensacheuse à film', amont='SL', aval='C4', taille_m=[1.3, 0.9, 1.55], ports=e.get('ports'))


def detecteur_metaux(S, e):
    with S.at(e['u'], e['v'], e.get('z', FZ), e['hd']) as B:
        m = E.M(S, 'portique', '#d8dde0', 0.35, metal=0.5, bev=0.01)
        B.box(m, -0.25, 0.25, -0.36, -0.28, 0.9, 1.35); B.box(m, -0.25, 0.25, 0.28, 0.36, 0.9, 1.35); B.box(m, -0.25, 0.25, -0.36, 0.36, 1.27, 1.35)
        B.box(S.mats['glow_vert'], 0.0, 0.05, 0.36, 0.38, 1.25, 1.3); B.box(S.mats['rouge'], -0.1, -0.05, 0.36, 0.38, 1.25, 1.3)
    S.reg(e['id'], 'machine', e['u'], e['v'], FZ, e['hd'], raison=e['raison'], role='détecteur de métaux (contrôle qualité)', amont='C4', aval='PT', taille_m=[0.5, 0.7, 0.5])


def chariot_plaques(S, e):
    """Chariot à plaques de pain (rack trolley) : 2 montants, 12 niveaux, roulettes ; chargé de baguettes ou vide."""
    rn = random.Random(int(e['u'] * 10))
    inox = S.mats['inox']; fr = E.M(S, 'chariot_inox', '#c5c9cc', 0.28, metal=0.9, bev=0.006)
    with S.at(e['u'], e['v'], e.get('z', FZ), e['hd']) as B:
        for sx in (-0.4, 0.4):
            for sy in (-0.35, 0.35): B.box(fr, sx - 0.015, sx + 0.015, sy - 0.015, sy + 0.015, 0.1, 1.85)
        for k in range(12):
            z = 0.2 + k * 0.14
            B.box(fr, -0.41, 0.41, -0.36, -0.34, z, z + 0.012); B.box(fr, -0.41, 0.41, 0.34, 0.36, z, z + 0.012)
            if rn.random() < e.get('charge', 1.0):
                B.box(E.M(S, 'plaque', '#4a4e52', 0.5, metal=0.6, bev=0), -0.38, 0.38, -0.33, 0.33, z + 0.012, z + 0.02)
                for q in range(3):
                    B.sph(E.M(S, 'pain', ['#c98b3f', '#b8762f', '#d6a053'][q % 3], 0.65, bev=0, spec=0.3), (0.0, -0.2 + q * 0.2, z + 0.055), 0.34, 0.07, 0.04, seg=8, rings=3, zmin=0.0)
        for sx in (-0.4, 0.4):
            for sy in (-0.35, 0.35): B.cyl(S.mats['caoutchouc'], (sx, sy, 0.05), (sx, sy, 0.05), 0.05, 0.05, 8) if False else B.box(S.mats['caoutchouc'], sx - 0.04, sx + 0.04, sy - 0.04, sy + 0.04, 0.0, 0.1)
    S.reg(e['id'], 'chariot_plaques', e['u'], e['v'], FZ, e['hd'], raison=e['raison'], charge=e.get('charge'), taille_m=[0.9, 0.8, 1.85])


def lavabo(S, e):
    with S.at(e['u'], e['v'], e.get('z', FZ), e['hd']) as B:
        B.box(S.mats['inox'], -0.4, 0.4, -0.3, 0.3, 0.78, 0.9); B.box(S.mats['inox'], -0.38, 0.38, -0.28, 0.28, 0.0, 0.78) if False else None
        for sx in (-0.35, 0.35): B.box(S.mats['inox'], sx - 0.02, sx + 0.02, -0.25, 0.25, 0.0, 0.78)
        B.box(E.M(S, 'cuvette', '#bfc4c8', 0.2, metal=0.8, bev=0), -0.3, 0.3, -0.2, 0.2, 0.84, 0.9)
        B.tube(S.mats['inox'], [(0.0, -0.22, 0.9), (0.0, -0.22, 1.15), (0.0, -0.1, 1.2)], 0.015, seg=6)
        B.box(S.mats['blanc'], -0.1, 0.1, -0.29, -0.25, 1.1, 1.3)
    S.reg(e['id'], 'lavabo', e['u'], e['v'], FZ, e['hd'], raison=e['raison'])


def casiers(S, e):
    with S.at(e['u'], e['v'], e.get('z', FZ), e['hd']) as B:
        for k in range(5):
            c = E.M(S, 'casier', ['#3f6a9a', '#3f6a9a', '#7a8b9a', '#3f6a9a', '#7a8b9a'][k], 0.5, bev=0.01)
            B.box(c, -0.65 + k * 0.26, -0.65 + k * 0.26 + 0.25, -0.3, 0.3, 0.0, 1.8)
            B.box(S.mats['acier'], -0.65 + k * 0.26 + 0.05, -0.65 + k * 0.26 + 0.2, 0.3, 0.31, 1.0, 1.02)
    S.reg(e['id'], 'casiers', e['u'], e['v'], FZ, e['hd'], raison=e['raison'], taille_m=[1.3, 0.6, 1.8])


def bureau_vitre(S, e):
    with S.at(e['u'], e['v'], e.get('z', FZ), e['hd']) as B:
        B.box(E.M(S, 'bois_b', '#9b7a55', 0.6, bev=0.01), -0.6, 0.6, -0.35, 0.35, 0.7, 0.75)
        for sx in (-0.55, 0.55): B.box(S.mats['acier_fonce'], sx - 0.02, sx + 0.02, -0.3, 0.3, 0.0, 0.7)
        B.box(S.mats['noir'], -0.1, 0.25, -0.05, 0.05, 0.75, 1.02) ; B.box(S.mats['glow_lampe'] if S.passe == 'emission' else E.M(S, 'ecran', '#2a4a6a', 0.2, bev=0), 0.05, 0.07, -0.04, 0.04, 0.8, 0.98) if False else None
        B.box(S.mats['noir'], -0.25, 0.15, -0.28, -0.1, 0.75, 1.1)
        B.box(E.M(S, 'chaise', '#2d2f35', 0.7, bev=0.02), -0.95, -0.55, -0.22, 0.22, 0.4, 0.46); B.box(E.M(S, 'chaise', '#2d2f35', 0.7, bev=0.02), -0.97, -0.92, -0.22, 0.22, 0.46, 0.95)
    S.reg(e['id'], 'bureau', e['u'], e['v'], FZ, e['hd'], raison=e['raison'])


def table_cond(S, e):
    E.table_atelier(S, dict(e, z=FZ))
    # caisses de pain posées sur la table (en cours de remplissage)
    with S.at(e['u'], e['v'], FZ + 0.9, e['hd']) as B:
        B.box(E.M(S, 'caisse_pl', '#c4402a', 0.45, bev=0.012), -0.3, 0.3, -0.2, 0.2, 0.0, 0.22)
        for k in range(3): B.sph(E.M(S, 'sac_pain', '#e8e2cf', 0.5, bev=0, spec=0.2), (-0.15 + k * 0.15, 0.0, 0.2), 0.07, 0.18, 0.05, seg=8, rings=3, zmin=0.0)


BUILD = dict(
    petrin=petrin, diviseuse=diviseuse, pousse=pousse, four_tunnel=four_tunnel, trancheuse=trancheuse, ensacheuse=ensacheuse, detecteur_metaux=detecteur_metaux,
    chariot_plaques=chariot_plaques, lavabo=lavabo, casiers=casiers, bureau_vitre=bureau_vitre, table=table_cond,
    palette=E.palette, transpalette=E.transpalette, chariot=E.chariot, camion=E.camion, convoyeur=None, silo=E.silo, transformateur=E.transfo, compresseur=E.compresseur,
    benne=E.benne, armoire_elec=E.armoire_elec, voiture=E.voiture, arbre=E.arbre, rack=E.rack,
)


def convoyeur_pain(S, e):
    E.convoyeur(S, e)
    if e.get('items') == 'pains':
        rn = random.Random(5)
        with S.at(e['u'], e['v'], e.get('z', FZ), e['hd']) as B:
            _pain_items(S, B, 0.15, e['L'] - 0.15, 0.0, e.get('h', 0.9) + 0.0, 9, rn)
    elif e['id'] == 'C2':
        rn = random.Random(6)
        with S.at(e['u'], e['v'], e.get('z', FZ), e['hd']) as B:
            _pain_items(S, B, 0.2, e['L'] - 0.2, 0.0, e.get('h', 0.9), 3, rn)
    elif e['id'] == 'C4':
        with S.at(e['u'], e['v'], e.get('z', FZ), e['hd']) as B:
            for k in range(2): B.sph(E.M(S, 'sac_pain', '#e8e2cf', 0.5, bev=0, spec=0.2), (0.3 + k * 0.45, 0.0, e.get('h', 0.9) + 0.06), 0.17, 0.09, 0.06, seg=8, rings=3, zmin=0.0)


BUILD['convoyeur'] = convoyeur_pain


EXTERIEUR = ('camion', 'silo', 'transformateur', 'compresseur', 'voiture', 'arbre')


def hauteur_sol(e):
    """z du sol sous l'objet : 0 dans la cour, FZ (quai surélevé) dans le hall et l'annexe."""
    if e['type'] in EXTERIEUR or e['id'] == 'benne_ext': return 0.0
    return FZ


def construire(S):
    """Construit toute la scène à partir du PLAN : coque, équipements, signalisation, marquages, humains."""
    import usine_coque as K
    K.coque(S)
    for e in EQ:
        e = dict(e); e['z'] = e.get('z', hauteur_sol(e))
        if e['type'] == 'camion': e['type'] = e['kind_c']
        BUILD['camion' if e['type'] in ('caisse', 'plateau') else e['type']](S, e)
    hl = PLAN['hall']
    E.extincteur(S, 7.0, hl['v0'] + 0.35, FZ, +1, 'ext1', 'u'); E.extincteur(S, hl['u0'] + 0.35, 6.0, FZ, +1, 'ext2', 'v'); E.extincteur(S, 6.3, hl['v1'] - 0.35, FZ, -1, 'ext3', 'u')
    E.signal(S, 5.0, hl['v0'] + 0.31, FZ + 1.7, 'u', +1, 'danger', 'sig_four'); E.signal(S, hl['u0'] + 0.31, 3.5, FZ + 1.7, 'v', +1, 'interdit', 'sig_interdit')
    E.signal(S, 9.0, hl['v1'] - 0.31, FZ + 2.4, 'u', -1, 'issue', 'sig_issue_int')
    # allée piétonne jaune entre les deux rangées, voie du chariot devant le quai D2, passages protégés devant le sas et l'issue
    E.bande_marquage(S, 1.9, 3.5 + 0.0, 9.6, 3.5, 0.1, 'marq_jaune', FZ) if False else None
    E.bande_marquage(S, 1.9, 5.75, 10.5, 5.75, 0.1, 'marq_jaune', FZ); E.bande_marquage(S, 5.3, 7.55 - 0.0, 10.5, 7.55, 0.1, 'marq_jaune', FZ) if False else None
    E.bande_marquage(S, 10.0, 5.75, 10.0, 3.6, 0.1, 'marq_jaune', FZ); E.bande_marquage(S, 10.0, 3.6, 4.4, 3.6, 0.1, 'marq_jaune', FZ) if False else None
    E.passage_pieton(S, 2.4, 7.0, 90, 1.2, 1.4, FZ, 5); E.passage_pieton(S, 10.2, 5.2, 90, 1.2, 0.9, FZ, 4)
    humains(S)
    S.reg('sol_hall', 'sol', 5.65, 4.2, FZ, 0, raison='plancher résine du hall, même teinte que la cour au pied des quais', teinte_sol='epoxy')
    return S


def humains(S):
    eqd = {e['id']: e for e in EQ}; PLAN['acteurs'] = []
    for a in ACTEURS:
        base, over = a['spec']; spec = E.acteur_spec(base, **dict(over, id=a['id']))
        if a.get('siege'):
            ch = eqd[a['siege']]; u, v, z = E.chariot_siege(dict(ch, z=FZ)); hd = ch['hd']
        else:
            u, v, z, hd = a['u'], a['v'], a['z'], a['hd']
        S.humain(a['id'], spec, a['pose'], u, v, z, hd, frame=a.get('frame', 0), ctx=a.get('ctx'), verbe=a['verbe'], poste=a['poste'], outil=a['outil'], tenue=a['tenue'], zone=a['zone'])
        PLAN['acteurs'].append(dict(id=a['id'], u=u, v=v, z=z, verbe=a['verbe'], poste=a['poste'], metier=base, pose=a['pose'], outil=a['outil'], tenue=a['tenue']))


# --------------------------------------------------------------------------------------------------------------------------------------------------------------
#  Texte du plan (gate P1) : le reste du PLAN_pain.md est généré depuis les données ci-dessus par `usine_plan_md.py`
# --------------------------------------------------------------------------------------------------------------------------------------------------------------
NARRATIF = dict(
    titre='Boulangerie industrielle (famille 5, type f2) : plan de circulation avant dessin',
    synthese="Une ligne de pain en U dans un hall de 10,3 x 7,4 m (76 m2) sur quai surélevé de 1,15 m : la matière entre par la porte D1, remonte la ligne vers le fond (-u), "
             "fait demi-tour par le convoyeur de refroidissement et ressort par la porte D2, sur la MÊME face que la réception (les deux camions de 9 m tiennent côte à côte dans la parcelle de 10 m). "
             "Une seule annexe (vestiaire + lavage des mains + sas), reliée au hall par une porte intérieure ; l'issue de secours donne sur la cour.",
    reseaux=[
        ('Matière', "farine en vrac : silo -> tuyau -> pétrin ; sacs : camion T1 -> transpalette -> palette de réception -> pétrin ; pâte : pétrin -> diviseuse -> pousse -> four tunnel (transferts directs, machines accolées) ; pain : "
                    "convoyeur C2 -> C3 (refroidissement, 4 m) -> trancheuse -> ensacheuse -> C4 + détecteur de métaux -> table de conditionnement -> palette -> cariste -> camion T2."),
        ('Personnes', "parking -> escalier extérieur (7 marches) -> porte de l'annexe -> lavabo + vestiaire -> porte intérieure (sas) -> postes (pétrin, diviseuse, qualité, conditionnement, maintenance) -> issue de secours -> cour. "
                      "Le cheminement jaune longe les machines ; la traversée de la voie du cariste est un passage piéton marqué."),
        ('Véhicules', "route -> portail -> aire devant les quais (camion T1 en D1, camion T2 en D2, un seul sens, cabine à droite) -> route. Le cariste n'a de voie que dans le hall et sur le quai ; la cour est réservée aux camions."),
    ],
    etats="Sale / propre : farine au sol et poudrage sous le pétrin, quai taché devant D1 ; la sortie (tranchée, ensachée) est propre. Plein / vide : palette de farine pleine, palette d'ingrédients entamée, palette de caisses à 45 %, chariot à plaques "
          "plein et chariot vide, benne de rebuts remplie à moitié. Marche / arrêt : four allumé (bouche orange, panache), voyants verts sur les machines en marche.",
    densite="9 humains actifs (cariste, boulanger au pétrin, opératrice diviseuse, contrôle qualité, conditionneur, mainteneur, réceptionnaire, chauffeur, salariée qui arrive) pour un effectif jeu de 16 emplois : l'écran montre un échantillon (F+12), "
            "la capacité réelle est plus grande que l'effectif visible (équipes de 2 x 8 h). 100 % en EPI : charlotte, gilet haute visibilité, chaussures de sécurité, casque pour le quai et la maintenance, blouse en zone alimentaire.",
    compression="Four tunnel : 3,1 m au lieu de 12 à 36 m ; cabine de pousse : 1,5 m au lieu de 15 à 30 m ; refroidissement : 4 m au lieu de 40 min de spirale. Silo : 2 sur 4 à 8 ; objets à leur taille réelle ; seul le NOMBRE d'éléments est comprimé (échelle B).",
    portes="D1 et D2 : portes sectionnelles de quai 2,6 x 2,8 m (relevées), butoirs, niveleur, feu de quai ; Pa : porte piéton de l'annexe (0,95 x 2,15 m, ouverte, escalier de 7 marches) ; Pint : porte intérieure annexe -> hall ; Pissue : issue de secours verte sur la face +v.",
)
