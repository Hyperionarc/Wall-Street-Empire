#!/usr/bin/env node
// node tools/usine3d/build.mjs [sortie.html]
// Une seule page autonome : moteur 3D + simulation + les 7 organisations d'usine (presets/*.js) + les modeles 3D (assets/glb/*.glb en base64).
// Choix de l'organisation par l'URL : ?preset=alimentaire|liquides|textile|mecanique|electronique|bois|plasturgie
// Moteur : Factory Skill (MIT, AirsupHQ/factory-skill), voir LICENSE-factory-skill.txt.
import fs from 'node:fs'
import path from 'node:path'
import { fileURLToPath } from 'node:url'
const here = path.dirname(fileURLToPath(import.meta.url))
const read = (p) => fs.readFileSync(path.join(here, p), 'utf8')
const js = (s) => s.replace(/<\/script/gi, '<\\/script')
const ids = fs.readdirSync(path.join(here, 'presets')).filter((f) => f.endsWith('.js')).map((f) => f.slice(0, -3)).sort()
// modeles 3D fabriques a part (assets/glb/*.glb, produits par NOS scripts assets/src/*.sc) : embarques en base64 dans FS.Assets3D.registre
const glbDir = path.join(here, 'assets/glb')
const glbs = fs.existsSync(glbDir) ? fs.readdirSync(glbDir).filter((f) => f.endsWith('.glb')).sort() : []
const registre = glbs.map((f) => `r[${JSON.stringify(f.slice(0, -4))}]=${JSON.stringify(fs.readFileSync(path.join(glbDir, f)).toString('base64'))};`).join('\n')
const presets = ids.map((id) => `/* preset ${id} */\n` + read(`presets/${id}.js`)).join('\n')
const html = `<!doctype html>
<html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Usine 3D</title><style>${read('engine/runtime/hud.css')}${read('engine/runtime/gestion.css')}${read('engine/runtime/appro_ui.css')}${read('engine/runtime/atelier.css')}${read('engine/runtime/juice.css')}</style></head><body>
<script>${js(read('engine/vendor/three.bundle.js'))}</script>
<script>${js(read('engine/runtime/des.js'))}</script>
<script>${js(read('engine/runtime/look.js'))}</script>
<script>${js(read('engine/runtime/assets3d.js'))}</script>
<script>(function(){var r=FactorySkill.Assets3D.registre;\n${registre}\n})()</script>
<script>${js(read('engine/runtime/kit.js'))}</script>
<script>${js(read('engine/runtime/world.js'))}</script>
<script>${js(read('engine/runtime/app.js'))}</script>
<script>${js(read('engine/runtime/carnet.js'))}</script>
<script>${js(read('engine/runtime/atelier.js'))}</script>
<script>${js(read('engine/runtime/appro.js'))}</script>
<script>${js(read('engine/runtime/bureau.js'))}</script>
<script>${js(read('engine/runtime/gestion.js'))}</script>
<script>${js(read('engine/runtime/appro_ui.js'))}</script>
<script>${js(read('engine/runtime/juice.js'))}</script>
<script>
(function () {
  var reg = {}, real = FactorySkill.define
  FactorySkill.define = function (s) { reg[s.id] = s }
  window.USINE_PRESETS = reg
${js(presets)}
  FactorySkill.define = real
  var q = new URLSearchParams(location.search).get('preset')
  real(reg[q] || reg.textile)
})()
</script></body></html>`
const out = process.argv[2] || path.join(here, 'usine3d.html')
fs.writeFileSync(out, html)
console.log(`écrit ${out} (${(html.length / 1024).toFixed(0)} Ko), presets : ${ids.join(', ')}`)
