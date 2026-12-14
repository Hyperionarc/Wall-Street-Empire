# Registre producteur - cochons ext v4 (retouches ciblees apres l'audit independant cochons_v3.md)

Pas de FLUX : meme base (seed 201), meme composition v3, retouches locales. Le verdict final revient a l'auditeur independant (rien n'est verrouille).
Tuiles : 3 tuiles x2 lues (`tuiles/`), detecteurs dans `detecteurs.json`. Note : `auditer_tuiles.py` plante sur `rapport_modele.md` quand il y a 0 blob (KeyError 'aire_mediane') ; tuiles et detecteurs sont ecrits avant le plantage (outil de l'auditeur, non modifie).

| Defaut audit | Traitement | Resultat (tuiles a 100 %) |
|---|---|---|
| E1 majeur : cloture filaire sur le versant arriere du toit (540-650, 372-415) | cloture effacee dans la bande (poteaux + fils fins, seuil de contraste), tole reconstituee par convolution normalisee + grain ; lanterneau conserve | cloture absente, le toit est continu ; leger grain un peu plus lisse que la tole voisine |
| E2 blob noir au quai | pixels < 52 de luminance dans (512-538, 500-522) repeints avec le beton voisin | blob absent ; trace brune tres legere au pied de la face du quai |
| E3 halos blancs sous les roues | arc clair sous les pneus retire des sprites vehicules (copie en memoire, fichiers vehicules_v3 intacts) | halos absents sur camion de porcs, camion d'aliment, tracteur et tonne |
| E4 poussiere de detourage | composantes isolees + pointes d'1 px de l'alpha retirees (660 px) | les pixels isoles ont disparu ; il reste la frange irreguliere continue (bande olive de 3-5 px) le long du haut des clotures : defaut mineur connu, non traite |
| E5 porcs en contact | 4 porcs ecartes (2-14 px) ; 0 paire en contact (silhouettes dilatees de 3 px) | plus de museau contre museau |
| E6 porcs trop gros | echelle x0,8 (E_PORC 2,0 -> 1,6), memes positions, nombre (49), poses et robes | porc ~1,1x la taille reelle au lieu de 1,4x |
| E7 ombres / deux styles d'auges | non traites (hors liste du coordinateur) | inchange |

Preuve par diff pixel v3 -> v4 : 32 263 px changes sur 655 360 (4,9 %), tous dans les zones declarees (cloture, blob, porcs + ombres, vehicules, poussiere d'alpha) ; 0 pixel change hors zones declarees (`pilote/_meta/diff_pixels_ext_v3_v4.json`).
Controles : les 39 regles de `verifier_porcs_v3.py` OK (`pilote/_meta/regles_ferme_cochons_ext_v4.json`) ; P6 (dispersion) 0,27 pour un seuil de 0,25.
Defauts restants : frange irreguliere du haut des clotures ; porcs toujours repetes (4 poses de base) ; ombres de porcs legerement decollees ; 2 styles d'auges.
