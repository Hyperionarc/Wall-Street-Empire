#!/usr/bin/env python3
"""Intérieurs de bâtiments en FLUX.2 klein 4B (retour de Rémy : personnages et matières au niveau photographique, pas de mannequins 3D).
Blender donne le décor et la composition (image de référence), FLUX donne les matières et les gens.
    /root/imggen/venv/bin/python flux_interieurs.py <sortie> <scene:graine[:largeurxhauteur]> …"""
import sys, os, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import moteur_diffusers as M
M.relance_jemalloc()
from PIL import Image
ICI = os.path.dirname(os.path.abspath(__file__)); REF = os.environ.get('INT_REF', '/dev/shm/g1/int')
STYLE = ('Professional architectural interior photograph, full-frame camera, 24 mm lens, eye level, natural daylight mixed with warm interior lights, true-to-life materials with visible grain and texture, '
         'soft realistic shadows and reflections, crisp sharp focus from foreground to background, high dynamic range, no text, no letters, no logo, no brand, no watermark')
GENS = ('Every person is a real human being photographed candidly: natural faces with individual features, realistic skin texture, real hair, natural hands, relaxed everyday posture, '
        'real fabric clothes with folds and seams, correct human proportions, different ages')
VUE = ('Through the glass, a breathtaking high-angle view down the grassy hillside onto an immense ground-mounted solar farm covering many hectares of the valley below: '
       'thousands and thousands of dark blue photovoltaic panels on the ground in long perfectly regular parallel rows following the gentle terrain as far as the eye can see, '
       'gravel service tracks between the blocks, a small transformer station, then wooded hills and a hazy horizon under a realistic late afternoon sky with soft clouds. ')
UN = ('One engineer, a real human being photographed candidly, in a navy work jacket and white safety helmet, stands near the window holding a tablet, seen from three-quarter back, natural posture, real fabric folds. ')
STYLE_S = ('Professional architectural photograph, full-frame camera, 24 mm lens, natural daylight, true-to-life materials with visible grain and texture, '
         'soft realistic shadows and reflections, crisp sharp focus from foreground to background, high dynamic range, no text, no letters, no logo, no watermark.')
BRUT = ('solaire', 'marina2')   # texte complet, sans les ajouts communs
SC = {
 'marina': (os.environ.get('MARINA_REF', REF + '/int_marina.png'), 'Turn this simple 3D layout into a real photograph of the same room, seen from exactly the same camera, with the same architecture: the welcome hall of a yacht harbour, '
   'pale oak ceiling beams, wall of natural vertical oak planks, long oak reception desk with slatted front and warm light strip, polished oak floor with real wood grain and soft reflections, a nautical chart in a frame, a red and white lifebuoy, '
   'navy blue fabric sofa, small round coffee table, blue armchair, large potted palms, a wall of floor-to-ceiling windows with white frames opening onto a sunny marina with dozens of moored white sailing yachts, wooden pontoons, blue water with ripples, only sailboats and pontoons on the water, no buildings on the water, green hills in the distance. '
   'Two receptionists in navy polo shirts behind the desk welcome a couple in casual summer clothes seen from behind, two sailors talk on the sofa, a man in a white shirt stands at the window looking at the boats, a woman in a red sailing jacket walks through the hall. '),
 'solaire': (None, 'Interior of a steel shipping container converted into the control room of a solar power plant on the top of a hill. On the left half of the picture, facing the camera squarely, one giant seamless video wall screen, very wide and tall, switched off, plain matte black empty surface with a thin frame and no brand, above a long dark control desk with two keyboards. '
      'On the right half, a huge panoramic window. Corrugated white steel walls and ceiling, cable trays, linear LED lights. ' + VUE + UN + STYLE_S),
 'marina2': (None, 'Wide frontal view of the welcome hall of a yacht harbour. White ceiling crossed by large exposed pale oak beams with linear warm lights between them, left wall clad in natural vertical oak planks with a framed nautical chart, a long oak reception desk with slatted front and a warm light strip on the left, '
   'wide polished oak floor with real wood grain and soft reflections, a navy blue fabric sofa, a round white coffee table, a blue armchair and one large potted palm in the centre right. The whole back wall is floor-to-ceiling glass with slim white frames opening onto a sunny marina: dozens of moored white sailing yachts with tall masts, wooden pontoons, blue rippled water, green wooded hills in the distance. '
   'A receptionist in a navy polo shirt behind the desk welcomes a couple in casual summer clothes standing in front of it, two sailors talk on the sofa, a woman in a red sailing jacket walks across the hall. ' + GENS + '. ' + STYLE_S.replace('photograph, full', 'photograph, eye level, balanced exposure, full')),
}
FIN = GENS + '. ' + STYLE_S.replace('photograph, full', 'photograph, eye level, balanced exposure, full')
SC.update({
 'nucleaire': (None, 'Wide view of the main control room of a modern nuclear power plant: long curved wall of mimic panels with small indicator lights and large flat monitors showing abstract coloured diagrams, curved light grey operator desks with keyboards, acoustic ceiling with soft indirect light, dark blue carpet, '
   'on the right a wide window with a view of two huge concrete cooling towers with white steam under a blue sky. Two operators in light blue shirts sit at the desks, a shift supervisor stands beside them with a clipboard. ' + FIN),
 'puits': (None, 'Wide view of an onshore oil well site: one large green pumpjack working over a wellhead with valves and flanges, steel pipes, a grey storage tank with a stair, a small separator unit, clean gravel ground, green European fields and a line of trees behind, soft cloudy sky. '
   'Two workers in orange overalls and white helmets check a pressure valve in the foreground, a white pickup truck parked behind. ' + FIN),
 'affinerie': (None, 'Interior of a gold refinery workshop: a tilted induction crucible furnace pours glowing molten gold into a row of rectangular ingot moulds, warm orange light, a little smoke under a large extraction hood, refractory bricks, steel gantry, on the right a steel table with neat stacks of plain shining gold bars, thick glass security window behind. '
   'One smelter worker in a silver aluminised heat suit with gold face shield controls the pouring, a second worker in grey overalls, helmet and safety glasses watches a control cabinet. ' + FIN),
 'naval': (None, 'Inside a huge covered shipyard hall: the towering steel bow of a ship under construction in dull red primer with visible weld seams, scaffolding along the hull, a yellow overhead gantry crane carrying a curved steel section, a few welding sparks, stacks of steel plates on a concrete floor, tall open doors onto the harbour water and daylight. '
   'In the foreground two workers in orange vests and white helmets and one engineer unrolling a large drawing on a workbench. ' + FIN),
})
BRUT += ('nucleaire', 'puits', 'affinerie', 'naval')
if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True); jobs = []
    for a in sys.argv[2:]:
        q = a.split(':'); w, h = (int(v) for v in (q[2] if len(q) > 2 else '1680x752').split('x')); jobs.append((q[0], int(q[1]), w, h))
    txt = {k: SC[k][1] if k in BRUT else SC[k][1] + GENS + '. ' + STYLE + '.' for k, *_ in jobs}
    P = M.Producteur(json.load(open(os.path.join(ICI, 'config.json')))); P.embeddings(list(txt.values()))
    for k, g, w, h in jobs:
        f = f'{out}/{k}_{g}_{w}.png'; t0 = time.time()
        if os.path.exists(f): continue
        r = SC[k][0]; im = Image.open(r).convert('RGB').resize((w, h), Image.LANCZOS) if r else None
        P.generer(txt[k], g, w, h, image=im).save(f); print(f, round(time.time() - t0), 's', flush=True)
