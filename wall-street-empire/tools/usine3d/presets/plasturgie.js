// Organisation « plasturgie » : boîtiers et pièces techniques en plastique injecté (coques, capots, bacs, carters).
// Scénario : usine d’environ 50 000 pièces par jour à pleine capacité face à un carnet moyen de 41 500 pièces par jour (≈ 85 % d’utilisation
// moyenne), qui varie avec les saisons (creux d'été, reprise de septembre à novembre) et les aléas. Le goulot naturel est le parc de presses à injecter.
//
// JETON = UNE SÉRIE DE 12 COUPS D'INJECTION = 48 PIÈCES (moule à 4 empreintes) = un carton de la mise en carton. Pièce type : boîtier de 120 g en
// polypropylène chargé. Un coup pèse donc 4 x 120 g = 480 g, plus ≈ 8 % de canaux et de purges (en partie rebroyés) : 0,52 kg de granulés par coup,
// soit ≈ 6,2 kg par jeton. Ce jeton agrège 12 coups (l'ancienne version comptait un coup par jeton : 10 fois plus d'événements simulés, 1,1 s par
// prévision de 4 jours au lieu d'une centaine de ms) : le nombre de machines, les débits horaires et les disponibilités ne changent pas ; seuls les
// temps de cycle par jeton sont multipliés par 12 et les tampons (comptés en jetons) ramenés à 4-8 au lieu de 10-20, soit encore 4 à 5 fois plus
// de pièces en attente qu'avant. Mesures : sortie moyenne sur 12 graines 49 170 pièces/jour (ancienne version : 49 180), utilisation des presses 88 %.
// CONVERSION DES DÉBITS (kg/h -> temps de cycle par jeton) :   ct = 6,2 kg / (débit en kg/h / 3 600)   en secondes, arrondi.
//   - extrudeur-granulateur de 300 kg/h : 6,2 / (300 / 3 600) ≈ 72 s par jeton (6 s par coup), soit 2 lignes pour ≈ 5,7 t de granulés par jour ;
//   - mélangeur à dosage gravimétrique de 600 kg/h : 6,2 / (600 / 3 600) ≈ 36 s par jeton (3 s par coup) ;
//   - cuve de naphta : 18 kg de naphta engagés par jeton (3 kg par kg de granulés : conversion simplifiée 1/3 pour le TEMPS de passage du réacteur,
//     à 2 t/h par cuve) : 18 / (2 000 / 3 600) ≈ 32 s. La consommation facturée de naphta n'en dépend pas : elle vient du bloc `appro` ci-dessous
//     (1,15 kg de naphta par kg de granulés).
// Cycle d'injection : 20 s (petite pièce mince) à 60 s (pièce épaisse refroidie lentement) par coup ; mélange de références de l'atelier : 32 s en
// moyenne, soit 12 x 32 = 384 s par jeton. Dispersion cv 0,18 (0,15 par coup auparavant) : les 12 coups d'une série partagent le même moule, la même
// matière et le même refroidissement, donc leurs durées sont corrélées et se compensent mal ; d'une série à l'autre l'écart reste fort.
// Autres postes à la même échelle (x 12) : dépose et ébavurage 22 s par coup (5,5 s par pièce) = 264 s ; contrôle caméra 9 s par coup = 108 s ;
// mise en carton 6 s par coup = 72 s (un carton de 48 pièces par jeton).
// Pannes et changements de moule : le moteur n'a pas de temps de changement de série ; on les range dans la disponibilité des presses
// (mtbf = 3 h de marche entre deux arrêts, mttr = 18 min d'arrêt moyen : une panne courte de 10 min toutes les 3 h et un changement de moule
// de 30 min environ toutes les 8 h) : disponibilité ≈ 91 %. Un changement rapide de moule (atelier) fera baisser le mttr.
// Rebuts : 3 % de jetons écartés au contrôle par caméra (bavures, retassures, pièces incomplètes, défauts d'aspect) : on écarte la série entière,
// par simplification (en vrai, seules les mauvaises pièces sont retirées).
//
// CHAMPS DÉCLARATIFS pour l'interface (non lus par le simulateur de flux) :
//   - `appro` : à passer à FS.Appro.creer(spec.appro, { seed, startMonth }) : naphta (matière) -> granulés (intermédiaire, fabriqués sur place) -> pièce
//     (produit fini). Pièce de 120 g + 8 % de canaux, 3 % de rebut : 0,12 x 1,08 / 0,97 ≈ 0,134 kg de granulés par pièce LIVRÉE ; 1,15 kg de naphta par kg
//     de granulés (pertes de procédé). Échelle : carnet moyen 41 500 pièces/jour = 5 561 kg de granulés et ≈ 6 395 kg de naphta par jour. Besoins
//     du jour à fournir : { prod: { resine: kg à granuler, piece: pièces bonnes } }. Fournisseurs, prix et saisons viennent de FS.Appro.PRESETS.
//   - `bureau` : à passer à FS.Bureau.creer(spec.bureau, { seed }) pour l'équipe ; FS.Bureau.creer n'instancie PAS `moules` : ce sont des spécifications
//     au format de FS.Bureau.concevoir (+ `etat: 'stock'` : déjà livrés, essais faits) que l'interface doit créer puis passer à l'état 'stock'.
FactorySkill.define({
  id: 'plasturgie',
  prompt: 'une usine de plastiques et composants, dérivée du pétrole, qui fabrique pièces plastiques, emballages, jouets et cartes électroniques pour un carnet de commandes d’environ 41 500 pièces par jour',
  title: 'Plastiques et composants',
  product: { name: 'série de 12 coups (48 pièces)', unit: 'pièces', perToken: 48 },
  demand: { perDay: 41500, season: [0.98, 1, 1.03, 1.02, 1.02, 1, 0.92, 0.85, 1.04, 1.06, 1.05, 0.98] },
  calendar: { shifts: 2, hoursPerShift: 8, startHour: 6 },
  sizing: { targetUtil: 0.85 },
  release: 'capacity',
  seed: 31,
  // économie (hypothèses du jeu) : prix de vente d'une pièce, matière par pièce (0,134 kg de granulés à ≈ 1,3 €/kg = 0,17 €, plus colorant, charges et
  // additifs ≈ 0,09 €), salaire chargé par personne et par jour, frais fixes par jour (énergie des presses, loyer, administration, bureau d'études,
  // entretien des moules)
  eco: { price: 0.62, material: 0.26, wage: 130, fixed: 7000 },
  stations: [
    { id: 'naphta', servers: 2, name: 'Cuve de naphta et réacteur', machine: 'tank', ct: 32, cv: 0.03, buffer: 5, mtbf: 60 * 3600, mttr: 90 * 60, stage: 'naphta', input: 'naphta', radius: 1.4, height: 4.0, note: 'Stocke le naphta (le pétrole léger) et le transforme en résine de polypropylène : deux cuves qui alimentent toute l’usine.' },
    { id: 'melange', servers: 1, name: 'Mélangeur (additifs, colorants)', machine: 'mixer', variant: 'planetary', ct: 36, cv: 0.05, buffer: 6, mtbf: 24 * 3600, mttr: 30 * 60, stage: 'resine', note: 'Ajoute à la résine le colorant, les charges et les additifs (anti-UV, anti-choc) avec un dosage au gramme près ; 600 kg/h.' },
    { id: 'extru', servers: 2, name: 'Extrudeur et granulateur', machine: 'rollers', variant: 'calender', ct: 72, cv: 0.06, buffer: 8, mtbf: 16 * 3600, mttr: 60 * 60, stage: 'granules', length: 5, note: 'Fond la résine dans une vis chauffée, la tire en jonc, la refroidit et la coupe en granulés : deux lignes de 300 kg/h.' },
    { id: 'press', servers: 8, name: 'Presses à injecter', machine: 'press', ct: 384, cv: 0.18, buffer: 5, mtbf: 3 * 3600, mttr: 18 * 60, stage: 'moulees', note: 'Injecte le plastique fondu dans un moule à 4 empreintes : un coup de 20 à 60 s selon la pièce, plus un arrêt pour changer de moule à chaque série ; c’est le goulot de l’usine.' },
    { id: 'depose', servers: 7, name: 'Dépose et ébavurage', machine: 'bench', ct: 264, cv: 0.18, buffer: 4, stage: 'ebavurees', operators: 1, note: 'Sort les pièces du moule, coupe les carottes et retire les bavures au cutter : à la main au départ, à robotiser avec une cellule collaborative.' },
    { id: 'qc', servers: 3, name: 'Contrôle par caméra', machine: 'vision', ct: 108, cv: 0.05, buffer: 4, mtbf: 20 * 3600, mttr: 15 * 60, yield: 0.97, stage: 'controlees', note: 'Une caméra vérifie cotes, aspect et remplissage de chaque coup et écarte les 3 % de pièces défectueuses.' },
    { id: 'pack', servers: 2, name: 'Mise en carton', machine: 'packer', ct: 72, cv: 0.08, buffer: 5, mtbf: 4 * 3600, mttr: 10 * 60, stage: 'cartons', note: 'Empile les pièces contrôlées dans des cartons de 48, les ferme et les étiquette avant l’expédition.' },
  ],
  stages: {
    naphta: { shape: 'puck', color: '#c58a2e' },
    resine: { shape: 'bag', color: '#d9d3bd' },
    granules: { shape: 'bag', color: '#f2efe6' },
    moulees: { shape: 'tote', color: '#2f6fd6' },
    ebavurees: { shape: 'tote', color: '#6aa6ee' },
    controlees: { shape: 'tote', color: '#39b36b' },
    cartons: { shape: 'box', color: '#c49a63' },
  },
  // approvisionnement (voir en tête de fichier) : conforme à FS.Appro.creer(spec.appro). cj = consommation visée en kg/jour pour le carnet moyen ;
  // fournisseurs (contrat, spot, import +35 %), saisons et aléas de marché viennent de FS.Appro.PRESETS ; stocks en kg
  appro: {
    articles: [
      { preset: 'petrole', cj: 6395, stock: { niveau: 76740, politique: 'urgence' } }, // naphta : 12 jours de stock au départ, max 25 j, sécurité 3 j (réglages du préréglage)
      { preset: 'resine', cj: 5561, stock: { niveau: 44488, politique: 'urgence' } }, // granulés : 8 jours au départ, max 20 j, sécurité 3 j
    ],
    recettes: {
      resine: { nom: 'Granulés (cuve et granuleuse)', in: { naphta: 1.15 } }, // kg de naphta par kg de granulés
      piece: { nom: 'Boîtier injecté (120 g)', final: true, in: { resine: 0.134 } }, // 0,12 x 1,08 de canaux / 0,97 de rendement contrôle
    },
  },
  // bureau d'études : équipe de départ et références déjà livrées (3 moules à 4 empreintes en acier pré-traité, essais faits, en stock)
  bureau: {
    equipe: { ingenieur: 1, dessinateur: 1 },
    moules: [
      { nom: 'Boîtier A, coque 120 g', piece: 'boitier-a', cx: 2, cavites: 4, materiau: 'acier', etat: 'stock' },
      { nom: 'Boîtier B, capot', piece: 'boitier-b', cx: 1, cavites: 4, materiau: 'acier', etat: 'stock' },
      { nom: 'Boîtier C, bac technique', piece: 'boitier-c', cx: 3, cavites: 4, materiau: 'acier', etat: 'stock' },
    ],
  },
  // modèles 3D (assets/glb, fabriqués par assets/fabriquer.mjs) : étape de production -> modèle, taille en unités du jeu (plus grande dimension) ;
  // couleur: 'stage' teinte la matière principale avec la couleur de l'étape ; sans modèle ou si le chargement échoue, le dessin de `stages` reste
  assets: {
    resine: { id: 'sac', taille: 0.74, couleur: 'stage' },
    granules: { id: 'sac', taille: 0.74 },
    moulees: { id: 'boitier', taille: 0.7, couleur: 'stage' },
    ebavurees: { id: 'boitier', taille: 0.7, couleur: 'stage' },
    controlees: { id: 'boitier', taille: 0.7, couleur: 'stage' },
    cartons: { id: 'carton', taille: 0.58 },
  },
})
