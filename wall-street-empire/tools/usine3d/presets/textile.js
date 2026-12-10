// Organisation « textile, cuir, maroquinerie » : T-shirts, jeans, baskets, sacs, matelas (housses).
// Scénario : usine d'environ 7 500 pièces par jour face à un carnet moyen de 6 500 pièces par jour, qui varie avec les saisons
// (pic de fin d'année à ×1,2, creux d'été) et les aléas. Jeton = un lot de 12 pièces. Temps typiques d'une confection moyenne (SAM d'un T-shirt ≈ 6 min,
// d'un jean ≈ 14 min) ; la couture est découpée en deux postes agrégés pour rester lisible.
FactorySkill.define({
  id: 'textile',
  prompt: 'une confection qui sert un carnet de commandes d’environ 6 500 pièces par jour',
  title: 'Confection textile',
  product: { name: 'lot de 12', unit: 'pièces', perToken: 12 },
  demand: { perDay: 6500 },
  calendar: { shifts: 2, hoursPerShift: 8, startHour: 6 },
  sizing: { targetUtil: 0.8 },
  release: 'capacity',
  seed: 23,
  // économie (hypothèses du jeu) : prix de gros et matières par pièce, salaire chargé par personne et par jour, frais fixes par jour
  eco: { price: 8, material: 5.6, wage: 120, fixed: 4000 },
  stations: [
    { id: 'cut', servers: 2, name: 'Découpe automatique', machine: 'laser', ct: 95, cv: 0.06, buffer: 6, mtbf: 6 * 3600, mttr: 20 * 60, stage: 'plies', input: 'bolt', note: 'matelas de 60 plis, table de coupe automatique' },
    { id: 'sew1', servers: 14, name: 'Couture du corps', machine: 'bench', ct: 1200, cv: 0.15, buffer: 8, after: ['cut'], stage: 'pieces', operators: 1, note: '12 pièces x 100 s de couture (temps standard d’un T-shirt simple ≈ 3 min, hors finitions)' },
    { id: 'sew2', servers: 8, name: 'Finitions (col, ourlets)', machine: 'bench', ct: 720, cv: 0.15, buffer: 8, stage: 'pieces', operators: 1, note: '12 pièces x 60 s' },
    { id: 'wash', servers: 32, name: 'Lavage et séchage', machine: 'tunnel', variant: 'washer', ct: 2400, cv: 0.03, perMachine: 8, buffer: 12, mtbf: 40 * 3600, mttr: 60 * 60, stage: 'pieces', note: 'tunnel de lavage, 40 min de passage, 8 lots à la fois' },
    { id: 'press', servers: 3, name: 'Repassage et pliage', machine: 'bench', ct: 240, cv: 0.12, buffer: 8, stage: 'folded', operators: 1, note: 'presse vapeur, 12 pièces x 20 s' },
    { id: 'qc', servers: 1, name: 'Contrôle qualité', machine: 'vision', ct: 60, cv: 0.05, buffer: 8, mtbf: 20 * 3600, mttr: 15 * 60, yield: 0.98, stage: 'folded', note: '2 % de déclassés' },
    { id: 'pack', servers: 1, name: 'Mise en carton', machine: 'packer', ct: 40, cv: 0.08, buffer: 10, mtbf: 4 * 3600, mttr: 12 * 60, stage: 'boxed' },
  ],
  stages: {
    bolt: { shape: 'roll', color: '#5b7fc9' },
    plies: { shape: 'sheet', color: '#6f8fd8' },
    pieces: { shape: 'bag', color: '#4f6fb8' },
    folded: { shape: 'box', color: '#e8e4da', scale: 0.9 },
    boxed: { shape: 'box', color: '#c49a63' },
  },
})
