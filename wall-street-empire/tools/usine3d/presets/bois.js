// Organisation « bois, ameublement, jouets » : chaises, lits, jouets en bois, bibelots, verrerie de maison (finition).
// 1 200 chaises par jour, jeton = un lot de 4. Temps typiques d'un atelier d'ameublement moyen.
FactorySkill.define({
  id: 'bois',
  prompt: 'a furniture factory that builds 1,200 chairs a day',
  title: 'Atelier bois et ameublement',
  product: { name: 'lot de 4', unit: 'chaises', perToken: 4 },
  demand: { perDay: 1200 },
  calendar: { shifts: 2, hoursPerShift: 8, startHour: 6 },
  sizing: { targetUtil: 0.85 },
  release: 'capacity',
  seed: 31,
  stations: [
    { id: 'saw', name: 'Scie à panneaux', machine: 'cnc', ct: 220, cv: 0.05, buffer: 8, mtbf: 8 * 3600, mttr: 30 * 60, stage: 'blanks', input: 'plank', note: 'débit des pieds, traverses et assises, 4 chaises par lot' },
    { id: 'mill', name: 'Usinage CNC', machine: 'cnc', ct: 420, cv: 0.06, buffer: 8, mtbf: 10 * 3600, mttr: 40 * 60, after: ['saw'], stage: 'parts', note: 'tenons, mortaises, profils' },
    { id: 'sand', name: 'Ponçage', machine: 'cell', glow: '#d8b878', ct: 240, cv: 0.08, buffer: 8, mtbf: 8 * 3600, mttr: 20 * 60, after: ['mill'], stage: 'parts', note: 'ponceuse large bande, grain 120 puis 180' },
    { id: 'glue', name: 'Assemblage et collage', machine: 'bench', ct: 560, cv: 0.15, buffer: 6, after: ['sand'], stage: 'frame', operators: 1, note: 'colle, serre-joints, équerrage' },
    { id: 'finish', name: 'Vernis (cabine)', machine: 'cell', glow: '#ffb060', ct: 300, cv: 0.06, buffer: 8, mtbf: 20 * 3600, mttr: 45 * 60, after: ['glue'], stage: 'frame', note: 'pistolet automatique' },
    { id: 'dry', name: 'Séchage', machine: 'tunnel', variant: 'dryer', ct: 3000, cv: 0.02, perMachine: 8, buffer: 16, mtbf: 60 * 3600, mttr: 90 * 60, after: ['finish'], stage: 'frame', note: '50 min à 40 °C, 8 lots à la fois' },
    { id: 'upho', name: 'Garnissage', machine: 'bench', ct: 380, cv: 0.15, buffer: 6, after: ['dry'], stage: 'chair', operators: 1, note: 'mousse, tissu, agrafage' },
    { id: 'pack', name: 'Emballage', machine: 'packer', ct: 70, cv: 0.08, buffer: 8, mtbf: 4 * 3600, mttr: 12 * 60, after: ['upho'], stage: 'boxed' },
  ],
  stages: {
    plank: { shape: 'crate', color: '#c79a5d' },
    blanks: { shape: 'sheet', color: '#d9b27c' },
    parts: { shape: 'tray', color: '#c9a06a' },
    frame: { shape: 'frame', color: '#9a6b3a' },
    chair: { shape: 'frame', color: '#7a4a2a' },
    boxed: { shape: 'box', color: '#c49a63' },
  },
})
