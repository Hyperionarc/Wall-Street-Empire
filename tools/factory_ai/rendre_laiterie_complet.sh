#!/bin/bash
# rendre_laiterie_complet.sh : rendu COMPLET de la ferme laitière en une commande (int + ext, contrôles, inventaire, tuiles, aperçus, commit local).
#
#   Rendu final (vaches v6, à lancer quand elles sont livrées et auditées) :
#       tools/factory_ai/rendre_laiterie_complet.sh
#   Test de la chaîne (rapide, rien n'est livré ni commité, sorties dans /dev/shm/chaine_test) :
#       TEST=1 VMOD=blender_vaches_v42 tools/factory_ai/rendre_laiterie_complet.sh
#
# Variables (valeurs par défaut) :
#   VI=18  VE=14                       numéros de version int / ext (ferme_bovins_int_v18, ferme_bovins_ext_v14)
#   VMOD=blender_vaches_v6             module des vaches (WSE_VACHES_MODULE), WSE_VACHES=3d
#   INTMOD=blender_laiterie_int_v18    module de l'intérieur
#   SPP=28  PCT=200                    échantillons et résolution du rendu final (PCT 200 = @2x ; le @1x est une réduction LANCZOS)
#   COMMIT=1                           commit local (JAMAIS de push) ; COMMIT=0 pour s'en passer
# Règles : un seul rendu à la fois, nice 10, TMPDIR=/dev/shm, aucun pkill, rien d'autre que mes fichiers n'est ajouté au commit.
set -u
VI=${VI:-18}; VE=${VE:-14}; VMOD=${VMOD:-blender_vaches_v6}; INTMOD=${INTMOD:-blender_laiterie_int_v18}
PVI=${PVI:-$((VI-1))}; PVE=${PVE:-$((VE-1))}   # versions précédentes pour la planche avant/après
SPP=${SPP:-28}; PCT=${PCT:-200}; TEST=${TEST:-0}; COMMIT=${COMMIT:-1}
HERE=/home/user/U2/tools/factory_ai; ROOT=/home/user/U2
PILOTE=$ROOT/assets/phase2_hd_cloud/pilote; AUD=$ROOT/assets/_apercus/audit/laiterie_v9
PY=/root/imggen/venv/bin/python
NI=ferme_bovins_int_v$VI; NE=ferme_bovins_ext_v$VE
export TMPDIR=/dev/shm WSE_VACHES=3d WSE_VACHES_MODULE=$VMOD
cd "$HERE" || exit 1
T0=$(date +%s); LOG=/dev/shm/rendu_complet_$$.log
say() { echo "[$(date +%H:%M:%S)] $*" | tee -a "$LOG"; }
libre() { df -m / | awk 'NR==2{print $4}'; }

if [ "$TEST" = 1 ]; then
  W=/dev/shm/chaine_test; rm -rf "$W"; mkdir -p "$W"; SPP=4; PCT=100; COMMIT=0; export WSE_BEVEL=0
  OI=$W/$NI.png; OE=$W/$NE.png; AUDOUT=$W/audit; mkdir -p "$AUDOUT"
else
  W=/dev/shm/rendu_laiterie; rm -rf "$W"; mkdir -p "$W"
  OI=$W/${NI}_2x.png; OE=$W/${NE}_2x.png; AUDOUT=$AUD
  [ "$(libre)" -lt 1500 ] && { say "ARRET : moins de 1,5 Go libres ($(libre) Mo)"; exit 2; }
fi
say "VMOD=$VMOD INTMOD=$INTMOD SPP=$SPP PCT=$PCT TEST=$TEST ; disque libre $(libre) Mo"

# 1) rendu intérieur puis extérieur (un seul à la fois)
for M in int ext; do
  if [ $M = int ]; then OUT=$OI; EXTRA="--intmod $INTMOD"; else OUT=$OE; EXTRA=""; fi
  t=$(date +%s); say "rendu $M ..."
  nice -n 10 python3 blender_laiterie_axe.py $M --samples $SPP --pct $PCT --out "$OUT" --sun 1.3 --sky 0.06 $EXTRA >> "$LOG" 2>&1 || { say "ECHEC rendu $M (voir $LOG)"; tail -15 "$LOG"; exit 3; }
  say "rendu $M : $(( $(date +%s) - t )) s ; $(grep -c . "$OUT" >/dev/null 2>&1; du -h "$OUT" | cut -f1) ; disque libre $(libre) Mo ; $(grep -h 'vaches 3D en scene' "$LOG" | tail -1)"
done

