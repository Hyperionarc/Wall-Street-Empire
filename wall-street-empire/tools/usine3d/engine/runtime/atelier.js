/*
 * Atelier : le garage façon Need for Speed.
 * On sélectionne une machine, la caméra s'approche, et on change ses PIÈCES. Chaque pièce montre tout de suite
 * son effet (barres avant / après), avec un compromis : plus de puissance = plus d'énergie, de bruit et d'usure.
 * La couleur est gratuite.
 *
 * Partie PURE (aucun navigateur) : catalogue déclaratif + calculs.
 *   FS.Atelier.stats(kind, choix, base?)        performances agrégées d'une machine équipée de `choix`
 *   FS.Atelier.compare(avant, après)            lignes de comparaison (valeurs, delta, mieux/moins bien, barres 0..1)
 *   FS.Atelier.overrides(kind, choix, base)     surcharges de simulation { ct, cv, mtbf, mttr, yield, rebutGain }
 *   FS.Atelier.econ(kind, choix)                écarts économiques par machine face à la série (capex, kW, entretien, dB, rebuts)
 *   FS.Atelier.change(kind, de, vers)           coût d'un changement de pièces (par machine) : achat, reprise, net
 * Partie interface (navigateur) : FS.Atelier.mount(app, G, H), appelée par gestion.js.
 *
 * Tous les chiffres sont des HYPOTHÈSES DE JEU, calibrées pour des compromis lisibles, pas des fiches techniques.
 * Convention : la pièce « de série » (std) est neutre (facteurs 1, écarts 0) : une usine sans pièce choisie se comporte
 * exactement comme avant. Les prix sont ceux de la pièce neuve, par machine.
 */
