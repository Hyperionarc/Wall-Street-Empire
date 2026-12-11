#!/usr/bin/env node
// Fabrique les modeles 3D du jeu : assets/src/*.sc (NOS scripts de modelisation, texte) -> assets/glb/*.glb.
//   SCULTA_BIN=/chemin/vers/sculta node tools/usine3d/assets/fabriquer.mjs [id ...]
//   RENDUS=/dossier  : ecrit aussi une image de controle par modele (non versionnee).
// Sculta (GPL-3.0) n'est qu'un ATELIER : son code, son binaire et son wasm ne doivent jamais entrer dans le depot
// ni dans dist/. Seuls nos scripts et les .glb produits sont versionnes. Aucune police ni matiere fournie par Sculta.
// Sans SCULTA_BIN (ou si le binaire est absent), on garde les .glb deja fabriques et on sort sans erreur.
import fs from 'node:fs'
import path from 'node:path'
import { spawnSync } from 'node:child_process'
import { fileURLToPath } from 'node:url'
const here = path.dirname(fileURLToPath(import.meta.url))
const LIMITE = 30 * 1024
const bin = process.env.SCULTA_BIN
if (!bin || !fs.existsSync(bin)) {
  console.log('SCULTA_BIN absent : on garde les .glb deja fabriques (assets/glb).')
  process.exit(0)
}
const rendus = process.env.RENDUS
if (rendus) fs.mkdirSync(rendus, { recursive: true })
fs.mkdirSync(path.join(here, 'glb'), { recursive: true })
const ids = (process.argv.length > 2 ? process.argv.slice(2) : fs.readdirSync(path.join(here, 'src')).filter((f) => f.endsWith('.sc')).map((f) => f.slice(0, -3))).sort()

// Allege le .glb : JSON compact sans les notes internes de l'outil, normales ecrites en octets normalises (12 -> 4 octets
// par sommet), un tampon par accessoire, alignement a 4 octets. Le chargeur du jeu lit ces octets normalises.
function alleger(buf) {
  const jl = buf.readUInt32LE(12)
  const j = JSON.parse(buf.subarray(20, 20 + jl).toString('utf8'))
  const bl = buf.readUInt32LE(20 + jl)
  const data = buf.subarray(28 + jl, 28 + jl + bl)
  j.asset = { version: '2.0', generator: 'usine3d assets/fabriquer.mjs' } // on ne garde aucune marque de l'atelier dans le fichier livre
  for (const n of j.nodes || []) delete n.extras
  const normales = new Set()
  for (const m of j.meshes || []) for (const p of m.primitives) if (p.attributes.NORMAL != null) normales.add(p.attributes.NORMAL)
  const parts = [], vues = []
  let off = 0
  j.accessors.forEach((a, i) => {
    const bv = j.bufferViews[a.bufferView]
    const n = { SCALAR: 1, VEC3: 3 }[a.type]
    const src = data.subarray((bv.byteOffset || 0) + (a.byteOffset || 0), (bv.byteOffset || 0) + (a.byteOffset || 0) + a.count * n * (a.componentType === 5123 ? 2 : 4))
    let out
    let view = { buffer: 0, byteOffset: off, target: bv.target }
    if (normales.has(i)) {
      out = Buffer.alloc(a.count * 4)
      for (let k = 0; k < a.count; k++) for (let c = 0; c < 3; c++) out.writeInt8(Math.max(-127, Math.min(127, Math.round(src.readFloatLE((k * 3 + c) * 4) * 127))), k * 4 + c)
      a.componentType = 5120; a.normalized = true; view.byteStride = 4
    } else out = Buffer.from(src)
    if (out.length % 4) out = Buffer.concat([out, Buffer.alloc(4 - (out.length % 4))])
    view.byteLength = out.length
    delete a.min; delete a.max; delete a.byteOffset
    a.bufferView = vues.length; vues.push(view); parts.push(out); off += out.length
  })
  j.bufferViews = vues
  const bin = Buffer.concat(parts)
  j.buffers = [{ byteLength: bin.length }]
  let js = Buffer.from(JSON.stringify(j), 'utf8')
  js = Buffer.concat([js, Buffer.alloc((4 - (js.length % 4)) % 4, 0x20)])
  const head = Buffer.alloc(20)
  head.write('glTF', 0, 'latin1'); head.writeUInt32LE(2, 4); head.writeUInt32LE(12 + 8 + js.length + 8 + bin.length, 8)
  head.writeUInt32LE(js.length, 12); head.write('JSON', 16, 'latin1')
  const bh = Buffer.alloc(8); bh.writeUInt32LE(bin.length, 0); bh.write('BIN\0', 4, 'latin1')
  return Buffer.concat([head, js, bh, bin])
}

let echec = 0
for (const id of ids) {
  const src = path.join(here, 'src', id + '.sc')
  if (!fs.existsSync(src)) { console.log('ABSENT', src); echec++; continue }
  const tmp = path.join(fs.mkdtempSync(path.join(process.env.TMPDIR || '/tmp', 'fab-')), id + '.glb')
  const args = ['eval', '--strict', '--scene', '--out', tmp]
  if (rendus) args.push('--render', path.join(rendus, id + '.png'), '--view', 'iso', '--size', '480')
  const r = spawnSync(bin, args, { input: fs.readFileSync(src), encoding: 'utf8' })
  if (r.status !== 0 || !fs.existsSync(tmp)) { console.log('ECHEC', id, (r.stdout || '') + (r.stderr || '')); echec++; continue }
  const out = alleger(fs.readFileSync(tmp))
  fs.writeFileSync(path.join(here, 'glb', id + '.glb'), out)
  const ko = (out.length / 1024).toFixed(1)
  console.log((out.length > LIMITE ? 'TROP GROS ' : 'ok        ') + id.padEnd(12) + ko + ' Ko')
  if (out.length > LIMITE) echec++
}
process.exit(echec ? 1 : 0)
