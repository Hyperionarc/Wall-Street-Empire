# Annote les 12 captures brutes (brut/NN_*.jpg) : python3 -I tools/factory_ai/ecart_aaa/annoter.py  (rouge = écart, orange = moyen, vert = point fort ; codes = critères de GRILLE_VISUELLE_AAA.md)
from PIL import Image, ImageDraw, ImageFont
import os
B=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','..','wall-street-empire','assets','_apercus_jeu','ecart_aaa')+'/'
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',13)
# (x,y,w,h, couleur 'r' écart / 'g' point fort / 'o' moyen, étiquette)
A={
'01_ville_large':[(60,0,1220,110,'r','E1/E2 aucun flou ni voile en haut : netteté uniforme'),(540,540,520,140,'r','E1 idem en bas'),(1040,390,210,130,'r','D1 aucune ombre au sol des maisons'),(730,170,70,55,'o','F5 1 seule grue pour 200 bâtiments'),(60,410,360,170,'r','J1 57 % de pixels gris neutres'),(560,290,360,70,'r','F1 rues vides : 0,3 % de pixels animés')],
'02_ville_centre':[(380,420,520,200,'g','B1/D2 passants 25 px, ombre de contact'),(380,150,520,260,'r','D1 le Mall ne projette aucune ombre'),(60,85,100,80,'o','F5 un échafaudage'),(60,440,300,180,'r','F1 rue sans piéton'),(800,560,300,130,'o','G1 enseignes OK, façades à patiner')],
'03_ville_rue_proche':[(100,420,330,220,'g','B1/D2 AAA : 1,75 m = 25 px, ombres'),(200,150,820,330,'r','D1 aucune ombre portée du bâtiment sur le parvis'),(60,0,500,120,'r','E1 aucun flou de premier plan'),(620,480,300,200,'o','G2 parvis nu : 34 % de blocs plats')],
'04_usine_ext':[(600,300,440,250,'r','A1/B4 hangars minuscules, f2 et f3 = même sprite'),(60,430,740,260,'r','G2 lot vide (marquage seul)'),(780,335,40,45,'o','F2 aucun ouvrier ni camion, pas de fumée'),(60,60,560,300,'o','D1 arbres sans ombre portée au sol')],
'05_ferme_ext':[(540,180,500,260,'g','F1/C1 animaux, clôtures, camion : AAA'),(350,250,380,200,'r','F2 aucun fermier, pas de poussière'),(60,120,380,330,'o','G3 forêt : masse sombre répétitive'),(660,400,170,120,'o','D2 contact au sol faible')],
'06_port_large':[(300,60,800,330,'r','G2/B4 lots d\'asphalte vides : 42 % plats'),(900,490,380,200,'o','E3 eau : motif d\'écailles, sans reflet'),(700,390,580,230,'o','C3 conteneurs sous-définis'),(60,60,260,200,'r','E2 pas de brume ni perspective aérienne')],
'07_port_proche':[(700,400,580,350,'r','C3 conteneurs en voxels flous au zoom 1,4'),(60,200,620,360,'r','G2 45 % de blocs plats : dalle sans activité'),(830,440,70,40,'o','B3 voiture seule dans le terminal')],
'08_interieur_ferme':[(200,195,780,390,'r','H2/T1 fond uni bleu nuit : 56 % de pixels sombres'),(630,470,100,50,'o','F2 ouvriers petits, peu de gestes'),(180,70,820,600,'o','I3 fenêtre = 47 % de l\'écran')],
'09_interieur_usine':[(40,15,1210,760,'r','I3 fenêtre = 89 % de l\'écran'),(60,150,300,520,'r','J2 pelouse saturée (S>0,6 : 38 %)'),(440,400,150,110,'g','F2 bureau animé (équipe)'),(290,250,190,120,'o','I1 libellés denses sur la scène')],
'10_usine_immersive':[(0,0,1280,800,'o','J1 herbe S>0,6 : 21 %, hors charte (vert désaturé)'),(430,330,170,140,'g','C1 détail du bureau : AAA'),(220,200,100,90,'o','F2 chariot figé ? à confirmer hors headless'),(520,120,200,80,'o','H2 intérieur ≠ extérieur (hangars à cheminée)')],
'11_interface_produits':[(590,310,320,360,'g','I2 tableau Local/Moyenne/Pondération (CapLab)'),(450,330,125,70,'r','I2 camembert « Production » vide'),(95,295,110,120,'o','H1 photo IA vs icône vectorielle'),(70,65,860,610,'o','I3 fenêtre = 50 % de l\'écran')],
'12_interface_fiche':[(620,285,520,210,'g','I2 fournisseurs comparés (Livré/Qualité/Délai/Fret)'),(180,65,980,605,'r','I3 fenêtre = 57 % de l\'écran'),(195,130,950,70,'o','H2 aperçu intérieur coupé (bande de 70 px)')],
}
COL={'r':(235,64,52),'g':(60,200,90),'o':(245,160,30)}
os.makedirs(B,exist_ok=True)
for n,L in A.items():
    im=Image.open(B+'brut/'+n+'.jpg').convert('RGBA'); d=ImageDraw.Draw(im,'RGBA')
    for i,(x,y,w,h,c,t) in enumerate(L,1):
        col=COL[c]; d.rectangle([x,y,x+w,y+h],outline=col+(255,),width=3)
        tw=d.textlength(t,font=F); lx=min(max(x,0),1280-tw-14); ly=y-20 if y>=22 else y+h+2
        d.rectangle([lx,ly,lx+tw+10,ly+19],fill=(10,10,20,225)); d.text((lx+5,ly+2),t,fill=col+(255,),font=F)
    im.convert('RGB').save(B+n+'_annote.jpg',quality=90)
    print(n)
