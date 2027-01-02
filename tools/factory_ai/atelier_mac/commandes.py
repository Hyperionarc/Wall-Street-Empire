# fabrique une commande : mkjob.py <nom>  (definitions dans COUPES / DEHORS)
import json,sys
A='src/wall-street-empire/assets/batiments_aaa/aaa_'
COUPE=('Isometric cutaway view of exactly the building of image 1: same high isometric camera angle, same footprint and position in the frame, same outer walls, colours, yard, vehicles, trees and pavement around it. '
 'The roof and the upper floors are completely removed and the two walls facing the camera are cut low, like an architectural section model, so that the whole inside is clearly visible from above: {} '
 'Real photograph of the real place, not a 3D render and not a toy: true materials with fine grain, real machines with fine detail, correct human scale, soft natural daylight, soft contact shadows. Plain flat grey background outside the plot. No text, no letters, no logo.')
DEHORS=('Turn this 3D render into a real aerial photograph of the same place: {} Keep exactly the same high isometric camera angle, the same framing, every building, roof, window, vehicle and tree at the same place, same size and same colour as in image 1. '
 'Real photograph, not a 3D render and not a toy: true weathered materials with fine grain, crisp detail, real leafy trees, real asphalt and ground, soft natural daylight, soft contact shadows. Plain flat grey background outside the plot. No text, no letters, no logo.')
def job(nom,L,g=(42,),taille=(1344,1008)):
    json.dump({'taille':list(taille),'images':[{'id':k+'_'+i,'refs':[A+i+'.webp'],'prompt':(COUPE if k=='int' else DEHORS).format(t),'graines':list(g)} for k,i,t in L]},open('/home/user/U2/tools/factory_ai/atelier_mac/jobs/'+nom+'.json','w'),ensure_ascii=False,indent=0)
