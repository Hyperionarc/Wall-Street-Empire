// node tools/usine3d/test_assets3d.mjs : controle le chargeur GLB maison (engine/runtime/assets3d.js) sur les vrais .glb de assets/glb
// (nombre de sommets et d'indices coherents, boite englobante, couleurs, cadrage au sol) puis, avec THREE, le Group et la geometrie fusionnee.
import fs from 'node:fs'; import vm from 'node:vm'; import path from 'node:path'; import { fileURLToPath } from 'node:url'
const here = path.dirname(fileURLToPath(import.meta.url))
const ctx = { console, atob, TextDecoder }; ctx.globalThis = ctx; ctx.window = ctx; ctx.self = ctx; vm.createContext(ctx)
vm.runInContext(fs.readFileSync(path.join(here, 'engine/vendor/three.bundle.js'), 'utf8'), ctx)
vm.runInContext(fs.readFileSync(path.join(here, 'engine/runtime/assets3d.js'), 'utf8'), ctx)
const A = ctx.FactorySkill.Assets3D, T = ctx.THREE
let ok = true; const check = (c, m, x) => { console.log(c ? 'OK  ' : 'ECHEC', m, x === undefined ? '' : x); if (!c) ok = false }

const dossier = path.join(here, 'assets/glb')
const fichiers = fs.existsSync(dossier) ? fs.readdirSync(dossier).filter((f) => f.endsWith('.glb')).sort() : []
check(fichiers.length >= 8, 'au moins 8 modeles .glb fabriques', fichiers.length)

for (const f of fichiers) {
  const id = f.slice(0, -4)
  const buf = fs.readFileSync(path.join(dossier, f))
  // lecture independante du JSON pour comparer les comptes
  const jl = buf.readUInt32LE(12); const j = JSON.parse(buf.subarray(20, 20 + jl).toString('utf8'))
  let attV = 0, attI = 0
  for (const m of j.meshes) for (const p of m.primitives) { attV += j.accessors[p.attributes.POSITION].count; attI += j.accessors[p.indices].count }
  let r, err = ''
  try { r = A.parse(new Uint8Array(buf)) } catch (e) { err = e.message }
  check(!!r, `${id} : parse`, err)
  if (!r) continue
  const nv = r.prims.reduce((s, p) => s + p.pos.length / 3, 0), ni = r.prims.reduce((s, p) => s + p.idx.length, 0)
  check(nv === attV && ni === attI && ni % 3 === 0, `${id} : sommets et indices coherents`, `${nv} sommets, ${ni / 3} triangles`)
  check(r.prims.every((p) => p.idx.every((k) => k < p.pos.length / 3) && p.nor.length === p.pos.length), `${id} : indices dans les bornes, une normale par sommet`)
  check(r.prims.every((p) => p.pos.every(Number.isFinite) && p.nor.every((v) => Math.abs(v) <= 1.001)), `${id} : valeurs finies, normales unitaires`)
  check(r.prims.every((p) => p.couleur.every((c) => c >= 0 && c <= 1)) && r.prims.length === j.materials.length, `${id} : une couleur de base par matiere`, r.prims.length + ' matieres')
  check(buf.length < 30 * 1024, `${id} : moins de 30 Ko`, (buf.length / 1024).toFixed(1) + ' Ko')
  // cadrage : centre en x et z, pose sur y = 0, plus grande dimension = taille
  const c = A.cadrage(r, 0.6)
  const ext = [r.max[0] - r.min[0], r.max[1] - r.min[1], r.max[2] - r.min[2]]
  check(Math.abs(Math.max(...ext) * c.s - 0.6) < 1e-6 && Math.abs((r.min[1] + c.dy)) < 1e-9, `${id} : cadrage au sol, taille 0,6`)
  // avec THREE
  ctx.FactorySkill.Assets3D.registre[id] = buf.toString('base64')
  const g = A.mesh(id, { taille: 0.6 })
  check(!!g && g.isGroup && g.children.length === r.prims.length, `${id} : mesh() rend un Group`, g && g.children.length + ' maillages')
  if (g) {
    const b = new T.Box3().setFromObject(g)
    const s = b.getSize(new T.Vector3()), ctr = b.getCenter(new T.Vector3())
    check(Math.abs(Math.max(s.x, s.y, s.z) - 0.6) < 1e-4 && Math.abs(b.min.y) < 1e-4 && Math.abs(ctr.x) < 1e-4 && Math.abs(ctr.z) < 1e-4, `${id} : Group pose sur le sol, centre, taille 0,6`, [s.x, s.y, s.z].map((v) => v.toFixed(2)).join(' x '))
  }
  const geo = A.geometrie(id, { taille: 0.5 })
  check(!!geo && geo.attributes.color.count === geo.attributes.position.count && geo.index.count === ni, `${id} : geometrie() fusionnee avec couleurs par sommet`)
  check(A.geometrie(id, { taille: 0.5 }) === geo, `${id} : geometrie en cache`)
}

