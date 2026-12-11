/*
 * Usine 3D : modeles 3D du jeu (fichiers .glb fabriques a part, voir assets/).
 *
 * Chargeur GLB MINIMAL maison, sans GLTFLoader ni aucune dependance : en-tete GLB, JSON, tampon binaire, puis
 * positions, normales, indices, couleur de base de la matiere (baseColorFactor), plusieurs maillages et
 * transformations de noeud simples (matrice ou translation / rotation / echelle).
 *
 *   FS.Assets3D.registre            id -> .glb en base64 (rempli par build.mjs)
 *   FS.Assets3D.mesh(id, opts)      THREE.Group pose sur le sol (y = 0), centre en x et z, mis a l'echelle
 *   FS.Assets3D.geometrie(id, opts) une seule THREE.BufferGeometry avec couleurs par sommet (pour THREE.InstancedMesh)
 *   FS.Assets3D.parse(octets)       partie pure, testable sous Node : { prims, min, max }
 *     opts = { taille: plus grande dimension voulue en unites du jeu (1 par defaut), couleur: remplace la couleur de
 *              la matiere dominante (celle dont la boite englobante est la plus grande) }
 * Tolerant : id inconnu ou fichier illisible -> null (le jeu garde alors son dessin actuel), jamais d'exception.
 */