;(function (root) {
  'use strict'
  const FS = (root.FactorySkill = root.FactorySkill || {})
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v))
  const REPRISE = 0.5 // part du prix d'une pièce reprise quand on la remplace

  /* ------------------------------------------------------------------ catalogue
   * Effets d'une option, tous relatifs à la pièce de série :
   *   cad  facteur du temps de cycle (0,92 = 8 % plus rapide)      mtbf, mttr  facteurs de fiabilité / de réparation
   *   cv   facteur de régularité (variabilité du cycle)            rebut  écart de rebuts (fraction, −0,004 = 0,4 point en moins)
   *   kw   écart de puissance (kW)   db  écart de bruit (dB)   ent  écart d'entretien (€ par mois et par machine)
   * look : options 3D passées à la machine (voir kit.js : armReach, servoSize, cam). */
  const o = (id, nom, desc, cost, fx, look, std) => ({ id, nom, desc, cost, fx: fx || {}, look: look || null, std: !!std })

  const CATALOG = {
    robot: {
      nom: 'Robot / cobot', base: { kw: 4.5, db: 68, ent: 1800, rebut: 0.01, mtbf: 5 * 3600, mttr: 12 * 60 },
      slots: [
        { id: 'bras', nom: 'Bras', options: [
          o('court', 'Court 0,8 m', 'Léger et économe, mais il doit se repositionner plus souvent.', 8000, { cad: 1.05, kw: -0.4, mtbf: 1.06, ent: -50 }, { armReach: 0.8 }),
          o('std', 'Standard 1,2 m', 'Le bras de série : portée suffisante pour un poste.', 12000, {}, { armReach: 1 }, true),
          o('long', 'Long 1,6 m', 'Atteint les deux convoyeurs sans bouger, mais l’inertie use les articulations.', 19000, { cad: 0.94, kw: 0.7, mtbf: 0.92, db: 1, ent: 110 }, { armReach: 1.25 }),
          o('xl', 'XL 2,0 m', 'Portée maximale pour gagner du temps ; chaque geste coûte de l’énergie et du jeu dans les axes.', 31000, { cad: 0.89, kw: 1.6, mtbf: 0.82, mttr: 1.15, db: 2, ent: 260 }, { armReach: 1.5 }),
        ] },
        { id: 'servo', nom: 'Servomoteurs', options: [
          o('eco', 'Économiques', 'Moins chers et plus silencieux, mais plus lents et plus fragiles.', 6000, { cad: 1.08, kw: -0.8, db: -2, mtbf: 0.88, ent: -40 }, { servoSize: 0.85 }),
          o('std', 'De série', 'Servomoteurs polyvalents.', 11000, {}, { servoSize: 1 }, true),
          o('perf', 'Hautes performances', 'Accélèrent fort : la cadence monte, la facture d’énergie et le bruit aussi.', 18000, { cad: 0.9, kw: 1.2, db: 3, mtbf: 0.95, ent: 150 }, { servoSize: 1.2 }),
          o('direct', 'Entraînement direct', 'Sans réducteur : très rapide et précis, mais gourmand et cher à entretenir.', 34000, { cad: 0.85, kw: 2, db: 1, mtbf: 1.1, mttr: 0.9, rebut: -0.002, ent: 220 }, { servoSize: 1.4 }),
        ] },
        { id: 'pince', nom: 'Préhenseur', options: [
          o('ventouse', 'Ventouse à vide', 'Rapide et peu chère, mais une pièce sur 250 tombe en route.', 3500, { cad: 0.97, kw: 0.5, db: 2, rebut: 0.004, ent: 30 }),
          o('std', 'Pince deux doigts', 'La pince de série.', 6000, {}, null, true),
          o('souple', 'Pince souple adaptative', 'Épouse la forme de la pièce : moins de casse, un peu plus lente.', 14000, { cad: 1.03, rebut: -0.004, mtbf: 1.05, ent: 60 }),
          o('multi', 'Multi-outils', 'Change d’outil sans arrêt ; mécanique plus complexe à réparer.', 22000, { cad: 0.92, kw: 0.4, mttr: 1.12, ent: 90 }),
        ] },
        { id: 'camera', nom: 'Caméra de contrôle', options: [
          o('aucune', 'Sans caméra', 'On gagne du temps et de l’argent, mais plus personne ne vérifie la pose.', 0, { cad: 0.97, rebut: 0.006, ent: -30 }, { cam: 0 }),
          o('std', 'Caméra 2D intégrée', 'Vérifie la présence et la position.', 9000, {}, { cam: 0 }, true),
          o('3d', 'Caméra 3D sur potence', 'Voit en relief : les erreurs de pose disparaissent, chaque cycle s’allonge un peu.', 21000, { cad: 1.03, rebut: -0.006, kw: 0.3, ent: 70 }, { cam: 2 }),
        ] },
        { id: 'logiciel', nom: 'Logiciel de pilotage', options: [
          o('base', 'Séquenceur de base', 'Trajectoires simples et rigides : peu de réglages, cycles irréguliers.', 2000, { cad: 1.04, cv: 1.3, ent: -30 }),
          o('std', 'Pilotage standard', 'Le logiciel de série.', 5000, {}, null, true),
          o('trajet', 'Trajectoires optimisées', 'Raccourcit les mouvements et économise de l’énergie.', 12000, { cad: 0.93, kw: -0.4, cv: 0.85, ent: 40 }),
          o('ia', 'Assistant IA de pilotage', 'Apprend de chaque cycle : maintenance prédictive, moins de pannes, mais licence et calcul qui coûtent.', 26000, { cad: 0.92, rebut: -0.003, mtbf: 1.12, mttr: 0.85, cv: 0.8, kw: 0.3, ent: 180 }),
        ] },
      ],
    },

    press: {
      nom: 'Presse à injecter', base: { kw: 28, db: 78, ent: 3200, rebut: 0.02, mtbf: 6 * 3600, mttr: 25 * 60 },
      slots: [
        { id: 'tonnage', nom: 'Tonnage', options: [
          o('t80', '80 t', 'Plus petite et frugale : pour des pièces légères, au prix d’un cycle plus long.', 26000, { cad: 1.1, kw: -7, db: -2, mtbf: 1.06, ent: -140 }),
          o('std', '150 t', 'La presse de série.', 40000, {}, null, true),
          o('t250', '250 t', 'Plus d’empreintes par cycle : plus vite, mais plus d’énergie et un bâti qui travaille.', 62000, { cad: 0.92, kw: 10, db: 3, mtbf: 0.93, mttr: 1.1, ent: 280 }),
        ] },
        { id: 'vis', nom: 'Vis', options: [
          o('recond', 'Reconditionnée', 'Bon marché, mais la plastification est moins homogène et l’usure vient vite.', 4000, { cad: 1.02, rebut: 0.006, mtbf: 0.88, ent: 30 }),
          o('std', 'Universelle', 'La vis de série.', 9000, {}, null, true),
          o('barriere', 'À barrière', 'Mélange mieux la matière : moins de rebuts, un peu plus d’énergie.', 16000, { cad: 0.98, rebut: -0.005, kw: 1.5, ent: 80 }),
          o('haute', 'Haute plastification', 'Fond plus vite pour raccourcir le cycle, au prix d’une vis qui s’use plus vite.', 24000, { cad: 0.93, rebut: -0.002, kw: 3.2, mtbf: 0.92, ent: 170 }),
        ] },
        { id: 'refroid', nom: 'Refroidissement du moule', options: [
          o('simple', 'Simple', 'Moins cher et peu gourmand, mais le refroidissement dicte un cycle long.', 5000, { cad: 1.1, kw: -2, rebut: 0.003, ent: -30 }),
          o('std', 'Circuit d’eau de série', 'Le refroidissement de série.', 10000, {}, null, true),
          o('conforme', 'Canaux conformes', 'Des canaux qui suivent la forme de la pièce : cycle court et moins de déformations.', 26000, { cad: 0.88, rebut: -0.003, kw: 1, ent: 60 }),
          o('groupe', 'Groupe froid dédié', 'Eau très froide en continu : on gagne du temps, on dépense du courant et du bruit.', 19000, { cad: 0.93, kw: 4.5, db: 2, mtbf: 0.97, ent: 140 }),
        ] },
        { id: 'changement', nom: 'Changement de moule', options: [
          o('manuel', 'Manuel', 'Pas cher, mais chaque changement de série immobilise la presse longtemps.', 2500, { cad: 1.05, mttr: 1.15, ent: -20 }),
          o('std', 'Étriers hydrauliques', 'Le serrage de série.', 8000, {}, null, true),
          o('rapide', 'Changement rapide magnétique', 'Le moule change en quelques minutes ; l’aimantation consomme et se contrôle.', 22000, { cad: 0.96, mttr: 0.78, kw: 0.8, ent: 70 }),
        ] },
        { id: 'chauffage', nom: 'Chauffage du fourreau', options: [
          o('basique', 'Colliers basiques', 'Peu chers, mais ils chauffent mal et gaspillent.', 3000, { cad: 1.04, kw: 2.5, rebut: 0.003 }),
          o('std', 'Colliers résistifs', 'Le chauffage de série.', 6000, {}, null, true),
          o('induction', 'Induction', 'Chauffe vite et sans perte : moins d’énergie, mais l’électronique est coûteuse à entretenir.', 17000, { cad: 0.96, kw: -3.5, rebut: -0.002, ent: 90 }),
        ] },
      ],
    },

    mixer: {
      nom: 'Mélangeur / pétrin', base: { kw: 15, db: 74, ent: 1500, rebut: 0.008, mtbf: 20 * 3600, mttr: 20 * 60 },
      slots: [
        { id: 'cuve', nom: 'Cuve', options: [
          o('petite', 'Réduite', 'Moins chère à chauffer et à entretenir, mais plus de fournées pour la même quantité.', 14000, { cad: 1.08, kw: -2, ent: -60 }),
          o('std', 'Standard', 'La cuve de série.', 20000, {}, null, true),
          o('grande', 'Grande cuve', 'Moins de fournées, mais un moteur plus sollicité.', 32000, { cad: 0.92, kw: 3, db: 1, mtbf: 0.95, ent: 130 }),
        ] },
        { id: 'pale', nom: 'Pale', options: [
          o('lente', 'Lente', 'Douce et silencieuse, elle use peu ; le mélange prend plus de temps.', 6000, { cad: 1.06, kw: -1.8, db: -4, mtbf: 1.1, rebut: 0.003 }),
          o('std', 'Universelle', 'La pale de série.', 9000, {}, null, true),
          o('cisaille', 'Haut cisaillement', 'Mélange vite et à fond : moins de rebuts, plus de bruit et de courant.', 18000, { cad: 0.93, rebut: -0.004, kw: 3.2, db: 4, mtbf: 0.93, ent: 140 }),
        ] },
        { id: 'moteur', nom: 'Motorisation', options: [
          o('std', 'Moteur direct', 'La motorisation de série.', 8000, {}, null, true),
          o('variateur', 'Variateur de fréquence', 'Ajuste la vitesse au besoin : économise du courant et régularise le cycle.', 14000, { cad: 0.97, kw: -2.2, cv: 0.9, ent: 50 }),
          o('renforce', 'Moteur renforcé', 'Couple supérieur pour les pâtes lourdes ; il chauffe et se paie en usure.', 16000, { cad: 0.93, kw: 3, db: 2, mtbf: 0.95, ent: 90 }),
        ] },
        { id: 'dosage', nom: 'Dosage', options: [
          o('manuel', 'Manuel', 'Aucun automatisme : économique, mais les erreurs de pesée font des rebuts.', 1500, { cad: 1.05, rebut: 0.005, ent: -20 }),
          o('std', 'Volumétrique', 'Le dosage de série.', 6000, {}, null, true),
          o('gravi', 'Gravimétrique', 'Pèse chaque ingrédient : presque plus de rebuts, un peu plus de temps de pesée.', 15000, { cad: 1.02, rebut: -0.005, ent: 60 }),
        ] },
      ],
    },

    vision: {
      nom: 'Contrôle par caméra', base: { kw: 3, db: 55, ent: 700, rebut: 0.02, mtbf: 20 * 3600, mttr: 15 * 60 },
      slots: [
        { id: 'camera', nom: 'Caméra', options: [
          o('eco', '2 Mpx', 'Suffit pour les défauts visibles, rate les fins : plus de fausses alertes.', 4500, { cad: 0.97, rebut: 0.006, kw: -0.3 }),
          o('std', '5 Mpx', 'La caméra de série.', 9000, {}, null, true),
          o('hd', '12 Mpx', 'Voit les défauts fins et déclenche moins de fausses alertes, mais chaque image est plus longue à traiter.', 17000, { cad: 1.04, rebut: -0.004, kw: 0.4, ent: 50 }),
          o('rapide', 'Rapide (global shutter)', 'Prend l’image au vol : cadence élevée, mais elle consomme et s’entretient.', 15000, { cad: 0.9, rebut: 0.001, kw: 0.6, ent: 60 }),
        ] },
        { id: 'eclairage', nom: 'Éclairage', options: [
          o('std', 'Barre LED', 'L’éclairage de série.', 4000, {}, null, true),
          o('dome', 'Dôme diffus', 'Supprime les reflets : moins de fausses alertes.', 9000, { cad: 1.02, rebut: -0.003, kw: 0.2, ent: 20 }),
          o('strobe', 'Stroboscopique', 'Fige les pièces en mouvement : cadence en hausse, LED qui vieillissent plus vite.', 11000, { cad: 0.95, kw: 0.5, mtbf: 0.95, ent: 60 }),
        ] },
        { id: 'logiciel', nom: 'Logiciel de détection', options: [
          o('regles', 'Règles fixes', 'Rapide et gratuit à entretenir, mais rigide : beaucoup de fausses alertes.', 3000, { cad: 0.97, rebut: 0.005, ent: -30 }),
          o('std', 'Seuils réglables', 'Le logiciel de série.', 6000, {}, null, true),
          o('ia', 'Apprentissage (IA)', 'Apprend ce qu’est un bon produit : très peu de fausses alertes, mais calcul lourd et licence.', 21000, { cad: 1.05, rebut: -0.007, kw: 0.5, ent: 160 }),
        ] },
      ],
    },

    packer: {
      nom: 'Emballeuse', base: { kw: 6, db: 72, ent: 900, rebut: 0.006, mtbf: 4 * 3600, mttr: 12 * 60 },
      slots: [
        { id: 'tete', nom: 'Tête d’emballage', options: [
          o('simple', 'Simple', 'Sobre et robuste, mais lente.', 9000, { cad: 1.08, kw: -0.8, mtbf: 1.05 }),
          o('std', 'Double', 'La tête de série.', 14000, {}, null, true),
          o('quad', 'Quadruple', 'Plusieurs colis à la fois : le débit grimpe, la mécanique chauffe.', 26000, { cad: 0.88, kw: 2.2, db: 3, mtbf: 0.9, mttr: 1.1, ent: 200 }),
        ] },
        { id: 'format', nom: 'Changement de format', options: [
          o('manuel', 'Manuel', 'Aucun automatisme : une série de plus coûte du temps d’arrêt.', 1500, { cad: 1.03, mttr: 1.2, ent: -20 }),
          o('std', 'Réglages guidés', 'Le changement de série.', 5000, {}, null, true),
          o('auto', 'Automatique', 'Les guides se règlent seuls : arrêts très courts, électronique en plus.', 14000, { cad: 0.97, mttr: 0.75, kw: 0.5, ent: 90 }),
        ] },
        { id: 'scelle', nom: 'Fermeture', options: [
          o('colle', 'Colle', 'Économique à l’usage, mais le séchage ralentit un peu et des cartons se rouvrent.', 4000, { cad: 1.03, rebut: 0.003, kw: -0.5 }),
          o('std', 'Adhésif automatique', 'La fermeture de série.', 6500, {}, null, true),
          o('ultrason', 'Ultrasons', 'Scelle sans consommable ni défaut ; consomme et use la sonotrode.', 15000, { cad: 0.95, rebut: -0.003, kw: 1.2, mtbf: 0.95, ent: 80 }),
        ] },
      ],
    },

    tank: {
      nom: 'Cuve de process', base: { kw: 11, db: 62, ent: 1100, rebut: 0.003, mtbf: 30 * 3600, mttr: 40 * 60 },
      slots: [
        { id: 'pompe', nom: 'Pompe', options: [
          o('petite', 'Petite pompe', 'Discrète et frugale, mais le débit limite le cycle.', 4500, { cad: 1.07, kw: -1.2, ent: -30 }),
          o('std', 'De transfert', 'La pompe de série.', 8000, {}, null, true),
          o('variable', 'À vitesse variable', 'Ajuste le débit à la demande : moins de courant et moins d’usure.', 12500, { cad: 0.98, kw: -1.8, mtbf: 1.06, ent: 40 }),
          o('forte', 'Fort débit', 'Vide et remplit vite ; bruyante, elle consomme et s’use.', 14000, { cad: 0.92, kw: 2.5, db: 3, mtbf: 0.94, ent: 90 }),
        ] },
        { id: 'agit', nom: 'Agitateur', options: [
          o('lent', 'Lent', 'Doux pour le produit et durable ; l’homogénéité arrive plus tard.', 5500, { cad: 1.05, kw: -1.5, db: -3, mtbf: 1.08, rebut: 0.002 }),
          o('std', 'À pales', 'L’agitateur de série.', 10000, {}, null, true),
          o('turbine', 'Turbine haut débit', 'Homogénéise en un éclair : cycle court, mais bruit, courant et usure.', 17000, { cad: 0.93, rebut: -0.002, kw: 2.8, db: 4, mtbf: 0.92, ent: 120 }),
        ] },
        { id: 'isolation', nom: 'Isolation', options: [
          o('mince', 'Minimale', 'Peu chère, mais la cuve perd de la chaleur en continu.', 2500, { kw: 3, ent: -20 }),
          o('std', 'Standard', 'L’isolation de série.', 7000, {}, null, true),
          o('double', 'Double enveloppe', 'Garde la température : forte baisse de la facture d’énergie.', 15000, { cad: 0.98, kw: -3.5, ent: 30 }),
        ] },
      ],
    },

    laser: {
      nom: 'Découpe laser', base: { kw: 18, db: 70, ent: 2100, rebut: 0.015, mtbf: 6 * 3600, mttr: 20 * 60 },
      slots: [
        { id: 'source', nom: 'Source laser', options: [
          o('eco', '100 W', 'Moins chère et sobre, mais la découpe est plus lente.', 21000, { cad: 1.12, kw: -5, mtbf: 1.1, ent: -120 }),
          o('std', '150 W', 'La source de série.', 30000, {}, null, true),
          o('fort', '300 W', 'Découpe en un passage, au prix d’une source qui chauffe et d’une facture plus lourde.', 52000, { cad: 0.86, kw: 9, db: 2, mtbf: 0.88, mttr: 1.15, ent: 300 }),
        ] },
        { id: 'tete', nom: 'Tête de coupe', options: [
          o('std', 'Tête unique', 'La tête de série.', 14000, {}, null, true),
          o('double', 'Double tête', 'Deux plis découpés à la fois ; réglage plus délicat.', 28000, { cad: 0.9, kw: 3, mttr: 1.1, rebut: 0.002, ent: 130 }),
          o('galvo', 'Galvanométrique', 'Miroirs ultra rapides et précis : moins de chutes, mécanique fragile.', 36000, { cad: 0.86, kw: 2, rebut: -0.003, mtbf: 0.95, ent: 180 }),
        ] },
        { id: 'aspiration', nom: 'Aspiration', options: [
          o('mini', 'Réduite', 'Silencieuse et sobre, mais la fumée marque les bords.', 3500, { kw: -1.5, db: -3, rebut: 0.004, mtbf: 0.95 }),
          o('std', 'Standard', 'L’aspiration de série.', 7000, {}, null, true),
          o('fort', 'Renforcée', 'Bords propres et optique préservée ; plus de bruit et de courant.', 12000, { rebut: -0.003, kw: 2.5, db: 3, mtbf: 1.08, ent: 60 }),
        ] },
      ],
    },

    tunnel: {
      nom: 'Tunnel de traitement', base: { kw: 55, db: 70, ent: 2800, rebut: 0.005, mtbf: 40 * 3600, mttr: 60 * 60 },
      slots: [
        { id: 'chauffe', nom: 'Chauffe', options: [
          o('std', 'Électrique', 'La chauffe de série.', 24000, {}, null, true),
          o('pac', 'Pompe à chaleur', 'Divise la facture d’énergie, mais coûte cher à l’achat et à l’entretien.', 52000, { cad: 1.02, kw: -18, mtbf: 0.97, ent: 150 }),
          o('boost', 'Surchauffe boostée', 'Traite plus vite ; la résistance travaille à la limite.', 34000, { cad: 0.9, kw: 16, mtbf: 0.9, ent: 190 }),
        ] },
        { id: 'convoyage', nom: 'Tapis', options: [
          o('leger', 'Léger', 'Peu cher et durable, mais plus lent.', 9000, { cad: 1.06, kw: -2, mtbf: 1.04 }),
          o('std', 'Standard', 'Le tapis de série.', 16000, {}, null, true),
          o('rapide', 'Rapide', 'Fait passer plus de pièces ; bruyant et sollicité.', 28000, { cad: 0.93, kw: 3, db: 3, mtbf: 0.94, ent: 120 }),
        ] },
        { id: 'eau', nom: 'Traitement de l’eau', options: [
          o('std', 'Filtration standard', 'Le traitement de série.', 9000, {}, null, true),
          o('recyc', 'Recyclage de l’eau', 'Réutilise l’eau chaude et protège la qualité ; pompes et filtres à entretenir.', 20000, { rebut: -0.002, kw: -4, ent: 110 }),
        ] },
      ],
    },
  }

  /** machine du moteur -> famille du catalogue (null : pas d'atelier, par exemple l'établi manuel) */
  const KIND = {
    cobot: 'robot', robot: 'robot', press: 'press', mixer: 'mixer', vision: 'vision', camera: 'vision', inspection: 'vision', packer: 'packer',
    tank: 'tank', fermenter: 'tank', reactor: 'tank', brewhouse: 'tank', laser: 'laser', cutting: 'laser', marking: 'laser', tunnel: 'tunnel',
  }
  const kindOf = (machine) => KIND[machine] || null

  /** couleurs gratuites (carrosserie et accents) */
  const PALETTE = [
    { id: 'rouge', nom: 'Rouge course', hex: '#c7473a' }, { id: 'blanc', nom: 'Blanc perle', hex: '#f4f2ec' }, { id: 'noir', nom: 'Noir mat', hex: '#2b2d31' },
    { id: 'gris', nom: 'Gris acier', hex: '#8b9196' }, { id: 'bleu', nom: 'Bleu nuit', hex: '#3e6ea6' }, { id: 'jaune', nom: 'Jaune sécurité', hex: '#eab33b' },
    { id: 'orange', nom: 'Orange atelier', hex: '#e2713a' }, { id: 'vert', nom: 'Vert course', hex: '#5c9a63' }, { id: 'violet', nom: 'Violet', hex: '#7a4b6b' },
    { id: 'sarcelle', nom: 'Sarcelle', hex: '#2e7d83' },
  ]

  /* ------------------------------------------------------------------ calculs purs */
  const slotsOf = (kind) => (CATALOG[kind] ? CATALOG[kind].slots : [])
  const stdOf = (slot) => slot.options.find((x) => x.std) || slot.options[0]
  const defaults = (kind) => Object.fromEntries(slotsOf(kind).map((s) => [s.id, stdOf(s).id]))
  /** complète et valide un choix : une pièce inconnue ou absente retombe sur la pièce de série */
  const normalize = (kind, choix) => {
    const out = {}
    for (const s of slotsOf(kind)) { const id = choix && choix[s.id]; out[s.id] = s.options.some((x) => x.id === id) ? id : stdOf(s).id }
    return out
  }
  const isDefault = (kind, choix) => { const c = normalize(kind, choix); return slotsOf(kind).every((s) => c[s.id] === stdOf(s).id) }
  const optOf = (kind, slotId, optId) => { const s = slotsOf(kind).find((x) => x.id === slotId); return s && s.options.find((x) => x.id === optId) }

  /** cumul des effets d'un choix : produits des facteurs, sommes des écarts */
  function fold(kind, choix) {
    const c = normalize(kind, choix), f = { cad: 1, mtbf: 1, mttr: 1, cv: 1, rebut: 0, kw: 0, db: 0, ent: 0, cost: 0, costStd: 0 }
    for (const s of slotsOf(kind)) {
      const op = optOf(kind, s.id, c[s.id]), fx = op.fx
      f.cad *= fx.cad || 1; f.mtbf *= fx.mtbf || 1; f.mttr *= fx.mttr || 1; f.cv *= fx.cv || 1
      f.rebut += fx.rebut || 0; f.kw += fx.kw || 0; f.db += fx.db || 0; f.ent += fx.ent || 0
      f.cost += op.cost; f.costStd += stdOf(s).cost
    }
    return f
  }

  const METRICS = [
    { id: 'cadence', nom: 'Cadence', unit: '%', dir: 1, hint: 'Vitesse de la machine face à la série (100 % = série). Plus haut, c’est plus de pièces par heure.' },
    { id: 'fiabilite', nom: 'Fiabilité', unit: '%', dir: 1, hint: 'Part du temps où la machine fonctionne, selon le temps avant panne et le temps de réparation.' },
    { id: 'qualite', nom: 'Qualité', unit: '%', dir: 1, hint: 'Part de pièces bonnes. Le reste part en rebuts ou en fausses alertes.' },
    { id: 'energie', nom: 'Énergie', unit: 'kW', dir: -1, hint: 'Puissance moyenne appelée par la machine. Elle se paie à chaque heure de marche.' },
    { id: 'bruit', nom: 'Bruit', unit: 'dB', dir: -1, hint: 'Niveau sonore au poste. Au-dessus de 75 dB, absentéisme et protections coûtent sur les salaires.' },
    { id: 'entretien', nom: 'Entretien', unit: '€/mois', dir: -1, hint: 'Contrats, pièces d’usure et licences, par machine et par mois.' },
    { id: 'cout', nom: 'Coût', unit: '€', dir: -1, hint: 'Prix des pièces montées, par machine.' },
  ]
  const availability = (mtbf, mttr) => (mtbf > 0 && mttr >= 0 ? mtbf / (mtbf + mttr) : 1)

  /** valeurs brutes (non normalisées) d'un cumul, pour une station de base `b` */
  function raw(kind, f, base) {
    const K = CATALOG[kind].base, b = base || {}
    const mtbf0 = b.mtbf > 0 ? b.mtbf : K.mtbf, mttr0 = b.mtbf > 0 && b.mttr >= 0 ? b.mttr : K.mttr
    const scrap0 = b.yield != null && b.yield < 1 ? 1 - b.yield : K.rebut
    const mtbf = mtbf0 * f.mtbf, mttr = mttr0 * f.mttr
    return {
      cadence: 100 / f.cad, fiabilite: availability(mtbf, mttr) * 100, qualite: (1 - clamp(scrap0 + f.rebut, 0, 0.5)) * 100,
      energie: K.kw + f.kw, bruit: K.db + f.db, entretien: K.ent + f.ent, cout: f.cost, mtbf, mttr,
    }
  }

  /** étendue de chaque grandeur sur tout le catalogue d'une famille : sert à normaliser les barres (0..1) */
  const rangeCache = {}
  function ranges(kind) {
    if (rangeCache[kind]) return rangeCache[kind]
    const ext = (pick, mul) => slotsOf(kind).reduce((a, s) => {
      const v = s.options.map(pick); const lo = Math.min(...v), hi = Math.max(...v)
      return mul ? { lo: a.lo * lo, hi: a.hi * hi } : { lo: a.lo + lo, hi: a.hi + hi }
    }, mul ? { lo: 1, hi: 1 } : { lo: 0, hi: 0 })
    const cad = ext((x) => x.fx.cad || 1, true), mb = ext((x) => x.fx.mtbf || 1, true), mr = ext((x) => x.fx.mttr || 1, true)
    const rb = ext((x) => x.fx.rebut || 0), kw = ext((x) => x.fx.kw || 0), db = ext((x) => x.fx.db || 0), en = ext((x) => x.fx.ent || 0), co = ext((x) => x.cost || 0)
    const fmin = { cad: cad.lo, mtbf: mb.lo, mttr: mr.hi, rebut: rb.hi, kw: kw.lo, db: db.lo, ent: en.lo, cost: co.lo }
    const fmax = { cad: cad.hi, mtbf: mb.hi, mttr: mr.lo, rebut: rb.lo, kw: kw.hi, db: db.hi, ent: en.hi, cost: co.hi }
    // « min » = pire valeur pour les grandeurs où plus haut est mieux, « max » = meilleure
    const worst = raw(kind, { cad: cad.hi, mtbf: mb.lo, mttr: mr.hi, cv: 1, rebut: rb.hi, kw: 0, db: 0, ent: 0, cost: 0 })
    const best = raw(kind, { cad: cad.lo, mtbf: mb.hi, mttr: mr.lo, cv: 1, rebut: rb.lo, kw: 0, db: 0, ent: 0, cost: 0 })
    const low = raw(kind, { cad: 1, mtbf: 1, mttr: 1, cv: 1, rebut: 0, kw: fmin.kw, db: fmin.db, ent: fmin.ent, cost: fmin.cost })
    const high = raw(kind, { cad: 1, mtbf: 1, mttr: 1, cv: 1, rebut: 0, kw: fmax.kw, db: fmax.db, ent: fmax.ent, cost: fmax.cost })
    const r = {
      cadence: [worst.cadence, best.cadence], fiabilite: [worst.fiabilite, best.fiabilite], qualite: [worst.qualite, best.qualite],
      energie: [low.energie, high.energie], bruit: [low.bruit, high.bruit], entretien: [low.entretien, high.entretien], cout: [low.cout, high.cout],
    }
    return (rangeCache[kind] = r)
  }
  const bar = (kind, id, v) => { const [lo, hi] = ranges(kind)[id]; return hi > lo ? clamp((v - lo) / (hi - lo), 0.04, 1) : 0.5 }

  /**
   * Performances agrégées d'une machine de la famille `kind` équipée de `choix` ({ emplacement: option }).
   * base (facultatif) : paramètres réels de la station avant pièces { ct, cv, mtbf, mttr, yield } ; sinon valeurs types de la famille.
   */
  function stats(kind, choix, base) {
    if (!CATALOG[kind]) throw new Error('atelier : famille inconnue ' + kind)
    const c = normalize(kind, choix), f = fold(kind, c), r = raw(kind, f, base)
    const out = { kind, choix: c, ctK: f.cad, mtbfK: f.mtbf, mttrK: f.mttr, cvK: f.cv, rebut: f.rebut, price: f.cost, dPrice: f.cost - f.costStd, bars: {} }
    for (const m of METRICS) { out[m.id] = r[m.id]; out.bars[m.id] = bar(kind, m.id, r[m.id]) }
    out.mtbf = r.mtbf; out.mttr = r.mttr
    if (base && base.ct) out.ct = base.ct * f.cad
    return out
  }

  /** comparaison avant / après (deux sorties de `stats`) : une ligne par barre de performance */
  function compare(avant, apres) {
    return METRICS.map((m) => {
      const a = avant[m.id], b = apres[m.id], d = b - a, eps = Math.max(1e-9, Math.abs(a) * 1e-4)
      return { id: m.id, nom: m.nom, unit: m.unit, dir: m.dir, before: a, after: b, delta: d, pct: a ? d / a : 0, better: Math.abs(d) <= eps ? null : d * m.dir > 0, barBefore: avant.bars[m.id], barAfter: apres.bars[m.id] }
    })
  }
  const compareChoix = (kind, a, b, base) => compare(stats(kind, a, base), stats(kind, b, base))

  /**
   * Surcharges de simulation pour une station : base = { ct, cv, mtbf, mttr, yield } avant pièces.
   * Utilisables telles quelles par FS.forecast (clés ct, cv, mtbf, mttr, yield).
   * rebutGain : amélioration de rendement qui dépasse 100 % (la simulation ne peut pas l'exprimer : l'économie la compte en matière économisée).
   */
  function overrides(kind, choix, base) {
    const f = fold(kind, choix), b = Object.assign({ ct: 1, cv: 0.1, mtbf: 0, mttr: 0, yield: 1 }, base)
    const y = b.yield - f.rebut
    return {
      ct: b.ct * f.cad, cv: b.cv * f.cv,
      mtbf: b.mtbf > 0 ? b.mtbf * f.mtbf : b.mtbf, mttr: b.mtbf > 0 ? b.mttr * f.mttr : b.mttr,
      yield: clamp(y, 0.5, 1), rebutGain: Math.max(0, y - 1),
    }
  }

  /** écarts économiques d'un choix face à la série, par machine */
  function econ(kind, choix) {
    const f = fold(kind, choix)
    return { dcapex: f.cost - f.costStd, dkw: f.kw, dent: f.ent, ddb: f.db, drebut: f.rebut }
  }

  /** changer de pièces (par machine) : on paie les pièces neuves, on reprend 50 % des anciennes */
  function change(kind, de, vers) {
    const a = normalize(kind, de), b = normalize(kind, vers)
    let pay = 0, back = 0; const lines = []
    for (const s of slotsOf(kind)) {
      if (a[s.id] === b[s.id]) continue
      const oa = optOf(kind, s.id, a[s.id]), ob = optOf(kind, s.id, b[s.id])
      pay += ob.cost; back += oa.cost * REPRISE; lines.push(`${s.nom} : ${ob.nom}`)
    }
    return { pay, resale: back, net: pay - back, lines, changed: lines.length }
  }

  /** options 3D d'un choix (fusion des `look` des pièces) */
  function look(kind, choix) {
    const c = normalize(kind, choix), out = {}
    for (const s of slotsOf(kind)) { const op = optOf(kind, s.id, c[s.id]); if (op.look) Object.assign(out, op.look) }
    return out
  }

  const nfr = (v, d = 1) => (Math.round(Math.abs(v) * Math.pow(10, d)) / Math.pow(10, d)).toFixed(d).replace('.', ',')
  /** effets d'une option, en étiquettes lisibles : [{ t: 'cadence +6 %', better: true|false }] */
  function tags(op) {
    const fx = op.fx, t = [], pc = (k) => Math.round((k - 1) * 100)
    const add = (txt, better) => t.push({ t: txt, better })
    if (fx.cad) add(`cadence ${pc(1 / fx.cad) >= 0 ? '+' : '−'}${Math.abs(pc(1 / fx.cad))} %`, fx.cad < 1)
    if (fx.mtbf) add(`durée avant panne ${pc(fx.mtbf) >= 0 ? '+' : '−'}${Math.abs(pc(fx.mtbf))} %`, fx.mtbf > 1)
    if (fx.mttr) add(`réparation ${pc(fx.mttr) >= 0 ? '+' : '−'}${Math.abs(pc(fx.mttr))} %`, fx.mttr < 1)
    if (fx.cv) add(`régularité ${pc(fx.cv) <= 0 ? '+' : '−'}${Math.abs(pc(fx.cv))} %`, fx.cv < 1)
    if (fx.rebut) add(`rebuts ${fx.rebut > 0 ? '+' : '−'}${nfr(fx.rebut * 100, 1)} pt`, fx.rebut < 0)
    if (fx.kw) add(`énergie ${fx.kw > 0 ? '+' : '−'}${nfr(fx.kw, 1)} kW`, fx.kw < 0)
    if (fx.db) add(`bruit ${fx.db > 0 ? '+' : '−'}${nfr(fx.db, 0)} dB`, fx.db < 0)
    if (fx.ent) add(`entretien ${fx.ent > 0 ? '+' : '−'}${nfr(fx.ent, 0)} €/mois`, fx.ent < 0)
    return t
  }

  FS.Atelier = { CATALOG, PALETTE, METRICS, REPRISE, kindOf, slots: slotsOf, defaults, normalize, isDefault, option: optOf, stats, compare, compareChoix, overrides, econ, change, look, tags, ranges, fmt: { nfr } }

  if (typeof document === 'undefined') return

  /* ===================================================================== interface */
  const T = root.THREE
  const nf = new Intl.NumberFormat('fr-FR', { maximumFractionDigits: 0 })
  const esc = (s) => String(s == null ? '' : s).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c])
  const eur = (v) => (v < 0 ? '−' : '') + nf.format(Math.abs(Math.round(v))) + ' €'
  const sg = (v) => (v < 0 ? '−' : '+')
  const dec = (v, d = 1) => v.toFixed(d).replace('.', ',')

  /** valeur lisible d'une ligne de comparaison */
  const show = {
    cadence: (v) => dec(v, 0) + ' %', fiabilite: (v) => dec(v, 1) + ' %', qualite: (v) => dec(v, 1) + ' %', energie: (v) => dec(v, 1) + ' kW',
    bruit: (v) => dec(v, 0) + ' dB', entretien: (v) => nf.format(Math.round(v)) + ' €/mois', cout: (v) => nf.format(Math.round(v)) + ' €',
  }
  const showDelta = {
    cadence: (d) => sg(d) + dec(Math.abs(d), 0) + ' %', fiabilite: (d) => sg(d) + dec(Math.abs(d), 1) + ' pt', qualite: (d) => sg(d) + dec(Math.abs(d), 1) + ' pt',
    energie: (d) => sg(d) + dec(Math.abs(d), 1) + ' kW', bruit: (d) => sg(d) + dec(Math.abs(d), 0) + ' dB', entretien: (d) => sg(d) + nf.format(Math.abs(Math.round(d))) + ' €', cout: (d) => sg(d) + nf.format(Math.abs(Math.round(d))) + ' €',
  }

  /**
   * H (fournis par gestion.js) : { cfgNow, refresh, commit, rebuild(id, pop), applyLive, baseOf(id, robot), nMachines(id), co, Carnet, evalCfg }
   */
  FS.Atelier.mount = function mount(app, G, H) {
    const { plan, world } = app
    G.cfg.parts = G.cfg.parts || {}
    G.cfg.look = G.cfg.look || {}
    const look0 = {} // `look` d'origine de chaque station (avant atelier)
    const state = { id: null, kind: null, draft: null, hover: null, dirty3d: false, saved: null, fcTok: 0 }

    const card = document.createElement('div')
    card.className = 'fs-card at-card at-hidden'
    card.innerHTML = `<div class="at-top"><div><div class="fs-lab">Atelier · réglage des pièces</div><h3 class="at-title"></h3><div class="at-sub"></div></div><button class="at-x" data-at="close" title="Fermer l’atelier et revenir à la vue d’ensemble">fermer</button></div>
      <div class="at-bars">${METRICS.map((m) => `<div class="at-row" data-m="${m.id}" title="${esc(m.hint)}"><span class="at-n">${m.nom}</span><div class="at-track"><i class="at-fill"></i><i class="at-dl"></i><u class="at-tick"></u></div><b class="at-v"></b><em class="at-d"></em></div>`).join('')}</div>
      <div class="at-mid"><div class="at-slots"></div>
      <div class="at-info"></div>
      <div class="at-colors"><div class="at-cl"><span class="fs-lab">Couleurs · gratuites</span></div><div class="at-sw" data-k="color"></div><div class="at-sw" data-k="accent"></div></div></div>
      <div class="at-foot"><div class="at-cost"></div><div class="at-fc"></div><div class="at-btns"><button class="fs-btn" data-at="reset">Annuler</button><button class="fs-btn at-ok" data-at="ok">Valider</button></div></div>`
    document.body.appendChild(card)
    const q = (s) => card.querySelector(s)
    const rows = Object.fromEntries(METRICS.map((m) => [m.id, card.querySelector(`[data-m="${m.id}"]`)]))

    /* ---- contexte de la station sélectionnée */
    const kindFor = (id) => { const d = plan.byId[id]; return G.cfg.robot[id] ? 'robot' : kindOf(d.baseMachine || d.machine) }
    const installed = () => normalize(state.kind, G.cfg.parts[state.id])
    const baseP = () => H.baseOf(state.id, !!G.cfg.robot[state.id])
    const shown = () => (state.hover ? Object.assign({}, state.draft, { [state.hover.slot]: state.hover.opt }) : state.draft)

    /* ---- 3D : pièces visibles et couleurs */
    function applyLook(id, choix, pop) {
      const d = plan.byId[id], kind = kindFor(id)
      if (!(id in look0)) look0[id] = d.look
      d.look = Object.assign({}, look0[id] || {}, kind ? look(kind, choix) : {})
      H.rebuild(id, !!pop)
    }
    const paintColors = () => {
      const lk = G.cfg.look[state.id] || {}, d = plan.byId[state.id]
      for (const k of ['color', 'accent']) {
        const cur = lk[k]
        q(`.at-sw[data-k="${k}"]`).innerHTML = `<span class="at-swl">${k === 'color' ? 'Carrosserie' : 'Accent'}</span>` +
          `<button class="at-s at-orig${!cur ? ' on' : ''}" data-k="${k}" data-c="" title="Couleur d’origine"></button>` +
          PALETTE.map((p) => `<button class="at-s${cur === p.hex ? ' on' : ''}" data-k="${k}" data-c="${p.hex}" title="${esc(p.nom)}" style="background:${p.hex}"></button>`).join('')
      }
      void d
    }

    /* ---- caméra : on s'approche de la machine, en la décalant vers la zone libre entre les deux panneaux */
    function focusCam(id) {
      const S = world.st[id], m = S && S.machines[0]
      if (!m || !app.controls) return
      const cam = app.look.camera, ctl = app.controls
      if (!state.saved) {
        const off = cam.position.clone().sub(ctl.target), dist = off.length()
        state.saved = { az: Math.atan2(off.x, off.z), el: Math.asin(off.y / dist), dist, target: ctl.target.clone() }
      }
      const pos = new T.Vector3(); m.g.getWorldPosition(pos)
      const box = new T.Box3().setFromObject(m.g), size = box.getSize(new T.Vector3())
      const half = Math.max(size.x, size.z, size.y * 1.1) / 2
      const off = cam.position.clone().sub(ctl.target)
      const az = Math.atan2(off.x, off.z), el = 0.5
      const dist = clamp((half * 2.8) / Math.tan((cam.fov * Math.PI) / 360) + 4, 15, 30)
      // décalage latéral : la machine apparaît au milieu de la zone libre (entre le panneau de gestion et l'atelier)
      const vw = innerWidth, gest = document.querySelector('.fs-gest'), l = gest && gest.offsetParent !== null ? gest.getBoundingClientRect().right : 0
      const r = vw - 372 - card.offsetWidth // bord gauche de la carte de l'atelier (voir atelier.css)
      const ndc = (((l + Math.min(r, vw)) / 2) / vw) * 2 - 1
      const halfW = Math.tan((cam.fov * Math.PI) / 360) * dist * (vw / innerHeight)
      const right = new T.Vector3(Math.cos(az), 0, -Math.sin(az))
      const target = new T.Vector3(pos.x, 0.9, pos.z).add(right.multiplyScalar(-ndc * halfW))
      app.camTo({ az, el, dist, target }, 1.1)
    }
    const unfocusCam = () => { if (state.saved && app.camTo) app.camTo(state.saved, 1.1); state.saved = null }

    /* ---- rendu */
    function paintSlots() {
      const kind = state.kind, inst = installed(), n = H.nMachines(state.id)
      q('.at-slots').innerHTML = slotsOf(kind).map((s) => `<div class="at-slot"><div class="at-sn">${s.nom}</div><div class="at-opts">${s.options.map((op) => {
        const on = state.draft[s.id] === op.id, is = inst[s.id] === op.id
        return `<button class="at-o${on ? ' on' : ''}${is ? ' is' : ''}" data-s="${s.id}" data-o="${op.id}"><span>${esc(op.nom)}</span><small>${nf.format(op.cost)} €</small></button>`
      }).join('')}</div></div>`).join('')
      void n
    }
    function paintInfo() {
      const hv = state.hover, sid = hv ? hv.slot : null, oid = hv ? hv.opt : null
      let slot = hv ? slotsOf(state.kind).find((s) => s.id === sid) : null, op = hv ? optOf(state.kind, sid, oid) : null
      if (!op) { // sinon : la dernière pièce modifiée, ou l'invitation
        const ch = slotsOf(state.kind).find((s) => state.draft[s.id] !== installed()[s.id])
        if (ch) { slot = ch; op = optOf(state.kind, ch.id, state.draft[ch.id]) }
      }
      if (!op) { q('.at-info').innerHTML = '<span class="at-hint">Survolez une pièce pour voir son effet ; cliquez pour la monter. Chaque gain se paie ailleurs.</span>'; return }
      q('.at-info').innerHTML = `<b>${esc(slot.nom)} · ${esc(op.nom)}</b> <span class="at-price">${nf.format(op.cost)} €</span><p>${esc(op.desc)}</p><div class="at-tags">${tags(op).map((t) => `<i class="${t.better ? 'g' : 'b'}">${esc(t.t)}</i>`).join('') || '<i>référence de série</i>'}</div>`
    }
    function paintBars() {
      const base = baseP(), a = stats(state.kind, installed(), base), b = stats(state.kind, shown(), base)
      for (const r of compare(a, b)) {
        const el = rows[r.id], lo = Math.min(r.barBefore, r.barAfter), hi = Math.max(r.barBefore, r.barAfter)
        el.querySelector('.at-fill').style.width = lo * 100 + '%'
        const dl = el.querySelector('.at-dl')
        dl.style.left = lo * 100 + '%'; dl.style.width = (hi - lo) * 100 + '%'
        dl.className = 'at-dl' + (r.better === true ? ' g' : r.better === false ? ' b' : '')
        el.querySelector('.at-tick').style.left = r.barBefore * 100 + '%'
        el.querySelector('.at-v').textContent = show[r.id](r.after)
        const d = el.querySelector('.at-d')
        d.textContent = r.better === null ? '' : showDelta[r.id](r.delta)
        d.className = 'at-d' + (r.better === true ? ' g' : r.better === false ? ' b' : '')
      }
      q('.at-sub').textContent = `${CATALOG[state.kind].nom} · ${H.nMachines(state.id)} machine${H.nMachines(state.id) > 1 ? 's' : ''} · MTBF ${dec(b.mtbf / 3600, 1)} h · cycle ${dec(b.ct || 0, 1)} s`
    }
    function paintFoot() {
      const inst = installed(), ch = change(state.kind, inst, state.draft), n = H.nMachines(state.id), net = ch.net * n, cash = H.co.cash
      q('.at-cost').innerHTML = ch.changed
        ? `<div><span>Pièces ${n > 1 ? `(${n} machines)` : ''}</span><b>${eur(ch.pay * n)}</b></div><div><span>Reprise des anciennes (50 %)</span><b>${eur(-ch.resale * n)}</b></div><div class="at-net"><span>À payer</span><b class="${net > cash ? 'b' : ''}">${eur(net)}</b></div>${net > cash ? '<small class="b">Trésorerie insuffisante : ce montage vous mettrait à découvert.</small>' : ''}`
        : '<div class="at-hint">Aucun changement. La couleur, elle, est déjà appliquée et gratuite.</div>'
      const ok = q('[data-at="ok"]'), rs = q('[data-at="reset"]')
      ok.disabled = !ch.changed; rs.disabled = !ch.changed
      ok.textContent = ch.changed ? `Valider · ${net >= 0 ? '−' : '+'}${nf.format(Math.abs(Math.round(net)))} €` : 'Valider'
    }
    let fcTimer = null
    function paintForecast() {
      clearTimeout(fcTimer)
      const el = q('.at-fc'), inst = installed(), ch = change(state.kind, inst, state.draft)
      if (!ch.changed) { el.innerHTML = ''; return }
      el.innerHTML = '<span class="at-hint">Simulation de l’usine entière…</span>'
      const tok = ++state.fcTok
      fcTimer = setTimeout(() => {
        if (tok !== state.fcTok || !G.last) return
        const cfg = Object.assign({}, H.cfgNow(), { parts: Object.assign({}, G.cfg.parts, { [state.id]: state.draft }) })
        const r = H.evalCfg(cfg), b = G.last, dq = r.res.perDay - b.res.perDay, dm = (r.eco.margin - b.eco.margin) * 22
        const net = ch.net * H.nMachines(state.id), flat = Math.abs(dq) < b.res.perDay * 0.005
        const pay = net > 0 ? (dm > 0 ? `retour en ${dec(net / dm, 1)} mois` : 'ne se rembourse pas') : 'gain immédiat'
        el.innerHTML = `<div class="at-lab">Effet sur l’usine (simulation)</div><div><b class="${flat ? '' : dq > 0 ? 'g' : 'b'}">${flat ? '≈ 0' : sg(dq) + nf.format(Math.abs(Math.round(dq)))}</b> ${esc(app.spec.product.unit)}/jour · <b class="${dm >= 0 ? 'g' : 'b'}">${sg(dm)}${nf.format(Math.abs(Math.round(dm)))} €</b>/mois · ${pay}</div><small>goulot : ${esc(plan.byId[r.res.bottleneck].name)}</small>`
      }, 220)
    }
    function paintAll() { paintBars(); paintSlots(); paintInfo(); paintFoot(); paintForecast() }

    /* ---- actions */
    function setDraft(slot, opt) {
      state.draft = Object.assign({}, state.draft, { [slot]: opt })
      state.hover = null
      applyLook(state.id, state.draft); state.dirty3d = true
      paintAll()
    }
    function valider() {
      const id = state.id, kind = state.kind, inst = installed(), ch = change(kind, inst, state.draft)
      if (!ch.changed) return
      const n = H.nMachines(id), net = ch.net * n, d = plan.byId[id]
      H.Carnet.mouvement(H.co, `Atelier, ${d.name} (${ch.lines.join(' ; ')})`, -net)
      if (isDefault(kind, state.draft)) delete G.cfg.parts[id]; else G.cfg.parts[id] = Object.assign({}, state.draft)
      state.dirty3d = false
      H.applyLive(id); app.setCT(id, app.nom[id])
      applyLook(id, state.draft)
      H.commit(); H.refresh()
      card.classList.remove('at-flash'); void card.offsetWidth; card.classList.add('at-flash')
      paintAll()
    }
    function annuler() { state.draft = installed(); state.hover = null; if (state.dirty3d) { applyLook(state.id, state.draft); state.dirty3d = false } paintAll() }
    function setColor(k, c) {
      const id = state.id, d = plan.byId[id], lk = (G.cfg.look[id] = G.cfg.look[id] || {})
      if (c) { lk[k] = c; d[k] = c } else { delete lk[k]; d[k] = k === 'accent' ? (d.accent0 || d.accent) : undefined }
      if (!Object.keys(lk).length) delete G.cfg.look[id]
      applyLook(id, state.draft)
      paintColors()
    }
    card.addEventListener('click', (e) => {
      const a = e.target.closest('[data-at]'), op = e.target.closest('.at-o'), sw = e.target.closest('.at-s')
      if (op) return setDraft(op.dataset.s, op.dataset.o)
      if (sw) return setColor(sw.dataset.k, sw.dataset.c)
      if (!a) return
      if (a.dataset.at === 'ok') valider()
      else if (a.dataset.at === 'reset') annuler()
      else if (a.dataset.at === 'close') app.select(null) // déselectionne
    })
    card.addEventListener('mouseover', (e) => {
      const op = e.target.closest('.at-o'), h = op ? { slot: op.dataset.s, opt: op.dataset.o } : null
      if ((h && state.hover && h.slot === state.hover.slot && h.opt === state.hover.opt) || (!h && !state.hover)) return
      state.hover = h; paintBars(); paintInfo()
    })
    card.addEventListener('mouseleave', () => { if (state.hover) { state.hover = null; paintBars(); paintInfo() } })

    /* ---- suivi de la sélection (la sélection vit dans app.js) */
    function open(id) {
      const kind = kindFor(id)
      state.id = id; state.kind = kind; state.hover = null
      if (!kind) { // poste manuel : pas d'atelier, on le dit
        state.kind = null; card.classList.remove('at-hidden'); document.body.classList.add('at-open')
        card.classList.add('at-manual')
        q('.at-title').textContent = plan.byId[id].name
        q('.at-sub').textContent = 'Poste manuel'
        q('.at-info').innerHTML = '<span class="at-hint">Un poste manuel n’a pas de pièces à régler. Robotisez-le avec le bouton « Robotiser le poste » de l’inspecteur : la cellule robotisée a ensuite son atelier.</span>'
        return
      }
      card.classList.remove('at-manual')
      state.draft = installed()
      q('.at-title').textContent = plan.byId[id].name
      const d = plan.byId[id]; if (!d.accent0) d.accent0 = d.accent
      card.classList.remove('at-hidden'); document.body.classList.add('at-open')
      paintColors(); paintAll()
    }
    function close(prev) {
      if (prev != null && state.kind && state.dirty3d) { applyLook(prev, normalize(state.kind, G.cfg.parts[prev])); state.dirty3d = false }
      card.classList.add('at-hidden'); document.body.classList.remove('at-open')
      state.id = null; state.kind = null; state.hover = null
    }
    let lastSel = null, lastSig = ''
    function watch() {
      requestAnimationFrame(watch)
      if (app.sel !== lastSel) {
        const prev = lastSel; lastSel = app.sel
        if (prev) close(prev)
        if (lastSel) { open(lastSel); setTimeout(() => lastSel && focusCam(lastSel), 60) } else unfocusCam()
        lastSig = ''
      }
      if (state.kind && state.id) { // le nombre de machines ou la trésorerie ont pu changer
        const sig = H.nMachines(state.id) + '|' + (H.co.cash > 0) + '|' + Math.round(H.co.cash / 1000)
        if (sig !== lastSig) { lastSig = sig; paintBars(); paintFoot() }
      }
    }
    requestAnimationFrame(watch)

    return {
      state,
      /** la station change de nature (retour au manuel ou robotisation) : on oublie pièces visibles et couleurs */
      reset(id) {
        const d = plan.byId[id]
        if (id in look0) { d.look = look0[id]; delete look0[id] }
        delete G.cfg.look[id]; d.color = undefined; d.accent = d.accent0 || d.accent
        if (state.id === id) open(id)
      },
      /** rend l'état d'atelier à une usine rechargée (couleurs et pièces enregistrées dans G.cfg) */
      restore() {
        for (const id in G.cfg.look) Object.assign(plan.byId[id], G.cfg.look[id])
        for (const id in G.cfg.parts) applyLook(id, G.cfg.parts[id])
      },
    }
  }
})(typeof globalThis !== 'undefined' ? globalThis : window)
