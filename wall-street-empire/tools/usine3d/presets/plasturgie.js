// Organisation « plasturgie » : boîtiers et pièces techniques en plastique injecté (coques, capots, bacs, carters).
// Scénario : usine d’environ 50 000 pièces par jour à pleine capacité face à un carnet moyen de 41 500 pièces par jour (≈ 85 % d’utilisation
// moyenne), qui varie avec les saisons (creux d'été, reprise de septembre à novembre) et les aléas. Le goulot naturel est le parc de presses à injecter.
//
// JETON = UN COUP D'INJECTION = 4 pièces (moule à 4 empreintes). Pièce type : boîtier de 120 g en polypropylène chargé. Un coup pèse donc
// 4 x 120 g = 480 g, plus ≈ 8 % de canaux et de purges (en partie rebroyés) : on compte 0,5 kg de granulés par jeton.
// CONVERSION DES DÉBITS (kg/h -> temps de cycle par jeton) :   ct = 0,5 kg / (débit en kg/h / 3 600)   en secondes.
//   - extrudeur-granulateur de 300 kg/h : 0,5 / (300 / 3 600) = 6 s par jeton, soit 2 lignes pour ≈ 5,7 t de granulés par jour ;
//   - mélangeur à dosage gravimétrique de 600 kg/h : 0,5 / (600 / 3 600) = 3 s par jeton ;
//   - cuve de naphta, dosage de 1,5 kg de naphta par jeton (rendement matière naphta -> résine simplifié à 1/3) à 2 t/h par cuve : ≈ 2,7 s.
// Cycle d'injection : 20 s (petite pièce mince) à 60 s (pièce épaisse refroidie lentement) ; mélange de références de l'atelier : 32 s en moyenne,
// avec une forte dispersion (cv 0,15) parce que chaque série a son moule, sa matière et son refroidissement.
// Pannes et changements de moule : le moteur n'a pas de temps de changement de série ; on les range dans la disponibilité des presses
// (mtbf = 3 h de marche entre deux arrêts, mttr = 18 min d'arrêt moyen : une panne courte de 10 min toutes les 3 h et un changement de moule
// de 30 min environ toutes les 8 h) : disponibilité ≈ 91 %. Un changement rapide de moule (atelier) fera baisser le mttr.
// Rebuts : 3 % de jetons écartés au contrôle par caméra (bavures, retassures, pièces incomplètes, défauts d'aspect) : on écarte le coup entier,
// par simplification (en vrai, seules les mauvaises pièces sont retirées).
FactorySkill.define({
  id: 'plasturgie',
  prompt: 'une usine de plasturgie qui injecte des boîtiers et pièces techniques pour un carnet de commandes d’environ 41 500 pièces par jour',
  title: 'Plasturgie : boîtiers et pièces techniques',
  product: { name: 'coup de 4 pièces', unit: 'pièces', perToken: 4 },
  demand: { perDay: 41500, season: [0.98, 1, 1.03, 1.02, 1.02, 1, 0.92, 0.85, 1.04, 1.06, 1.05, 0.98] },
  calendar: { shifts: 2, hoursPerShift: 8, startHour: 6 },
  sizing: { targetUtil: 0.85 },
  release: 'capacity',
  seed: 31,
  // économie (hypothèses du jeu) : prix de vente d'une pièce, matière par pièce (120 g de granulés + 8 % de canaux x ≈ 1,9 €/kg + colorant et additifs),
  // salaire chargé par personne et par jour, frais fixes par jour (énergie des presses, loyer, administration, bureau d'études, entretien des moules)
  eco: { price: 0.62, material: 0.26, wage: 130, fixed: 7000 },
  stations: [
    { id: 'naphta', servers: 2, name: 'Cuve de naphta et réacteur', machine: 'tank', ct: 2.7, cv: 0.03, buffer: 12, mtbf: 60 * 3600, mttr: 90 * 60, stage: 'naphta', input: 'naphta', radius: 1.4, height: 4.0, note: 'Stocke le naphta (le pétrole léger) et le transforme en résine de polypropylène : deux cuves qui alimentent toute l’usine.' },
    { id: 'melange', servers: 1, name: 'Mélangeur (additifs, colorants)', machine: 'mixer', variant: 'planetary', ct: 3, cv: 0.05, buffer: 14, mtbf: 24 * 3600, mttr: 30 * 60, stage: 'resine', note: 'Ajoute à la résine le colorant, les charges et les additifs (anti-UV, anti-choc) avec un dosage au gramme près ; 600 kg/h.' },
    { id: 'extru', servers: 2, name: 'Extrudeur et granulateur', machine: 'rollers', variant: 'calender', ct: 6, cv: 0.06, buffer: 20, mtbf: 16 * 3600, mttr: 60 * 60, stage: 'granules', length: 5, note: 'Fond la résine dans une vis chauffée, la tire en jonc, la refroidit et la coupe en granulés : deux lignes de 300 kg/h.' },
    { id: 'press', servers: 8, name: 'Presses à injecter', machine: 'press', ct: 32, cv: 0.15, buffer: 12, mtbf: 3 * 3600, mttr: 18 * 60, stage: 'moulees', note: 'Injecte le plastique fondu dans un moule à 4 empreintes : un coup de 20 à 60 s selon la pièce, plus un arrêt pour changer de moule à chaque série ; c’est le goulot de l’usine.' },
    { id: 'depose', servers: 7, name: 'Dépose et ébavurage', machine: 'bench', ct: 22, cv: 0.18, buffer: 10, stage: 'ebavurees', operators: 1, note: 'Sort les pièces du moule, coupe les carottes et retire les bavures au cutter : à la main au départ, à robotiser avec une cellule collaborative.' },
    { id: 'qc', servers: 3, name: 'Contrôle par caméra', machine: 'vision', ct: 9, cv: 0.05, buffer: 10, mtbf: 20 * 3600, mttr: 15 * 60, yield: 0.97, stage: 'controlees', note: 'Une caméra vérifie cotes, aspect et remplissage de chaque coup et écarte les 3 % de pièces défectueuses.' },
    { id: 'pack', servers: 2, name: 'Mise en carton', machine: 'packer', ct: 6, cv: 0.08, buffer: 12, mtbf: 4 * 3600, mttr: 10 * 60, stage: 'cartons', note: 'Empile les pièces contrôlées dans des cartons de 48, les ferme et les étiquette avant l’expédition.' },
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
})
