"""Prompts des objets (véhicules, porcs). Le gabarit donne la géométrie ; le texte donne la matière. Interdits : texte, logo, 2e cabine."""
FOND = "Plain flat light grey background, soft contact shadow only directly under the object. No text, no logo, no lettering, no brand, no markings, no stickers."
TETE = "Transform this simple 3D template into a highly detailed photorealistic 3D game render, from exactly the same camera, isometric angle, proportions and layout. "
PROMPTS = {
    'camion_betail': TETE + "Subject: a rigid livestock transport lorry with exactly ONE driver cab at the front (one windscreen, one door window on the visible side) and a long ventilated pig-transport body behind it made of light grey aluminium panels with dark ventilation slots, black rubber tyres, steel chassis, mudguards. The cab is plain cream white. " + FOND,
    'camion_citerne': TETE + "Subject: a rigid feed delivery tanker lorry with exactly ONE driver cab at the front (one windscreen) and a long cylindrical silver aluminium bulk-feed tank behind it with a top hatch, a rear discharge pipe and a ladder, black tyres, steel chassis. The cab is plain cream white. " + FOND,
    'tracteur': TETE + "Subject: a modern farm tractor in plain medium green with exactly ONE enclosed driver cab (one windscreen, glass doors), engine hood in front, big rear tyres, smaller front tyres with agricultural tread, a vertical exhaust pipe. " + FOND,
    'remorque_balles': TETE + "Subject: a flatbed agricultural trailer with two wheels loaded with golden-yellow round straw bales, realistic straw texture, wooden planks, steel drawbar. " + FOND,
    'porc_hero': TETE + "Subject: one realistic adult domestic pig, pink skin with fine light hair, floppy ears, curly tail, healthy and sturdy, saturated natural pink, same pose as the template. " + FOND,
}
PORC = "Plain flat light grey background, no text, no logo, no grid lines, no frame. "
PROMPTS['porc_adulte'] = TETE + "Subject: one realistic adult domestic pig, healthy and sturdy, saturated natural pink skin with fine pale hair, floppy ears, curly tail, detailed snout and eyes, same pose as the template. " + PORC
PROMPTS['porc_truie'] = TETE + "Subject: a large pink sow, heavier body, long snout and drooping ears, same pose as the template. Same style and lighting as the reference image. " + PORC
PROMPTS['porc_porcelet'] = TETE + "Subject: a small pink piglet, cute and plump, same pose as the template. Same style and lighting as the reference image. " + PORC
PROMPTS['porc_duroc'] = TETE + "Subject: a Duroc pig with a uniform reddish-brown coat, floppy ears, same pose as the template. " + PORC
PROMPTS['porc_pietrain'] = TETE + "Subject: a Pietrain pig, white coat with large black patches, same pose as the template. " + PORC
FEUILLE = ("Transform this template sheet into a photorealistic 3D game render sheet showing the SAME pig as in the second reference image (same skin colour, same ears, same body, same lighting) "
           "in each of the six cells, exactly in the pose given by the template of that cell (leg positions, head height, body height, heading), same size and same camera in every cell, "
           "each pig fully inside its cell, plain flat light grey background everywhere, no text, no numbers, no grid lines, no frame. ")
PROMPTS['porc_feuille'] = FEUILLE