// couleur imposee : change la matiere dominante seulement
{
  const id = 'boitier'
  if (A.registre[id]) {
    const a = A.geometrie(id, { taille: 1 }), b = A.geometrie(id, { taille: 1, couleur: '#ff0000' })
    let diff = 0; for (let k = 0; k < a.attributes.color.count; k++) if (a.attributes.color.getX(k) !== b.attributes.color.getX(k)) diff++
    check(diff > 0 && diff < a.attributes.color.count, 'couleur imposee : seule la matiere dominante change', diff + ' sommets')
  }
}

// tolerance : id inconnu, base64 invalide, fichier tronque, mauvais en-tete -> null, jamais d'exception
check(A.mesh('nexiste-pas') === null && A.geometrie('nexiste-pas') === null, 'id inconnu : null')
A.registre.casse = '!!!pas du base64!!!'
check(A.mesh('casse') === null, 'base64 invalide : null')
A.registre.court = Buffer.from('glTF\u0002\0\0\0').toString('base64')
check(A.mesh('court') === null && A.geometrie('court') === null, 'glb tronque : null')
A.registre.mauvais = Buffer.from('ceci n est pas un glb du tout, juste du texte').toString('base64')
check(A.mesh('mauvais') === null && !A.existe('mauvais'), 'mauvais en-tete : null')
check(Object.keys(A.erreurs).length >= 2, 'les erreurs sont notees dans FS.Assets3D.erreurs', Object.keys(A.erreurs).join(','))

// matrice de noeud : un glb synthetique avec une translation et une echelle
{
  const pos = new Float32Array([0, 0, 0, 1, 0, 0, 0, 1, 0]), nor = new Float32Array([0, 0, 1, 0, 0, 1, 0, 0, 1]), idx = new Uint16Array([0, 1, 2, 0])
  const bin = Buffer.concat([Buffer.from(pos.buffer), Buffer.from(nor.buffer), Buffer.from(idx.buffer)])
  const json = { asset: { version: '2.0' }, scene: 0, scenes: [{ nodes: [0] }],
    nodes: [{ children: [1], translation: [10, 0, 0] }, { mesh: 0, scale: [2, 2, 2] }],
    meshes: [{ primitives: [{ attributes: { POSITION: 0, NORMAL: 1 }, indices: 2, material: 0 }] }],
    materials: [{ pbrMetallicRoughness: { baseColorFactor: [0.2, 0.4, 0.6, 1] } }],
    accessors: [{ bufferView: 0, componentType: 5126, count: 3, type: 'VEC3' }, { bufferView: 1, componentType: 5126, count: 3, type: 'VEC3' }, { bufferView: 2, componentType: 5123, count: 3, type: 'SCALAR' }],
    bufferViews: [{ buffer: 0, byteOffset: 0, byteLength: 36 }, { buffer: 0, byteOffset: 36, byteLength: 36 }, { buffer: 0, byteOffset: 72, byteLength: 6 }], buffers: [{ byteLength: bin.length }] }
  let js = Buffer.from(JSON.stringify(json)); js = Buffer.concat([js, Buffer.alloc((4 - (js.length % 4)) % 4, 0x20)])
  const b2 = Buffer.concat([bin, Buffer.alloc((4 - (bin.length % 4)) % 4)])
  const h = Buffer.alloc(12); h.write('glTF', 0); h.writeUInt32LE(2, 4); h.writeUInt32LE(12 + 8 + js.length + 8 + b2.length, 8)
  const c1 = Buffer.alloc(8); c1.writeUInt32LE(js.length, 0); c1.write('JSON', 4)
  const c2 = Buffer.alloc(8); c2.writeUInt32LE(b2.length, 0); c2.write('BIN\0', 4)
  const r = A.parse(new Uint8Array(Buffer.concat([h, c1, js, c2, b2])))
  const p = r.prims[0]
  check(Array.from(p.pos).join() === '10,0,0,12,0,0,10,2,0' && Math.abs(p.couleur[2] - 0.6) < 1e-6 && r.max[0] === 12, 'noeuds imbriques : translation et echelle appliquees, couleur lue', Array.from(p.pos).join(','))
}

console.log(ok ? '\nTOUT EST OK' : '\nECHECS'); process.exit(ok ? 0 : 1)