# 2) livraison @2x + @1x (jamais d'écrasement : le nom de version est neuf)
if [ "$TEST" != 1 ]; then
  for f in "$PILOTE/$NI.png" "$PILOTE/$NE.png"; do [ -e "$f" ] && { say "ARRET : $f existe deja (versions jamais ecrasees)"; exit 4; }; done
  for spec in "$OI|$NI|1440|720" "$OE|$NE|1024|640"; do IFS='|' read -r SRC DST W_ H_ <<< "$spec"
    $PY - "$SRC" "$PILOTE/$DST" "$W_" "$H_" >> "$LOG" 2>&1 <<'PY' || { say "ECHEC livraison $DST"; exit 5; }
import sys
from PIL import Image
src, dst, W, H = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
im = Image.open(src).convert('RGBA'); assert im.size == (2 * W, 2 * H), im.size
im.save(dst + '@2x.png'); im.convert('RGBa').resize((W, H), Image.LANCZOS).convert('RGBA').save(dst + '.png'); print('livre', dst)
PY
  done
  IMGI=$PILOTE/$NI.png; IMGE=$PILOTE/$NE.png
  cp "${OI%.png}_meta.json" "$PILOTE/_meta/${NI}_meta.json"; cp "${OE%.png}_meta.json" "$PILOTE/_meta/${NE}_meta.json"
  META_I=$PILOTE/_meta/${NI}_meta.json; META_E=$PILOTE/_meta/${NE}_meta.json
else
  IMGI=$OI; IMGE=$OE; META_I=${OI%.png}_meta.json; META_E=${OE%.png}_meta.json
fi
# les contrôles lisent <image>_meta.json à côté de l'image
[ "$TEST" != 1 ] && { cp "$META_I" "${IMGI%.png}_meta.json"; cp "$META_E" "${IMGE%.png}_meta.json"; }

# 3) contrôles C1-C12 (+ flèches de flux)
for M in int ext; do
  if [ $M = int ]; then IM=$IMGI; FX=$AUDOUT/flux_interieur_v$VI.jpg; else IM=$IMGE; FX=$AUDOUT/flux_exterieur_v$VE.jpg; fi
  $PY controle_laiterie_axe.py $M "$IM" --flux "$FX" > "$W/controle_$M.txt" 2>&1; say "controle $M : $(grep -c 'OK' "$W/controle_$M.txt") lignes OK ; $(grep -E 'TOUT OK|A CORRIGER' "$W/controle_$M.txt")"
done
[ "$TEST" != 1 ] && { cp "${IMGI%.png}_controle.txt" "$PILOTE/_meta/${NI}_controle.txt" 2>/dev/null; cp "${IMGE%.png}_controle.txt" "$PILOTE/_meta/${NE}_controle.txt" 2>/dev/null; rm -f "${IMGI%.png}_meta.json" "${IMGE%.png}_meta.json" "${IMGI%.png}_controle.txt" "${IMGE%.png}_controle.txt"; }

# 4) inventaire des 37 ouvertures int / ext
$PY inventaire_ouvertures_laiterie.py "$META_I" "$META_E" "$AUDOUT/inventaire_ouvertures_v${VI}_v${VE}" > "$W/inventaire.txt" 2>&1
say "inventaire : $(grep -E 'dessinees int' "$W/inventaire.txt")"

# 5) tuiles d'audit (int 4x2, ext 3x1)
TI=$AUDOUT/tuiles_$NI; TE=$AUDOUT/tuiles_$NE
python3 auditer_tuiles.py "$IMGI" --sortie "$TI" --grille 4x2 --zoom 2 --cible aucune > "$W/tuiles_int.txt" 2>&1
python3 auditer_tuiles.py "$IMGE" --sortie "$TE" --grille 3x1 --zoom 2 --cible aucune > "$W/tuiles_ext.txt" 2>&1
say "tuiles : int $(tail -1 "$W/tuiles_int.txt" | cut -c1-120) | ext $(tail -1 "$W/tuiles_ext.txt" | cut -c1-120)"

# 6) aperçus 100 % et 300 % (recadrages fractionnaires, fond gris)
APER=$AUDOUT/apercus_v${VI}_v${VE}; mkdir -p "$APER"
$PY - "$IMGI" "$IMGE" "$APER" "$VI" "$VE" <<'PY'
import sys
from PIL import Image
ii, ie, out, vi, ve = sys.argv[1:6]
def comp(p):
    im = Image.open(p).convert('RGBA'); bg = Image.new('RGBA', im.size, (60, 64, 72, 255)); bg.alpha_composite(im); return bg.convert('RGB')