;(function (root) {
  'use strict'
  const FS = (root.FactorySkill = root.FactorySkill || {})
  const A = (FS.Assets3D = FS.Assets3D || {})
  A.registre = A.registre || {}
  A.erreurs = {}

  /* ------------------------------------------------------------------ partie pure */
  const octets = (b64) => {
    const s = (root.atob || ((x) => Buffer.from(x, 'base64').toString('binary')))(b64)
    const u = new Uint8Array(s.length)
    for (let i = 0; i < s.length; i++) u[i] = s.charCodeAt(i)
    return u
  }
  A.octets = octets

  const TAILLE = { 5120: 1, 5121: 1, 5122: 2, 5123: 2, 5125: 4, 5126: 4 }
  const NB = { SCALAR: 1, VEC2: 2, VEC3: 3, VEC4: 4 }

  /** lit un accessoire en tableau plat (Float32Array pour les reels et les entiers normalises, Uint32Array sinon) */
  function lire(j, bin, i) {
    const a = j.accessors[i]
    if (a.sparse) throw new Error('accessoire creux non gere')
    const n = NB[a.type], ct = a.componentType, sz = TAILLE[ct]
    const flottant = ct === 5126 || a.normalized
    const out = flottant ? new Float32Array(a.count * n) : new Uint32Array(a.count * n)
    if (a.bufferView == null) return out
    const bv = j.bufferViews[a.bufferView]
    const dv = new DataView(bin.buffer, bin.byteOffset + (bv.byteOffset || 0) + (a.byteOffset || 0), bin.byteLength - (bv.byteOffset || 0) - (a.byteOffset || 0))
    const pas = bv.byteStride || n * sz
    for (let k = 0; k < a.count; k++) {
      for (let c = 0; c < n; c++) {
        const o = k * pas + c * sz
        let v
        switch (ct) {
          case 5126: v = dv.getFloat32(o, true); break
          case 5125: v = dv.getUint32(o, true); break
          case 5123: v = dv.getUint16(o, true); if (a.normalized) v /= 65535; break
          case 5122: v = dv.getInt16(o, true); if (a.normalized) v = Math.max(v / 32767, -1); break
          case 5121: v = dv.getUint8(o); if (a.normalized) v /= 255; break
          case 5120: v = dv.getInt8(o); if (a.normalized) v = Math.max(v / 127, -1); break
          default: throw new Error('type de composante inconnu ' + ct)
        }
        out[k * n + c] = v
      }
    }
    return out
  }

  // matrices 4x4 en colonnes (comme glTF)
  const ID = () => [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1]
  function mul(a, b) {
    const o = new Array(16)
    for (let c = 0; c < 4; c++) for (let r = 0; r < 4; r++) o[c * 4 + r] = a[r] * b[c * 4] + a[4 + r] * b[c * 4 + 1] + a[8 + r] * b[c * 4 + 2] + a[12 + r] * b[c * 4 + 3]
    return o
  }
  function locale(n) {
    if (n.matrix) return n.matrix.slice()
    const t = n.translation || [0, 0, 0], q = n.rotation || [0, 0, 0, 1], s = n.scale || [1, 1, 1]
    const [x, y, z, w] = q
    const r = [
      1 - 2 * (y * y + z * z), 2 * (x * y + z * w), 2 * (x * z - y * w), 0,
      2 * (x * y - z * w), 1 - 2 * (x * x + z * z), 2 * (y * z + x * w), 0,
      2 * (x * z + y * w), 2 * (y * z - x * w), 1 - 2 * (x * x + y * y), 0,
      0, 0, 0, 1,
    ]
    for (let c = 0; c < 3; c++) for (let k = 0; k < 3; k++) r[c * 4 + k] *= s[c]
    r[12] = t[0]; r[13] = t[1]; r[14] = t[2]
    return r
  }

  /**
   * Analyse un .glb (Uint8Array ou ArrayBuffer). Rend { prims, min, max } ou leve une erreur.
   * prims[i] = { nom, pos: Float32Array (monde), nor: Float32Array (monde, normalisees), idx: Uint32Array,
   *              couleur: [r, g, b] lineaires, alpha, rugosite, metal, vol: volume de la boite englobante }
   */
  A.parse = function (donnees) {
    const u8 = donnees instanceof Uint8Array ? donnees : new Uint8Array(donnees)
    const dv = new DataView(u8.buffer, u8.byteOffset, u8.byteLength)
    if (u8.byteLength < 20 || dv.getUint32(0, true) !== 0x46546c67) throw new Error('pas un fichier glb')
    if (dv.getUint32(4, true) !== 2) throw new Error('glb version 2 attendue')
    let j = null, bin = null
    for (let o = 12; o + 8 <= Math.min(u8.byteLength, dv.getUint32(8, true)); ) {
      const len = dv.getUint32(o, true), type = dv.getUint32(o + 4, true)
      const corps = u8.subarray(o + 8, o + 8 + len)
      if (type === 0x4e4f534a) j = JSON.parse(new TextDecoder('utf-8').decode(corps))
      else if (type === 0x004e4942 && !bin) bin = corps
      o += 8 + len
    }
    if (!j || !bin) throw new Error('glb incomplet')
    const prims = []
    const MIN = [Infinity, Infinity, Infinity], MAX = [-Infinity, -Infinity, -Infinity]
    const visites = new Set()
    const visiter = (i, parent) => {
      if (visites.has(i) || visites.size > 16384) return
      visites.add(i)
      const n = j.nodes[i]
      const m = mul(parent, locale(n))
      if (n.mesh != null) for (const p of j.meshes[n.mesh].primitives) if (p.mode == null || p.mode === 4) ajouter(p, m, n.name || j.meshes[n.mesh].name || '')
      for (const c of n.children || []) visiter(c, m)
    }
    const ajouter = (p, m, nom) => {
      const pos = lire(j, bin, p.attributes.POSITION)
      const nv = pos.length / 3
      let nor = p.attributes.NORMAL != null ? lire(j, bin, p.attributes.NORMAL) : null
      let idx = p.indices != null ? lire(j, bin, p.indices) : Uint32Array.from({ length: nv }, (_, k) => k)
      const lo = [Infinity, Infinity, Infinity], hi = [-Infinity, -Infinity, -Infinity]
      for (let k = 0; k < nv; k++) {
        const x = pos[k * 3], y = pos[k * 3 + 1], z = pos[k * 3 + 2]
        const X = m[0] * x + m[4] * y + m[8] * z + m[12], Y = m[1] * x + m[5] * y + m[9] * z + m[13], Z = m[2] * x + m[6] * y + m[10] * z + m[14]
        pos[k * 3] = X; pos[k * 3 + 1] = Y; pos[k * 3 + 2] = Z
        if (X < lo[0]) lo[0] = X; if (X > hi[0]) hi[0] = X
        if (Y < lo[1]) lo[1] = Y; if (Y > hi[1]) hi[1] = Y
        if (Z < lo[2]) lo[2] = Z; if (Z > hi[2]) hi[2] = Z
        if (nor) {
          const a = nor[k * 3], b = nor[k * 3 + 1], c = nor[k * 3 + 2]
          let X2 = m[0] * a + m[4] * b + m[8] * c, Y2 = m[1] * a + m[5] * b + m[9] * c, Z2 = m[2] * a + m[6] * b + m[10] * c
          const l = Math.hypot(X2, Y2, Z2) || 1
          nor[k * 3] = X2 / l; nor[k * 3 + 1] = Y2 / l; nor[k * 3 + 2] = Z2 / l
        }
      }
      for (let c = 0; c < 3; c++) { MIN[c] = Math.min(MIN[c], lo[c]); MAX[c] = Math.max(MAX[c], hi[c]) }
      // matrice a determinant negatif (miroir) : on retourne l'ordre des sommets des triangles
      const det = m[0] * (m[5] * m[10] - m[9] * m[6]) - m[4] * (m[1] * m[10] - m[9] * m[2]) + m[8] * (m[1] * m[6] - m[5] * m[2])
      if (det < 0) for (let k = 0; k + 2 < idx.length; k += 3) { const t = idx[k + 1]; idx[k + 1] = idx[k + 2]; idx[k + 2] = t }
      const mat = (p.material != null && j.materials && j.materials[p.material]) || {}
      const pbr = mat.pbrMetallicRoughness || {}
      const bc = pbr.baseColorFactor || [1, 1, 1, 1]
      prims.push({
        nom: nom || mat.name || '', pos, nor, idx,
        couleur: [bc[0], bc[1], bc[2]], alpha: bc[3] == null ? 1 : bc[3],
        rugosite: pbr.roughnessFactor == null ? 0.6 : pbr.roughnessFactor, metal: pbr.metallicFactor == null ? 0 : pbr.metallicFactor,
        vol: (hi[0] - lo[0]) * (hi[1] - lo[1]) * (hi[2] - lo[2]),
      })
    }
    const sc = j.scenes && j.scenes[j.scene || 0]
    let racines = sc && sc.nodes
    if (!racines) { const fils = new Set(); j.nodes.forEach((n) => (n.children || []).forEach((c) => fils.add(c))); racines = j.nodes.map((_, i) => i).filter((i) => !fils.has(i)) }
    for (const r of racines) visiter(r, ID())
    if (!prims.length) throw new Error('aucun maillage')
    // normales absentes : normales de face (sommets non partages)
    for (const p of prims) if (!p.nor) { p.nor = normalesFaces(p); }
    return { prims, min: MIN, max: MAX }
  }

  // sans normales dans le fichier : on deplie les triangles et on met la normale de chaque face
  function normalesFaces(p) {
    const nv = p.pos.length / 3
    const nor = new Float32Array(nv * 3)
    for (let k = 0; k + 2 < p.idx.length; k += 3) {
      const a = p.idx[k] * 3, b = p.idx[k + 1] * 3, c = p.idx[k + 2] * 3
      const ux = p.pos[b] - p.pos[a], uy = p.pos[b + 1] - p.pos[a + 1], uz = p.pos[b + 2] - p.pos[a + 2]
      const vx = p.pos[c] - p.pos[a], vy = p.pos[c + 1] - p.pos[a + 1], vz = p.pos[c + 2] - p.pos[a + 2]
      const x = uy * vz - uz * vy, y = uz * vx - ux * vz, z = ux * vy - uy * vx
      for (const s of [a, b, c]) { nor[s] += x; nor[s + 1] += y; nor[s + 2] += z }
    }
    for (let k = 0; k < nv; k++) { const l = Math.hypot(nor[k * 3], nor[k * 3 + 1], nor[k * 3 + 2]) || 1; nor[k * 3] /= l; nor[k * 3 + 1] /= l; nor[k * 3 + 2] /= l }
    return nor
  }

  /** Echelle et decalage pour poser le modele sur le sol : centre en x et z, y minimal a 0, plus grande dimension = taille */
  A.cadrage = function (parse, taille) {
    const ext = [parse.max[0] - parse.min[0], parse.max[1] - parse.min[1], parse.max[2] - parse.min[2]]
    const s = (taille > 0 ? taille : 1) / (Math.max(ext[0], ext[1], ext[2]) || 1)
    return { s, dx: -(parse.min[0] + parse.max[0]) / 2, dy: -parse.min[1], dz: -(parse.min[2] + parse.max[2]) / 2 }
  }
  A.dominante = (parse) => parse.prims.reduce((b, p, i, t) => (p.vol > t[b].vol ? i : b), 0)

  /* ------------------------------------------------------------------ cache et partie THREE */
  const analyses = {}
  const geos = {}
  function analyse(id) {
    if (id in analyses) return analyses[id]
    let r = null
    try {
      const b64 = A.registre[id]
      if (b64) r = A.parse(octets(b64))
    } catch (e) { A.erreurs[id] = String(e && e.message || e); r = null }
    analyses[id] = r
    return r
  }
  A.existe = (id) => !!analyse(id)

  /** geometries (une par matiere) deja cadrees ; cache par id et taille */
  function geometries(id, taille) {
    const T = root.THREE, an = analyse(id)
    if (!T || !an) return null
    const cle = id + '|' + taille
    if (geos[cle]) return geos[cle]
    const c = A.cadrage(an, taille)
    const liste = an.prims.map((p) => {
      const g = new T.BufferGeometry()
      const pos = new Float32Array(p.pos.length)
      for (let k = 0; k < p.pos.length; k += 3) {
        pos[k] = (p.pos[k] + c.dx) * c.s; pos[k + 1] = (p.pos[k + 1] + c.dy) * c.s; pos[k + 2] = (p.pos[k + 2] + c.dz) * c.s
      }
      g.setAttribute('position', new T.BufferAttribute(pos, 3))
      g.setAttribute('normal', new T.BufferAttribute(p.nor, 3))
      g.setIndex(new T.BufferAttribute(pos.length / 3 > 65535 ? new Uint32Array(p.idx) : new Uint16Array(p.idx), 1))
      g.computeBoundingSphere()
      return g
    })
    return (geos[cle] = liste)
  }

  const matieres = {}
  const nombre = (v, d) => (typeof v === 'number' && v > 0 ? v : d)

  /** THREE.Group pose sur le sol, ou null */
  A.mesh = function (id, opts) {
    try {
      const T = root.THREE, o = opts || {}
      const taille = nombre(o.taille, 1)
      const liste = geometries(id, taille)
      if (!liste) return null
      const an = analyse(id), dom = A.dominante(an)
      const g = new T.Group()
      g.name = 'assets3d:' + id
      an.prims.forEach((p, i) => {
        const ck = id + '|' + i + '|' + (i === dom && o.couleur != null ? o.couleur : '')
        let m = matieres[ck]
        if (!m) {
          m = matieres[ck] = new T.MeshStandardMaterial({ roughness: p.rugosite, metalness: p.metal })
          if (i === dom && o.couleur != null) m.color.set(o.couleur)
          else m.color.setRGB(p.couleur[0], p.couleur[1], p.couleur[2])
          if (p.alpha < 0.99) { m.transparent = true; m.opacity = p.alpha; m.depthWrite = false }
        }
        const me = new T.Mesh(liste[i], m)
        me.castShadow = p.alpha >= 0.99
        me.receiveShadow = true
        g.add(me)
      })
      return g
    } catch (e) { A.erreurs[id] = String(e && e.message || e); return null }
  }

  /** une seule BufferGeometry (couleurs par sommet, a utiliser avec un materiau { vertexColors: true }), ou null */
  const fondues = {}
  A.geometrie = function (id, opts) {
    try {
      const T = root.THREE, o = opts || {}
      const taille = nombre(o.taille, 1)
      const cle = id + '|' + taille + '|' + (o.couleur == null ? '' : o.couleur)
      if (fondues[cle]) return fondues[cle]
      const liste = geometries(id, taille)
      if (!liste) return null
      const an = analyse(id), dom = A.dominante(an)
      let nv = 0, ni = 0
      liste.forEach((g) => { nv += g.attributes.position.count; ni += g.index.count })
      const pos = new Float32Array(nv * 3), nor = new Float32Array(nv * 3), col = new Float32Array(nv * 3), idx = new Uint32Array(ni)
      let v0 = 0, i0 = 0
      liste.forEach((g, i) => {
        const n = g.attributes.position.count
        pos.set(g.attributes.position.array, v0 * 3); nor.set(g.attributes.normal.array, v0 * 3)
        let rgb = an.prims[i].couleur
        if (i === dom && o.couleur != null) { const c = new T.Color(o.couleur); rgb = [c.r, c.g, c.b] }
        for (let k = 0; k < n; k++) { col[(v0 + k) * 3] = rgb[0]; col[(v0 + k) * 3 + 1] = rgb[1]; col[(v0 + k) * 3 + 2] = rgb[2] }
        for (let k = 0; k < g.index.count; k++) idx[i0 + k] = g.index.array[k] + v0
        v0 += n; i0 += g.index.count
      })
      const geo = new T.BufferGeometry()
      geo.setAttribute('position', new T.BufferAttribute(pos, 3))
      geo.setAttribute('normal', new T.BufferAttribute(nor, 3))
      geo.setAttribute('color', new T.BufferAttribute(col, 3))
      geo.setIndex(new T.BufferAttribute(idx, 1))
      geo.computeBoundingSphere()
      return (fondues[cle] = geo)
    } catch (e) { A.erreurs[id] = String(e && e.message || e); return null }
  }
})(typeof globalThis !== 'undefined' ? globalThis : window)
