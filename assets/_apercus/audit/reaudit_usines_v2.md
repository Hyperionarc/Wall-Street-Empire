# Re-audit indépendant — USINES v2 : pain, métal, confection (commit cc3ad35)

Étiquettes : [MESURE] script, [OEIL] visuel. Lu : 6 sprites (ext/int) sur gris 226, crops HD des coupes, flux F9, plans `PLAN_*.md`, `RECHERCHE_USINES.md`, code `usine_flux.py`. Je n'ai rien corrigé.

## Verdict : P1 plans OK ; P2 images LIVRABLES (0 critique), 2 majeurs de lisibilité/variété à traiter

## P1 — plans (relecture + contre-mesure personnelle)
- [MESURE] Je n'ai pas repris le vérificateur du producteur : j'ai réutilisé ses grilles d'obstacles (pas 25 cm) avec mon propre test (4-connexité, érosion), contre-épreuve incluse. Arêtes « pied » : 8/8 connectées pour les 3 usines à érosion 0,30, 0,40 et 0,45 m (passage 0,9 m). Le « 0,5 m » de largeur minimale annoncé par le producteur est un artefact du plus court chemin (A* qui frotte les obstacles), pas un goulot réel. Arêtes « camion » : 4/4 jusqu'à un passage de 3,0 m ; métal tombe à 2/4 à 3,5 m (cour juste suffisante). Plans cohérents avec la recherche (S1 à S10, 11 sources lues) : flux en U unique, même camion dedans/dehors, quai à 1,15 m.
- Réserve : le vérificateur accepte une arête « machine » dès que les ports sont à moins de 0,6 m et « convoyeur » dès que les extrémités touchent (aucune hauteur testée, le producteur le dit) ; le relecteur P1 indépendant du plan n'avait pas eu lieu avant moi.

## P2 — images (F+1…F+14, § 8, § 9)
| Usine | Verdict | Constat |
|---|---|---|
| pain ext/int | LIVRABLE | [MESURE] pente 0,498/-0,499, emprise ext = int (même bas 558). Hall à deux pans, silos de farine, cheminée à panache, 2 camions à UNE cabine contre les quais, voiture, benne, transfo : lisible. Coupe : four tunnel, pétrin, convoyeurs, cariste, 6 à 7 humains en blouse/charlotte sur 9 annoncés, mur bas en brique. |
| metal ext/int | LIVRABLE | pente 0,498/-0,499, même bas 493. Presse plieuse, cellule de soudure grillagée, laser, pont, 7 humains avec EPI, camion et fourgon. Coupe dense mais lisible en HD. |
| confection ext/int | LIVRABLE | pente 0,498/-0,499 ; **int 6 px plus court que ext (464 contre 470)** : décalage d'ancre à vérifier au branchement. Chaîne de 5 couturières, table de coupe avec rouleau, racks de tissu, camions rouge et vert à une cabine. |

## Majeurs
1. **Les trois usines partagent la même coque** (même hall, même annexe à auvent et escalier, même transfo, compresseur, arbre) : seul le toit (brun / ardoise / tuile), les camions et les silos changent. Au zoom du jeu, trois usines voisines se liront comme des clones. Demande : volume ou implantation différents par métier (confection plus basse et plus longue avec sheds, métal avec pont roulant visible dehors, pain avec tour de refroidissement).
2. **Coupe peu lisible à taille jeu (602 px)** : les piles de caisses colorées, le quai, le fourgon et les camions masquent la moitié de la ligne ; à 1× la ligne (pétrin, four, pousse) n'est reconnaissable que sur le fichier HD. À traiter par un quai plus bas ou des piles plus petites devant la ligne.

## Mineurs
Reflets blancs en tirets sur toutes les vitres (lecture de néons, un peu artificiel) ; PV et lanterneaux répétés à l'identique ; 2 camions sur 3 sprites ont un plateau très proche de la façade ; palette cohérente mais peu de salissure (hors pain : farine au sol) ; humains petits (≈ 20 px à 1×).

Preuves : `reaudit_usines_v2/` (ext gris, crops HD des coupes, flux pain).