I = comp(ii); E = comp(ie)
I.save(f'{out}/int_v{vi}_100.jpg', quality=92); E.save(f'{out}/ext_v{ve}_100.jpg', quality=92)
def z(im, nom, f, x0, y0, x1, y1):      # f : facteur pour obtenir 300 % du @1x depuis cette image (1x -> 3, 2x -> 1.5)
    w, h = im.size; c = im.crop((int(x0*w), int(y0*h), int(x1*w), int(y1*h))); c.resize((int(c.width*f), int(c.height*f)), Image.LANCZOS).save(f'{out}/{nom}', quality=92)
fI = 3.0 * 1440 / I.width; fE = 3.0 * 1024 / E.width
for nom, box in (('int_300_logettes_nord', (0.60, 0.10, 0.82, 0.42)), ('int_300_logettes_centre', (0.40, 0.20, 0.62, 0.52)), ('int_300_balles_sud_est', (0.50, 0.62, 0.68, 0.84)),
                 ('int_300_carrousel', (0.30, 0.55, 0.50, 0.85)), ('int_300_nurserie_paire', (0.00, 0.25, 0.22, 0.55))):
    z(I, nom + '.jpg', fI, *box)
for nom, box in (('ext_300_silos', (0.40, 0.17, 0.64, 0.42)), ('ext_300_hangar', (0.27, 0.28, 0.46, 0.50)), ('ext_300_remorque', (0.74, 0.50, 0.92, 0.70)), ('ext_300_paddock', (0.54, 0.62, 0.80, 0.88))):
    z(E, nom + '.jpg', fE, *box)
print('apercus ok')
PY

# 6b) planche avant / après (mêmes cadrages) par rapport à la version précédente, si elle existe
PLAN=$AUDOUT/planche_avant_apres_v${PVI}_v${VI}
if [ -e "$PILOTE/ferme_bovins_int_v$PVI@2x.png" ] && [ -e "$PILOTE/ferme_bovins_ext_v$PVE@2x.png" ] && [ "$TEST" != 1 ]; then
  $PY planche_avant_apres_laiterie.py "$PILOTE/ferme_bovins_int_v$PVI@2x.png" "$PILOTE/$NI@2x.png" "$PILOTE/ferme_bovins_ext_v$PVE@2x.png" "$PILOTE/$NE@2x.png" "$PLAN" >> "$LOG" 2>&1 && say "planche : ${PLAN}_100.jpg / _300.jpg"
fi

# 7) commit local (jamais de push) : seulement les fichiers de cette version
if [ "$COMMIT" = 1 ]; then
  cd "$ROOT" && git add "assets/phase2_hd_cloud/pilote/$NI.png" "assets/phase2_hd_cloud/pilote/$NI@2x.png" "assets/phase2_hd_cloud/pilote/$NE.png" "assets/phase2_hd_cloud/pilote/$NE@2x.png" \
    "assets/phase2_hd_cloud/pilote/_meta/${NI}_meta.json" "assets/phase2_hd_cloud/pilote/_meta/${NE}_meta.json" "assets/phase2_hd_cloud/pilote/_meta/${NI}_controle.txt" "assets/phase2_hd_cloud/pilote/_meta/${NE}_controle.txt" \
    "assets/_apercus/audit/laiterie_v9/flux_interieur_v$VI.jpg" "assets/_apercus/audit/laiterie_v9/flux_exterieur_v$VE.jpg" "assets/_apercus/audit/laiterie_v9/inventaire_ouvertures_v${VI}_v${VE}.md" \
    "assets/_apercus/audit/laiterie_v9/inventaire_ouvertures_v${VI}_v${VE}_schema.png" "assets/_apercus/audit/laiterie_v9/tuiles_$NI" "assets/_apercus/audit/laiterie_v9/tuiles_$NE" "assets/_apercus/audit/laiterie_v9/apercus_v${VI}_v${VE}" "assets/_apercus/audit/laiterie_v9/planche_avant_apres_v${PVI}_v${VI}_100.jpg" "assets/_apercus/audit/laiterie_v9/planche_avant_apres_v${PVI}_v${VI}_300.jpg" \
    tools/factory_ai/blender_laiterie_foin.py tools/factory_ai/vaches_3d.py tools/factory_ai/planche_avant_apres_laiterie.py tools/factory_ai/$INTMOD.py tools/factory_ai/blender_laiterie_axe.py tools/factory_ai/rendre_laiterie_complet.sh
  git commit -q -m "Laiterie int v$VI / ext v$VE : foin, ensilage, paille et balles modelés, vaches $VMOD en 3D directe, contrôles, inventaire, tuiles, aperçus

Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01GArnKW8f7iXPirP63UxwqL" && say "commit $(git log --oneline | head -1)"
  cd "$HERE"
fi
say "TERMINE en $(( $(date +%s) - T0 )) s ; disque libre $(libre) Mo ; journal $LOG"
[ "$TEST" = 1 ] && say "sorties de test : $W (a supprimer : rm -rf $W)"
exit 0
