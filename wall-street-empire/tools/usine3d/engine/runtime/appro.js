/*
 * Approvisionnement : matières premières, produits INTERMÉDIAIRES, fournisseurs, délais, saisons, ruptures, import d'urgence.
 *
 * MODÈLE (pur, comme carnet.js) : l'état est un objet JSON (sauvegarde, rejeu) ; les fonctions le font évoluer ; l'unité de temps
 * est le jour ouvré (22 par mois, comme Carnet.JOURS). `jour(etat, besoins)` est à appeler une fois par jour, juste avant ou après
 * Carnet.jour : il renvoie ce qui a été reçu, consommé, produit, ce qui a manqué, et l'argent dépensé.
 *
 *  - ARTICLES : `matiere` (achetée) ou `intermediaire` (stockée, fabriquée sur place par une recette ET/OU achetable : ex. granulés).
 *    Un produit FINI n'a pas de stock ici (c'est le rôle de Carnet) : il n'existe que comme recette (`final: true`).
 *  - FOURNISSEURS par article : prix, délai (jours), fiabilité (part des livraisons à l'heure), saison de disponibilité sur 12 mois
 *    (1 = pleine offre ; 0,3 = récolte basse), lot minimum, mode :
 *       contrat : prix -8 % figé, priorité de livraison en pénurie, volume ferme mensuel (take-or-pay : payé même sans besoin) ; à signer ;
 *       spot    : prix du marché (choc aléatoire + tension saisonnière), aucun engagement ;
 *       import  : toujours disponible (hors saison locale et hors pénuries locales), prix de référence +35 %, délai court.
 *  - COMMANDES en cours : jour de passation, jour d'arrivée, quantité livrée, PRIX FIGÉ à la commande, payées À LA RÉCEPTION
 *    (donc un stock de matière = du BFR : cf. ARCHITECTURE 2.2.3).
 *  - DÉLAI RÉEL = délai nominal x (1 + etirement x (1 - disponibilité)) : en basse saison le temps de récolte allonge la livraison ;
 *    + un retard aléatoire (probabilité 1 - fiabilité). Sous 50 % de disponibilité, la quantité livrée est réduite (livraison partielle).
 *  - STOCKS : niveau, max, point de commande (nombre, ou 'auto' = consommation lissée x délai + stock de sécurité), quantité de
 *    commande, stock de sécurité, coût de possession (% de la valeur par mois), CUMP (coût moyen pondéré : une matière achetée cher
 *    reste chère dans le stock). Réappro automatique quand (niveau + en route) <= point de commande.
 *  - CONSOMMATION par la production via la NOMENCLATURE (`recettes`) : production = min(demandée, matière dispo / nomenclature,
 *    place dans le stock aval). Les intermédiaires se produisent avant les produits qui les consomment (ordre par rang).
 *  - RUPTURE : jour où le stock ne couvre pas le besoin. Politique par article : 'attendre' ou 'urgence' (import d'urgence automatique,
 *    prix x1,35, délai 3 jours : la rupture dure donc au moins ces jours-là, et le surcoût est visible).
 *  - MARCHÉ : flux aléatoire PROPRE À CHAQUE ARTICLE, avancé d'un nombre FIXE de tirages par jour : ni les décisions du joueur ni la
 *    demande (Carnet) ne le décalent. Deux joueurs avec la même graine vivent les mêmes chocs de prix et les mêmes pénuries.
 *    Les aléas liés à une commande (retard) sont tirés SANS état (hachage de la graine, du fournisseur et du jour).
 *  - ÉCART prévu / réalisé : `valeur` de l'article = coût prévu (standard). Le réalisé = CUMP consommé. L'écart d'achat (PPV) est
 *    ventilé par mode : contrat / spot / import / urgence. Cumul mensuel et depuis le début (`ecart`).
 *
 * HYPOTHÈSES DE JEU : TOUS les coefficients ci-dessous (PARAMS, PRESETS) sont des hypothèses de jeu à CALIBRER ; ils s'inspirent des
 * ordres de grandeur de recherche_pedagogie.md (caoutchouc : creux de février à mai, offre tendue, ~80 % en Asie du Sud-Est) mais ne
 * sont PAS des données de marché. À signaler à l'écran avant tout usage pédagogique. Les prix et volumes des préréglages sont
 * à l'échelle d'une usine d'environ 9 000 pièces par jour (kg et €/kg).
 */
;(function (root) {
  'use strict'
  const FS = (root.FactorySkill = root.FactorySkill || {})
  const JOURS = 22 // jours ouvrés par mois (= Carnet.JOURS)
  const MOIS = ['janvier', 'février', 'mars', 'avril', 'mai', 'juin', 'juillet', 'août', 'septembre', 'octobre', 'novembre', 'décembre']
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v))
  const plat = () => [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1]

  const PARAMS = {
    remiseContrat: 0.08, // prix de contrat = prix x (1 - remise)
    prioContrat: 0.6, // en pénurie, le contrat récupère 60 % de l'offre manquante (priorité de livraison)
    urgenceFacteur: 1.35, // import d'urgence : prix x1,35 (sur le prix de référence de l'article, choc de marché compris)
    urgenceDelai: 3, // jours
    urgenceCouverture: 5, // l'import d'urgence commande 5 jours de consommation lissée
    etirement: 1.5, // délai réel = délai x (1 + etirement x (1 - disponibilité))
    remplissageSeuil: 0.5, // sous cette disponibilité, la quantité livrée est réduite proportionnellement
    tension: 0.5, // prix spot x (1 + tension x (1 - saison)) : +30 % quand la saison tombe à 0,4
    retardMin: 0.25, // retard aléatoire = délai x (0,25 à 0,75)
    retardAmp: 0.5,
    possession: 0.015, // possession du stock : 1,5 % de sa valeur par mois (modifiable par article)
    preavis: 22, // jours d'annonce d'une pénurie (bulletin) : 0 en mode difficile
    jourCycle: 10, // quantité de commande automatique = 10 jours de consommation lissée
    lissage: 0.1, // lissage exponentiel de la consommation journalière
    zService: 1.65, // stock de sécurité suggéré : niveau de service 95 %
    cvDemande: 0.3, // variabilité journalière supposée de la consommation (pour le stock de sécurité suggéré)
  }

  // aléas de marché par défaut d'un article (à surcharger article par article)
  const MARCHE0 = {
    vol: 0.01, persist: 0.97, // choc de prix journalier (gaussien, mémoire 97 %) : écart-type stationnaire ~4 %
    pEvt: 0.006, // probabilité par jour d'un épisode de pénurie (environ 1 tous les 8 mois)
    evDispo: [0.3, 0.6], evDuree: [22, 66], evPrix: [0.15, 0.4], // épisode : offre à 30-60 %, 1 à 3 mois, spot +15 à +40 % (ARCHITECTURE 4)
  }
  const STOCK0 = { niveau: 0, max: null, pc: 'auto', qte: 'auto', secu: 0, possession: null, politique: 'attendre', four: null, auto: true, cj: 0 }

  /* ---- jeux de paramètres par défaut : cj = consommation journalière visée (kg/jour) qui met tout le reste à l'échelle ---- */
  const echelle = (cj, jMax, jSecu, jInit) => ({ cj, niveau: Math.round(cj * jInit), max: Math.round(cj * jMax), secu: Math.round(cj * jSecu), pc: 'auto', qte: 'auto' })
  const PRESETS = {
    // PÉTROLE (naphta) : prix mondial volatil, peu de saisonnalité (tension estivale légère)
    petrole: (cj) => { cj = cj || 3400; return {
      id: 'naphta', nom: 'Pétrole (naphta)', type: 'matiere', unite: 'kg', valeur: 0.62,
      marche: { vol: 0.014, pEvt: 0.006, evDispo: [0.35, 0.65], evDuree: [10, 40] },
      fournisseurs: [
        { id: 'naphta_contrat', nom: 'Raffinerie, contrat annuel', mode: 'contrat', prix: 0.62, delai: 7, fiab: 0.95, lot: Math.round(cj * 3), engage: Math.round(cj * JOURS * 0.5), actif: false, saison: [0.92, 0.92, 1, 1, 1, 0.95, 0.9, 0.9, 1, 1, 1, 0.92] },
        { id: 'naphta_spot', nom: 'Négoce, prix spot', mode: 'spot', prix: 0.62, delai: 5, fiab: 0.9, lot: Math.round(cj * 1.5), saison: [0.92, 0.92, 1, 1, 1, 0.95, 0.9, 0.9, 1, 1, 1, 0.92] },
        { id: 'naphta_import', nom: 'Cargo importé', mode: 'import', prix: 0.62 * 1.35, delai: 3, fiab: 0.9, lot: Math.round(cj * 2) },
      ],
      stock: Object.assign(echelle(cj, 25, 3, 12), { four: 'naphta_spot' }),
    } },
    // RÉSINE plastique (granulés) : intermédiaire, achetable ou fabriqué sur place depuis le naphta ; arrêts de vapocraqueurs au printemps
    resine: (cj) => { cj = cj || 3150; return {
      id: 'resine', nom: 'Résine plastique (granulés)', type: 'intermediaire', unite: 'kg', valeur: 1.3,
      marche: { vol: 0.01, pEvt: 0.006, evDispo: [0.4, 0.65], evDuree: [22, 44] },
      fournisseurs: [
        { id: 'resine_contrat', nom: 'Producteur, contrat', mode: 'contrat', prix: 1.3, delai: 6, fiab: 0.95, lot: Math.round(cj * 3), engage: Math.round(cj * JOURS * 0.5), actif: false, saison: [1, 1, 0.85, 0.85, 1, 1, 1, 1, 0.9, 1, 1, 1] },
        { id: 'resine_spot', nom: 'Distributeur, spot', mode: 'spot', prix: 1.3, delai: 4, fiab: 0.9, lot: Math.round(cj * 1.5), saison: [1, 1, 0.85, 0.85, 1, 1, 1, 1, 0.9, 1, 1, 1] },
        { id: 'resine_import', nom: 'Import (Asie)', mode: 'import', prix: 1.3 * 1.35, delai: 3, fiab: 0.9, lot: Math.round(cj * 2) },
      ],
      stock: Object.assign(echelle(cj, 20, 3, 8), { four: 'resine_spot' }),
    } },
    // CAOUTCHOUC : récolte saisonnière basse de février à mai, délai 10 jours, import +35 %, offre structurellement tendue
    caoutchouc: (cj) => { cj = cj || 800; return {
      id: 'caoutchouc', nom: 'Caoutchouc naturel', type: 'matiere', unite: 'kg', valeur: 1.8,
      marche: { vol: 0.012, pEvt: 0.012, evDispo: [0.3, 0.6], evDuree: [22, 66], evPrix: [0.15, 0.4] },
      fournisseurs: [
        { id: 'caou_local', nom: 'Plantation locale, spot', mode: 'spot', prix: 1.8, delai: 10, fiab: 0.85, lot: Math.round(cj * 5), saison: [1, 0.35, 0.3, 0.3, 0.4, 0.75, 0.9, 1, 1, 1, 1, 1] },
        { id: 'caou_contrat', nom: 'Coopérative, contrat', mode: 'contrat', prix: 1.8, delai: 10, fiab: 0.9, lot: Math.round(cj * 5), engage: Math.round(cj * JOURS * 0.6), actif: false, saison: [1, 0.35, 0.3, 0.3, 0.4, 0.75, 0.9, 1, 1, 1, 1, 1] },
        { id: 'caou_import', nom: 'Import (Asie du Sud-Est)', mode: 'import', prix: 1.8 * 1.35, delai: 3, fiab: 0.9, lot: Math.round(cj * 2) },
      ],
      stock: Object.assign(echelle(cj, 45, 4, 15), { four: 'caou_local' }),
    } },
  }

  /* ---- aléas : flux avancés d'un nombre fixe de tirages par jour (mulberry32), et hachage sans état ---- */
  const hStr = (str) => { let h = 2166136261; for (let i = 0; i < str.length; i++) { h ^= str.charCodeAt(i); h = Math.imul(h, 16777619) } return h >>> 0 }
  const mix = (x) => { let t = (x | 0) + 0x6d2b79f5; t = Math.imul(t ^ (t >>> 15), 1 | t); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296 }
  function tirer(s, k) {
    let a = (s.rs[k] = (s.rs[k] + 0x6d2b79f5) | 0)
    let t = Math.imul(a ^ (a >>> 15), 1 | a)
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296
  }
  const gauss = (s, k) => Math.sqrt(-2 * Math.log(1 - tirer(s, k))) * Math.cos(2 * Math.PI * tirer(s, k))
  const alea = (s, cle, t) => mix((mix((s.sa ^ hStr(cle)) + Math.imul(t + 1, 0x9e3779b1)) * 4294967296) | 0)

  const calMois = (s) => (s.m0 + s.m) % 12
  const nomMois = (s) => MOIS[calMois(s)]
  const arrondi = (x, n) => Math.round(x * Math.pow(10, n || 0)) / Math.pow(10, n || 0)
  function log(s, t) { s.journal.unshift({ m: s.m, d: s.d, t }); if (s.journal.length > 40) s.journal.pop() }

  /* ---- comptabilité du mois et cumul : une ligne par article ---- */
  const ligneVide = () => ({ recu: 0, achats: 0, conso: 0, realise: 0, prevu: 0, jRupt: 0, manque: 0, nUrg: 0, qUrg: 0, poss: 0, pen: 0, ppv: { contrat: 0, spot: 0, import: 0, urgence: 0 } })
  const moisVide = () => ({ art: {}, nCommandes: 0 })
  const lig = (m, a) => m.art[a] || (m.art[a] = ligneVide())
  function acc(s, a, k, v, sub) { for (const m of [s.mois, s.cum]) { const l = lig(m, a); if (sub) l[k][sub] += v; else l[k] += v } }
  function totaux(m) {
    const T = { recu: 0, achats: 0, conso: 0, realise: 0, prevu: 0, jRupt: 0, manque: 0, nUrg: 0, qUrg: 0, poss: 0, pen: 0, ppv: { contrat: 0, spot: 0, import: 0, urgence: 0 } }
    for (const a in m.art) { const l = m.art[a]; for (const k in T) { if (k === 'ppv') for (const z in T.ppv) T.ppv[z] += l.ppv[z]; else T[k] += l[k] } }
    return T
  }

  /* ================== création ================== */
  function ajouterFournisseur(s, d) {
    const f = Object.assign({ mode: 'spot', fiab: 0.9, lot: 1, delai: 5, engage: 0, actif: d.mode !== 'contrat', recuMois: 0 }, d)
    f.saison = (d.saison || plat()).slice(0, 12); f.local = d.local != null ? d.local : f.mode !== 'import'
    if (!f.id || !f.art || !s.arts[f.art]) throw new Error('fournisseur : id et article connu requis')
    s.fours[f.id] = f
    return f
  }

  /** ajoute un article ; def = 'petrole' | { preset, cj, … } | définition complète { id, nom, type, unite, valeur, marche, fournisseurs, stock } */
  function ajouterArticle(s, def) {
    if (typeof def === 'string') def = { preset: def }
    const base = def.preset ? PRESETS[def.preset](def.cj) : {}
    const a = Object.assign({}, base, def)
    if (!a.id) throw new Error('article : id requis')
    s.arts[a.id] = { id: a.id, nom: a.nom || a.id, type: a.type || 'matiere', unite: a.unite || 'u', valeur: a.valeur || 1, achetable: a.achetable !== false, marche: Object.assign({}, MARCHE0, a.marche) }
    const st = Object.assign({}, STOCK0, base.stock, def.stock)
    if (def.cj && !(def.stock && def.stock.niveau != null) && !base.stock) st.cj = def.cj
    st.ema = st.cj; st.cump = s.arts[a.id].valeur
    s.stocks[a.id] = st
    s.mk[a.id] = { px: 0, ev: null }
    s.rs[a.id] = (mix(s.sa + hStr(a.id)) * 4294967296) >>> 0
    ;(a.fournisseurs || []).forEach((f) => ajouterFournisseur(s, Object.assign({ art: a.id }, f)))
    return s.arts[a.id]
  }

  /**
   * nouvel état.
   * spec = { articles: ['petrole', 'resine', {…}], recettes: { resine: { in: { naphta: 1.08 } }, piece: { final: true, in: { resine: 0.35 } } }, appro: {params} }
   * opt  = { seed (idéalement celle du carnet : Carnet.creer(...).seed), startMonth (0 = janvier), params }
   */
  function creer(spec, opt) {
    spec = spec || {}; opt = opt || {}
    const seed = opt.seed != null ? opt.seed : (spec.seed || 1) * 7919 + 13
    const s = {
      v: 1, seed, sa: (mix(seed ^ 0x5eed5a11) * 4294967296) >>> 0, m0: opt.startMonth || 0, t: 0, m: 0, d: 0,
      P: Object.assign({}, PARAMS, spec.appro || {}, opt.params || {}),
      arts: {}, fours: {}, stocks: {}, recettes: {}, mk: {}, rs: {}, cmd: [], nc: 0,
      journal: [], hist: [], mois: moisVide(), cum: moisVide(),
    }
    ;(spec.articles || []).forEach((a) => ajouterArticle(s, a))
    for (const id in spec.recettes || {}) ajouterRecette(s, id, spec.recettes[id])
    return s
  }

  /** recette : { in: { article: quantité par unité produite }, final?: true (produit fini : pas de stock ici), nom } */
  function ajouterRecette(s, id, r) { s.recettes[id] = { nom: r.nom || id, final: !!r.final, in: Object.assign({}, r.in) }; return s.recettes[id] }
  function rang(s, id, vu) {
    vu = vu || {}; if (vu[id]) return 0; vu[id] = 1
    const r = s.recettes[id]; let k = 0
    for (const a in (r ? r.in : {})) if (s.recettes[a]) k = Math.max(k, 1 + rang(s, a, vu))
    return k
  }

  /* ================== fournisseurs : disponibilité, prix, devis ================== */
  const evActif = (s, a) => { const e = s.mk[a].ev; return e && s.t >= e.debut && s.t < e.fin ? e : null }

  /** disponibilité du fournisseur aujourd'hui (0,05 à 1) : saison x pénurie locale en cours ; le contrat récupère une part de ce qui manque */
  function dispoFour(s, f) {
    let d = f.saison[calMois(s)]
    const e = f.local ? evActif(s, f.art) : null
    if (e) d *= e.dispo
    if (f.mode === 'contrat' && f.actif) d += (1 - d) * s.P.prioContrat
    return clamp(d, 0.05, 1)
  }
  /** prix unitaire proposé aujourd'hui (celui qui sera figé à la commande) */
  function prixFour(s, f) {
    const mk = s.mk[f.art]
    if (f.mode === 'contrat') return f.prix * (1 - s.P.remiseContrat)
    const choc = Math.exp(mk.px)
    if (!f.local) return f.prix * choc // import, urgence : suit le marché mondial, insensible à la saison locale
    const e = evActif(s, f.art)
    return f.prix * choc * (1 + s.P.tension * (1 - f.saison[calMois(s)])) * (1 + (e ? e.prix : 0))
  }
  const fournisseurUrgence = (s, a) => ({ id: 'urgence', art: a, nom: 'Import d\'urgence', mode: 'urgence', prix: s.arts[a].valeur * s.P.urgenceFacteur, delai: s.P.urgenceDelai, fiab: 1, lot: 1, saison: plat(), local: false, actif: true })
  const fournisseurs = (s, a) => Object.keys(s.fours).map((k) => s.fours[k]).filter((f) => f.art === a)

  function calc(s, f, qte) {
    const lot = Math.max(1, f.lot || 1)
    const q = Math.max(lot, Math.ceil(qte / lot - 1e-9) * lot)
    const dispo = f.mode === 'urgence' ? 1 : dispoFour(s, f)
    const fill = dispo >= s.P.remplissageSeuil ? 1 : dispo / s.P.remplissageSeuil
    const delai = Math.max(1, Math.ceil(f.delai * (1 + s.P.etirement * (1 - dispo))))
    let retard = 0
    if (f.fiab < 1 && alea(s, 'ret:' + f.id, s.t) > f.fiab) retard = Math.max(1, Math.ceil(f.delai * (s.P.retardMin + s.P.retardAmp * alea(s, 'rd:' + f.id, s.t))))
    return { q, livre: q * fill, fill, dispo, prix: prixFour(s, f), delai, retard }
  }
  const enRoute = (s, a) => s.cmd.reduce((x, c) => x + (c.art === a && c.etat === 'enCours' ? c.livre : 0), 0)
  const resolu = (s, a, opt) => {
    if (opt && opt.urgence) return fournisseurUrgence(s, a)
    return (opt && opt.four && s.fours[opt.four]) || fournisseurParDefaut(s, a)
  }

  /** choix automatique : le fournisseur désigné sur le stock, sinon contrat signé, puis spot, puis import */
  function fournisseurParDefaut(s, a) {
    const st = s.stocks[a], fs = fournisseurs(s, a)
    if (st && st.four && s.fours[st.four] && s.fours[st.four].actif) return s.fours[st.four]
    for (const mode of ['contrat', 'spot', 'import']) { const f = fs.find((x) => x.mode === mode && x.actif); if (f) return f }
    return null
  }

  /**
   * devis SANS rien commander. opt = { four, urgence }. Ne révèle pas le retard aléatoire (seulement `retardPossible`).
   * → { ok, art, four, nom, mode, qteDemandee, qte, livre, fill, prixUnit, total, delai, arrivee, retardPossible, fiab, dispo, prime }
   */
  function devis(s, a, qte, opt) {
    if (!s.arts[a]) return { ok: false, raison: 'article inconnu' }
    const f = resolu(s, a, opt)
    if (!f) return { ok: false, raison: 'aucun fournisseur' }
    if (!f.actif) return { ok: false, raison: 'contrat non signé' }
    const c = calc(s, f, qte)
    return {
      ok: true, art: a, four: f.id, nom: f.nom, mode: f.mode, qteDemandee: qte, qte: c.q, livre: c.livre, fill: c.fill,
      prixUnit: c.prix, total: c.livre * c.prix, delai: c.delai, arrivee: s.t + c.delai, fiab: f.fiab,
      retardPossible: f.fiab < 1 ? Math.ceil(f.delai * (s.P.retardMin + s.P.retardAmp)) : 0, dispo: c.dispo, prime: c.prix / s.arts[a].valeur - 1,
    }
  }
  /** tableau comparatif de toutes les offres (et de l'import d'urgence) pour un article et une quantité */
  function comparer(s, a, qte) {
    const lst = fournisseurs(s, a).map((f) => devis(s, a, qte, { four: f.id }))
    lst.push(devis(s, a, qte, { urgence: true }))
    return lst
  }

  /** passe une commande ferme. opt = { four, urgence, auto, force } → { ok, commande } ou { ok: false, raison } */
  function commander(s, a, qte, opt) {
    opt = opt || {}
    const st = s.stocks[a], q0 = devis(s, a, qte, opt)
    if (!q0.ok) return q0
    const f = resolu(s, a, opt)
    let q = qte
    if (st.max != null && !opt.force) { // pas plus que la place disponible (niveau + en route)
      const place = st.max - st.niveau - enRoute(s, a)
      const lot = Math.max(1, f.lot || 1)
      if (q0.livre > place) { q = Math.floor(place / lot / (q0.fill || 1)) * lot; if (q < lot) return { ok: false, raison: 'stock plein' } }
    }
    const c = calc(s, f, q)
    const cmd = { id: ++s.nc, art: a, four: f.id, mode: f.mode, urgence: f.mode === 'urgence', auto: !!opt.auto, qte: c.q, livre: c.livre, prix: c.prix, passee: s.t, arrivee: s.t + c.delai + c.retard, retard: c.retard, etat: 'enCours' }
    s.cmd.push(cmd); s.mois.nCommandes++
    if (cmd.urgence) { acc(s, a, 'nUrg', 1); acc(s, a, 'qUrg', c.livre); log(s, 'Import d\'urgence : ' + Math.round(c.livre).toLocaleString('fr-FR') + ' ' + s.arts[a].unite + ' de ' + s.arts[a].nom + ' à ' + arrondi(c.prix, 2) + ' (+' + Math.round((c.prix / s.arts[a].valeur - 1) * 100) + ' % sur le prévu), livraison dans ' + c.delai + ' jours') }
    return { ok: true, commande: cmd }
  }

  /** signe / résilie un contrat (engagement mensuel ferme : payé même sans besoin) */
  const signer = (s, fid) => { const f = s.fours[fid]; if (f && f.mode === 'contrat') { f.actif = true; log(s, 'Contrat signé : ' + f.nom) } return !!f }
  const resilier = (s, fid) => { const f = s.fours[fid]; if (f && f.mode === 'contrat') { f.actif = false; log(s, 'Contrat résilié : ' + f.nom) } return !!f }
  /** réglages d'un stock : { max, pc, qte, secu, politique: 'attendre'|'urgence', four, auto, possession } */
  function reglerStock(s, a, patch) { Object.assign(s.stocks[a], patch); return s.stocks[a] }
  /** correction d'inventaire (casse, écart, don) : change le niveau sans mouvement d'argent */
  function ajusterStock(s, a, delta) { const st = s.stocks[a]; st.niveau = Math.max(0, st.niveau + delta); return st.niveau }

  /* ================== le marché : une fois par jour, nombre de tirages FIXE par article ================== */
  function marche(s) {
    for (const a in s.arts) {
      const p = s.arts[a].marche, mk = s.mk[a]
      const g = gauss(s, a), uE = tirer(s, a), uD = tirer(s, a), uS = tirer(s, a), uP = tirer(s, a) // 6 tirages, toujours
      mk.px = clamp(p.persist * mk.px + g * p.vol, -0.3, 0.9)
      if (mk.ev && s.t >= mk.ev.fin) mk.ev = null
      if (!mk.ev && uE < p.pEvt) {
        const dur = Math.round(p.evDuree[0] + uD * (p.evDuree[1] - p.evDuree[0]))
        const debut = s.t + s.P.preavis
        mk.ev = { annonce: s.t, debut, fin: debut + dur, dispo: p.evDispo[0] + uS * (p.evDispo[1] - p.evDispo[0]), prix: p.evPrix ? p.evPrix[0] + uP * (p.evPrix[1] - p.evPrix[0]) : 0.15 + uP * 0.25 }
        log(s, 'Bulletin : ' + (s.P.preavis ? 'mauvaise récolte / pénurie annoncée' : 'pénurie en cours') + ' sur ' + s.arts[a].nom + ' : offre à ' + Math.round(mk.ev.dispo * 100) + ' % pendant ' + dur + ' jours' + (s.P.preavis ? ', dans ' + s.P.preavis + ' jours.' : '.'))
      }
    }
  }

  /* ================== un jour ================== */
  function recevoir(s, res) {
    const du = s.cmd.filter((c) => c.etat === 'enCours' && c.arrivee <= s.t).sort((x, y) => x.arrivee - y.arrivee || x.id - y.id)
    for (const c of du) {
      const st = s.stocks[c.art]
      const val = st.niveau * st.cump + c.livre * c.prix
      st.niveau += c.livre; st.cump = st.niveau > 0 ? val / st.niveau : c.prix
      c.etat = 'recue'; c.recu = s.t
      const cout = c.livre * c.prix
      res.achats += cout
      acc(s, c.art, 'recu', c.livre); acc(s, c.art, 'achats', cout); acc(s, c.art, 'ppv', (c.prix - s.arts[c.art].valeur) * c.livre, c.mode)
      if (s.fours[c.four]) s.fours[c.four].recuMois += c.livre
      res.receptions.push({ id: c.id, art: c.art, four: c.four, mode: c.mode, qte: c.livre, prix: c.prix, retard: c.arrivee - c.passee })
    }
    s.cmd = s.cmd.filter((c) => c.etat === 'enCours' || s.t - c.recu <= 40)
  }

  function consommer(s, res, a, qte, jr) {
    const st = s.stocks[a], prise = Math.min(qte, st.niveau), val = prise * st.cump
    st.niveau -= prise; jr[a] = (jr[a] || 0) + prise
    const prevu = prise * s.arts[a].valeur
    acc(s, a, 'conso', prise); acc(s, a, 'realise', val); acc(s, a, 'prevu', prevu)
    const c = res.conso[a] || (res.conso[a] = { qte: 0, valeur: 0, prevu: 0 })
    c.qte += prise; c.valeur += val; c.prevu += prevu
    res.coutMatiere += val; res.coutPrevu += prevu
    return val
  }
  const manque = (s, res, rupt, a, q) => { rupt[a] = 1; res.manque[a] = (res.manque[a] || 0) + q; acc(s, a, 'manque', q) }

  function produire(s, res, besoins, rupt, jr) {
    const ids = Object.keys(besoins.prod || {}).filter((id) => s.recettes[id]).sort((x, y) => rang(s, x) - rang(s, y) || (x < y ? -1 : 1))
    for (const id of ids) {
      const rec = s.recettes[id], voulu = Math.max(0, besoins.prod[id]), st = s.stocks[id]
      let q = voulu
      if (st && st.max != null) { q = Math.min(q, Math.max(0, st.max - st.niveau)); if (q < voulu) res.bloque[id] = voulu - q } // stock aval plein
      let lim = q
      for (const a in rec.in) {
        const need = rec.in[a] * q
        if (!s.stocks[a]) continue
        if (s.stocks[a].niveau < need - 1e-9) manque(s, res, rupt, a, need - s.stocks[a].niveau)
        lim = Math.min(lim, s.stocks[a].niveau / rec.in[a])
      }
      q = Math.max(0, lim)
      let cout = 0
      for (const a in rec.in) if (s.stocks[a]) cout += consommer(s, res, a, rec.in[a] * q, jr)
      res.fait[id] = (res.fait[id] || 0) + q
      if (st && q > 0) { const v = st.niveau * st.cump + cout; st.niveau += q; st.cump = v / st.niveau } // l'intermédiaire hérite du coût de ses matières
    }
    for (const a in besoins.conso || {}) { // consommation directe d'un article (sans recette)
      const voulu = Math.max(0, besoins.conso[a]); if (!s.stocks[a]) continue
      if (s.stocks[a].niveau < voulu - 1e-9) manque(s, res, rupt, a, voulu - s.stocks[a].niveau)
      consommer(s, res, a, voulu, jr)
    }
  }

  const delaiMoyen = (s, f) => Math.ceil(f.delai * (1 + s.P.etirement * (1 - dispoFour(s, f)))) + (1 - f.fiab) * f.delai * (s.P.retardMin + s.P.retardAmp / 2)
  /** point de commande effectif : le nombre fixé, ou consommation lissée x délai de livraison attendu + stock de sécurité */
  function pointCommande(s, a) {
    const st = s.stocks[a]
    if (typeof st.pc === 'number') return st.pc
    const f = fournisseurParDefaut(s, a)
    return st.ema * (f ? delaiMoyen(s, f) : 0) + st.secu
  }

  function urgence(s, a) {
    const st = s.stocks[a]
    if (!s.arts[a].achetable) return
    if (s.cmd.some((c) => c.etat === 'enCours' && c.art === a && c.arrivee <= s.t + s.P.urgenceDelai)) return // ça arrive à temps : inutile de payer plus
    commander(s, a, Math.max(1, Math.ceil(st.ema * s.P.urgenceCouverture)), { urgence: true, auto: true })
  }
  function reappro(s, a) {
    const st = s.stocks[a]
    if (!st.auto || !s.arts[a].achetable) return
    if (st.niveau + enRoute(s, a) > pointCommande(s, a)) return
    const f = fournisseurParDefaut(s, a); if (!f) return
    commander(s, a, typeof st.qte === 'number' ? st.qte : Math.max(f.lot, st.ema * s.P.jourCycle), { four: f.id, auto: true })
  }

  /**
   * UN JOUR. besoins = { prod: { idRecette: unités à produire }, conso: { idArticle: unités consommées directement } }.
   * → { t, receptions[], achats, conso{id:{qte,valeur,prevu}}, fait{id}, manque{id}, bloque{id}, ruptures[], coutMatiere, coutPrevu, ecart,
   *     possession, penalites, depenses }
   *   `fait[idProduit]` = unités réellement produites (à donner à Carnet.jour comme `prod`) ; `depenses` = achats reçus + possession + pénalités.
   */
  function jour(s, besoins) {
    besoins = besoins || {}
    const res = { t: s.t, mois: calMois(s), receptions: [], achats: 0, conso: {}, fait: {}, manque: {}, bloque: {}, ruptures: [], coutMatiere: 0, coutPrevu: 0, ecart: 0, possession: 0, penalites: 0, depenses: 0 }
    const rupt = {}, jr = {}
    marche(s)
    recevoir(s, res)
    produire(s, res, besoins, rupt, jr)
    for (const a in s.stocks) {
      const st = s.stocks[a]
      if (rupt[a]) { res.ruptures.push(a); acc(s, a, 'jRupt', 1) }
      st.ema += s.P.lissage * ((jr[a] || 0) - st.ema)
    }
    for (const a in s.stocks) { // réappro : urgence d'abord (rupture constatée), puis point de commande
      if (rupt[a] && s.stocks[a].politique === 'urgence') urgence(s, a)
      reappro(s, a)
    }
    for (const a in s.stocks) { // possession du stock (fin de journée)
      const st = s.stocks[a], p = (st.possession != null ? st.possession : s.P.possession) * st.niveau * st.cump / JOURS
      res.possession += p; acc(s, a, 'poss', p)
    }
    res.ecart = res.coutMatiere - res.coutPrevu
    s.t++; s.d++
    if (s.d >= JOURS) finMois(s, res)
    res.depenses = res.achats + res.possession + res.penalites
    return res
  }

  function finMois(s, res) {
    for (const id in s.fours) { // contrat : le volume ferme est dû même sans besoin (take-or-pay)
      const f = s.fours[id]
      if (f.mode === 'contrat' && f.actif && f.engage > f.recuMois) {
        const dette = (f.engage - f.recuMois) * f.prix * (1 - s.P.remiseContrat)
        res.penalites += dette; acc(s, f.art, 'pen', dette)
        log(s, 'Contrat ' + f.nom + ' : ' + Math.round(f.engage - f.recuMois).toLocaleString('fr-FR') + ' ' + s.arts[f.art].unite + ' non prélevés, payés quand même : −' + Math.round(dette).toLocaleString('fr-FR') + ' €')
      }
      f.recuMois = 0
    }
    const T = totaux(s.mois)
    s.hist.push({ m: s.m, nom: nomMois(s), achats: T.achats, realise: T.realise, prevu: T.prevu, ecart: T.realise - T.prevu, possession: T.poss, penalites: T.pen, jRupt: T.jRupt, nUrg: T.nUrg, ppv: T.ppv, valeurStocks: valeurStocks(s), art: JSON.parse(JSON.stringify(s.mois.art)) })
    if (s.hist.length > 36) s.hist.shift()
    s.m++; s.d = 0; s.mois = moisVide()
  }

  /* ================== lecture : stocks, flux, écart, alertes ================== */
  const valeurStocks = (s) => Object.keys(s.stocks).reduce((x, a) => x + s.stocks[a].niveau * s.stocks[a].cump, 0)

  /** indicateurs de flux d'un article : débit lissé, couverture (= délai de traversée, loi de Little), rotation annuelle, en route, position */
  function flux(s, a) {
    const st = s.stocks[a], debit = st.ema, rt = enRoute(s, a)
    const couverture = debit > 1e-9 ? st.niveau / debit : null
    return { art: a, niveau: st.niveau, debit, couverture, rotation: st.niveau > 1e-9 ? debit * JOURS * 12 / st.niveau : null, enRoute: rt, position: st.niveau + rt, valeur: st.niveau * st.cump }
  }
  /** stock de sécurité et point de commande SUGGÉRÉS pour un niveau de service donné (hypothèse : consommation de variabilité cvDemande) */
  function suggerer(s, a, consoJour, opt) {
    opt = opt || {}
    const f = resolu(s, a, opt), st = s.stocks[a], cj = consoJour != null ? consoJour : st.ema
    if (!f) return null
    const dl = delaiMoyen(s, f), z = opt.z != null ? opt.z : s.P.zService
    const secu = cj * (z * s.P.cvDemande * Math.sqrt(dl) + (1 - f.fiab) * f.delai * (s.P.retardMin + s.P.retardAmp / 2) + (1 - dispoFour(s, f)) * f.delai)
    return { four: f.id, delai: dl, secu, pc: cj * dl + secu, qte: Math.max(f.lot, cj * s.P.jourCycle), joursSecu: cj > 0 ? secu / cj : 0 }
  }
  const evenAnnonce = (s, a) => { const e = s.mk[a].ev; return e && s.t < e.debut ? e : null }

  /** état de chaque article pour l'écran et la scène 3D : etat = ok | bas (sous le point de commande) | critique (sous la sécurité) | rupture | surstock */
  function vue(s) {
    return Object.keys(s.arts).map((a) => {
      const art = s.arts[a], st = s.stocks[a], f = fournisseurParDefaut(s, a), pc = pointCommande(s, a), fl = flux(s, a)
      const cmds = s.cmd.filter((c) => c.art === a && c.etat === 'enCours').sort((x, y) => x.arrivee - y.arrivee)
      let etat = 'ok'
      if (st.niveau <= 1e-9 && st.ema > 1e-9) etat = 'rupture'
      else if (st.niveau < st.secu) etat = 'critique'
      else if (st.niveau < pc) etat = 'bas'
      else if (st.max != null && st.niveau > st.max) etat = 'surstock'
      return {
        art: a, nom: art.nom, type: art.type, unite: art.unite, etat, niveau: st.niveau, max: st.max, pc, secu: st.secu, remplissage: st.max ? st.niveau / st.max : null,
        couverture: fl.couverture, rotation: fl.rotation, enRoute: fl.enRoute, prochaine: cmds[0] ? { jours: Math.max(0, cmds[0].arrivee - s.t), qte: cmds[0].livre, mode: cmds[0].mode } : null,
        cump: st.cump, valeur: art.valeur, ecartPct: art.valeur ? st.cump / art.valeur - 1 : 0, politique: st.politique,
        fournisseur: f ? f.id : null, dispo: f ? dispoFour(s, f) : null, prixSpot: f ? prixFour(s, f) : null, choc: s.mk[a].px, penurie: !!evActif(s, a), annonce: !!evenAnnonce(s, a),
      }
    })
  }
  /** écart coût prévu / réalisé : { mois, cumul } chacun { prevu, realise, ecart, ecartPct, parMode, parArticle, achats, possession, penalites } */
  function ecart(s) {
    const un = (m) => { const T = totaux(m); const pa = {}; for (const a in m.art) pa[a] = { prevu: m.art[a].prevu, realise: m.art[a].realise, ecart: m.art[a].realise - m.art[a].prevu, ppv: m.art[a].ppv }
      return { prevu: T.prevu, realise: T.realise, ecart: T.realise - T.prevu, ecartPct: T.prevu ? T.realise / T.prevu - 1 : 0, parMode: T.ppv, parArticle: pa, achats: T.achats, possession: T.poss, penalites: T.pen, jRupt: T.jRupt, nUrg: T.nUrg } }
    return { mois: un(s.mois), cumul: un(s.cum) }
  }
  /** disponibilité du fournisseur par défaut sur les n prochains mois (alerte avancée de récolte) */
  function previsions(s, a, n) {
    const f = fournisseurParDefaut(s, a) || fournisseurs(s, a)[0], out = []
    for (let i = 0; i < (n || 6); i++) { const mi = (calMois(s) + i) % 12; out.push({ mois: mi, nom: MOIS[mi], dispo: f ? f.saison[mi] : 1 }) }
    return out
  }
  /** alertes triées par gravité : [{ art, niveau: 'rupture'|'critique'|'bas'|'surstock'|'saison'|'penurie', msg }] */
  function alertes(s) {
    const L = []
    for (const v of vue(s)) {
      const u = v.unite, n0 = (x) => Math.round(x).toLocaleString('fr-FR')
      if (v.etat === 'rupture') L.push({ art: v.art, niveau: 'rupture', msg: 'Rupture de ' + v.nom + ' : la production s\'arrête' + (v.prochaine ? ' ; prochaine livraison dans ' + v.prochaine.jours + ' j.' : ' ; rien en route.') })
      else if (v.etat === 'critique') L.push({ art: v.art, niveau: 'critique', msg: v.nom + ' sous le stock de sécurité : ' + n0(v.niveau) + ' ' + u + (v.couverture != null ? ' (' + Math.round(v.couverture) + ' j de couverture)' : '') })
      else if (v.etat === 'bas') L.push({ art: v.art, niveau: 'bas', msg: v.nom + ' sous le point de commande (' + n0(v.pc) + ' ' + u + ')' })
      else if (v.etat === 'surstock') L.push({ art: v.art, niveau: 'surstock', msg: v.nom + ' dépasse la capacité de stockage' })
      const f = fournisseurParDefaut(s, v.art)
      if (f && f.local) {
        const suiv = f.saison[(calMois(s) + 1) % 12]
        if (suiv < 0.6 && f.saison[calMois(s)] >= 0.6) L.push({ art: v.art, niveau: 'saison', msg: 'Récolte basse de ' + v.nom + ' dès ' + MOIS[(calMois(s) + 1) % 12] + ' (offre à ' + Math.round(suiv * 100) + ' %, livraisons plus longues) : dans ' + (JOURS - s.d) + ' jours.' })
      }
      const e = evenAnnonce(s, v.art)
      if (e) L.push({ art: v.art, niveau: 'penurie', msg: 'Pénurie annoncée sur ' + v.nom + ' dans ' + (e.debut - s.t) + ' jours : offre à ' + Math.round(e.dispo * 100) + ' % pendant ' + (e.fin - e.debut) + ' jours.' })
      else if (evActif(s, v.art)) L.push({ art: v.art, niveau: 'penurie', msg: 'Pénurie en cours sur ' + v.nom + ' (offre à ' + Math.round(evActif(s, v.art).dispo * 100) + ' %), prix spot en hausse.' })
    }
    const ordre = { rupture: 0, critique: 1, penurie: 2, saison: 3, bas: 4, surstock: 5 }
    return L.sort((x, y) => ordre[x.niveau] - ordre[y.niveau])
  }
  /** bilan mensuel (ligne du dernier mois clos, ou du mois en cours si aucun) */
  const bilan = (s) => s.hist.length ? s.hist[s.hist.length - 1] : Object.assign({ nom: nomMois(s), en_cours: true }, (() => { const T = totaux(s.mois); return { achats: T.achats, realise: T.realise, prevu: T.prevu, ecart: T.realise - T.prevu, possession: T.poss, penalites: T.pen, jRupt: T.jRupt, nUrg: T.nUrg, ppv: T.ppv } })())

  /* ================== exemples prêts à l'emploi ================== */
  /** plasturgie : naphta → (granuleuse) résine → (presses) pièces. opt = { perDay (pièces/jour), kgPiece, seed, startMonth } */
  function exemplePlasturgie(opt) {
    opt = opt || {}
    const perDay = opt.perDay || 9000, kg = opt.kgPiece || 0.35, rend = 1.08
    return creer({
      articles: [{ preset: 'petrole', cj: Math.round(perDay * kg * rend) }, { preset: 'resine', cj: Math.round(perDay * kg) }],
      recettes: { resine: { nom: 'Granulés (granuleuse)', in: { naphta: rend } }, piece: { nom: 'Pièce injectée', final: true, in: { resine: kg } } },
    }, opt)
  }
  /** caoutchouc : récolte basse de février à mai, délai 10 jours, import +35 %. opt = { perDay (pièces/jour), kgPiece, seed, startMonth } */
  function exempleCaoutchouc(opt) {
    opt = opt || {}
    const perDay = opt.perDay || 2000, kg = opt.kgPiece || 0.4
    return creer({ articles: [{ preset: 'caoutchouc', cj: Math.round(perDay * kg) }], recettes: { joint: { nom: 'Pièce en caoutchouc', final: true, in: { caoutchouc: kg } } } }, opt)
  }

  FS.Appro = { JOURS, MOIS, PARAMS, PRESETS, creer, ajouterArticle, ajouterFournisseur, ajouterRecette, jour, finMois, commander, devis, comparer, signer, resilier, reglerStock, ajusterStock,
    fournisseurParDefaut, pointCommande, suggerer, flux, vue, ecart, previsions, alertes, bilan, valeurStocks, enRoute, dispoFour, prixFour, exemplePlasturgie, exempleCaoutchouc, nomMois: (s) => nomMois(s) }
})(typeof globalThis !== 'undefined' ? globalThis : window)
