# Mapping type de bâtiment du jeu -> sprite (généré par tools/integrer_rendu.py, ne pas éditer à la main)

Source de vérité lisible par machine : `assets/batiments_flux/mapping.json`. Règles : `docs/RENDU_DEFAUT.md`. (Sans horodatage : relancer le script sans changement d'état ne modifie aucun fichier.)

**FLUX actif par défaut = état ok + audit indépendant >= 6.5 + verdict GARDER + cohérence mesurée ; sinon candidat (?flux=tout). Blender sinon. Ancien sprite pour les familles non auditées.**

Refusés par Rémy (jamais utilisés) : eq_banque_a, eq_rd_a.

Familles actives par défaut avec `?rendu=aaa` : habitat, commerces_coin, bureaux, tours (équipements et spéciaux : seulement avec `?batiments=aaa` explicite).

## Avancement des familles FLUX (lot du conteneur)

| famille FLUX | ok | a_revoir | a_faire |
|---|---|---|---|
| bureaux | 2 | 0 | 5 |
| commerces | 5 | 10 | 0 |
| equipements | 0 | 0 | 19 |
| habitat | 1 | 0 | 65 |
| speciaux | 0 | 0 | 26 |
| tours | 0 | 0 | 13 |

## Sprites FLUX terminés (état ok)

| id | famille | audit | dL % | dS % | IoU | défaut | pourquoi pas |
|---|---|---|---|---|---|---|---|
| aaa_bou3_c | commerces_coin | 7.5 GARDER | -10.3 | -0.2 | 0.986 | OUI |  |
| aaa_bou3_d | commerces_coin | 6.5 RETOUCHER | -10.3 | -11.7 | 0.971 | non | verdict RETOUCHER; sprite modifié après l'audit (image du 29/12 20:14, audit du 12-29 13:33) : à re-auditer |
| aaa_bur4_a | bureaux | 7.5 GARDER | -10.3 | -14.0 | 0.983 | non | sprite modifié après l'audit (image du 29/12 21:41, audit du 12-29 03:01) : à re-auditer |
| aaa_bur4_c | bureaux | aucun | -9.6 | 2.3 | 0.994 | non | pas d'audit indépendant (candidat) |
| aaa_eq_agence_a | commerces_equip | 4.5 REGENERER | -10.3 | 13.1 | 0.983 | non | audit 4.5 < 6.5; verdict REGENERER; sprite modifié après l'audit (image du 29/12 20:28, audit du 12-29 13:33) : à re-auditer |
| aaa_eq_mall_a | commerces_equip | 6.5 RETOUCHER | -8.1 | -23.2 | 0.988 | non | verdict RETOUCHER; sprite modifié après l'audit (image du 29/12 20:56, audit du 12-29 13:33) : à re-auditer |
| aaa_mai_h_a | habitat | 8.0 GARDER | -11.3 | 22.9 | 0.993 | non | sprite modifié après l'audit (image du 29/12 07:30, audit du 12-29 03:01) : à re-auditer |
| aaa_rap4_co_a | commerces_coin | 7.0 GARDER | -10.3 | 27.7 | 0.993 | non | sprite modifié après l'audit (image du 29/12 13:43, audit du 12-29 13:33) : à re-auditer |

## Emplacements du jeu

| couche | emplacement | sprite | famille | rendu retenu | actif par défaut |
|---|---|---|---|---|---|
| variante_habitat | hauss | hau6_a | habitat | blender | oui |
| variante_habitat | ens_b | hau6_b | habitat | blender | oui |
| variante_habitat | ens_be | hau6_pi_a | habitat | blender | oui |
| variante_habitat | ens_a | rap5_en_a | habitat | blender | oui |
| variante_habitat | lond | rap4_br_a | habitat | blender | oui |
| variante_habitat | lond_e | rap4_en_a | habitat | blender | oui |
| variante_habitat | mdv | mdv_br_a | habitat | blender | oui |
| variante_habitat | mdv_e | mdv_en_a | habitat | blender | oui |
| variante_habitat | imm_a | res5_ba_b | habitat | blender | oui |
| variante_habitat | imm_n2 | res6_lo_c | habitat | blender | oui |
| variante_habitat | imm_b | rap5_en_b | habitat | blender | oui |
| variante_habitat | imm_n1 | rap5_br_a | habitat | blender | oui |
| variante_habitat | imm_n1e | rap5_pi_a | habitat | blender | oui |
| variante_habitat | hlm | res5_ba_a | habitat | blender | oui |
| variante_habitat | rmod | res5_lo_a | habitat | blender | oui |
| variante_habitat | bur_v | bur4_a | bureaux | blender (flux candidat) | oui |
| variante_habitat | cube | mai_cube_b | habitat | blender | oui |
| variante_habitat | mai_n3 | mai_cube_c | habitat | blender | oui |
| variante_habitat | mai_a | mai_cr_a | habitat | blender | oui |
| variante_habitat | mai_b | mai_bg_a | habitat | blender | oui |
| variante_habitat | mai_c | mai_gar_a | habitat | blender | oui |
| variante_habitat | mai_n2 | mai_pgx_a | habitat | blender | oui |
| variante_habitat | pav_a | mai_pgy_a | habitat | blender | oui |
| variante_habitat | mai_n1a | mai_bow_a | habitat | blender | oui |
| variante_habitat | mai_at | mai_cr_t | habitat | blender | oui |
| variante_habitat | mai_bt | mai_bg_t | habitat | blender | oui |
| variante_habitat | mai_ct | mai_gar_t | habitat | blender | oui |
| variante_habitat | mai_n2t | mai_pgx_t | habitat | blender | oui |
| variante_habitat | pav_t | mai_pgy_t | habitat | blender | oui |
| variante_habitat | mai_n1t | mai_bow_t | habitat | blender | oui |
| famille_quartier centre/pierre | centre/pierre | hau6_pi_b | habitat | blender | oui |
| famille_quartier centre/pierre | centre/pierre | rap4_pi_a | habitat | blender | oui |
| famille_quartier centre/pierre | centre/pierre | rap5_en_a | habitat | blender | oui |
| famille_quartier centre/pierre | centre/pierre | res5_lo_b | habitat | blender | oui |
| famille_quartier centre/pierre | centre/pierre | bou3_a | commerces_coin | blender | oui |
| famille_quartier centre/pierre | centre/pierre | bou3_b | commerces_coin | blender | oui |
| famille_quartier centre/pierre | centre/pierre | rap4_co_a | commerces_coin | blender (flux candidat) | oui |
| famille_quartier centre/pierre | centre/pierre | rap4_h_a | habitat | blender | oui |
| famille_quartier centre/pierre | centre/pierre | hab_an_a | habitat | blender | oui |
| famille_quartier centre/pierre | centre/pierre | hab_ma_a | habitat | blender | oui |
| famille_quartier centre/pierre | centre/pierre | hab_co_b | habitat | blender | oui |
| famille_quartier centre/pierre | centre/pierre | hab_rg_a | habitat | blender | oui |
| famille_quartier centre/pierre | centre/pierre | hab_pl_b | habitat | blender | oui |
| famille_quartier centre/pierre | centre/pierre | hab_lo_a | habitat | blender | oui |
| famille_quartier centre/brique | centre/brique | rap4_br_c | habitat | blender | oui |
| famille_quartier centre/brique | centre/brique | rap4_h_b | habitat | blender | oui |
| famille_quartier centre/brique | centre/brique | rap5_br_b | habitat | blender | oui |
| famille_quartier centre/brique | centre/brique | mdv_br_b | habitat | blender | oui |
| famille_quartier centre/brique | centre/brique | bou3_c | commerces_coin | flux | oui |
| famille_quartier centre/brique | centre/brique | rap4_co_a | commerces_coin | blender (flux candidat) | oui |
| famille_quartier centre/brique | centre/brique | hau6_pi_b | habitat | blender | oui |
| famille_quartier centre/brique | centre/brique | hab_an_b | habitat | blender | oui |
| famille_quartier centre/brique | centre/brique | hab_co_a | habitat | blender | oui |
| famille_quartier centre/brique | centre/brique | hab_rg_c | habitat | blender | oui |
| famille_quartier centre/brique | centre/brique | hab_rg_a | habitat | blender | oui |
| famille_quartier centre/brique | centre/brique | hab_lo_a | habitat | blender | oui |
| famille_quartier centre/brique | centre/brique | hab_pl_b | habitat | blender | oui |
| famille_quartier faubourg/enduit | faubourg/enduit | rap3_en_a | habitat | blender | oui |
| famille_quartier faubourg/enduit | faubourg/enduit | rap3_br_a | habitat | blender | oui |
| famille_quartier faubourg/enduit | faubourg/enduit | rap4_br_c | habitat | blender | oui |
| famille_quartier faubourg/enduit | faubourg/enduit | mdv_br_b | habitat | blender | oui |
| famille_quartier faubourg/enduit | faubourg/enduit | bou3_a | commerces_coin | blender | oui |
| famille_quartier faubourg/enduit | faubourg/enduit | bou3_d | commerces_coin | blender (flux candidat) | oui |
| famille_quartier faubourg/enduit | faubourg/enduit | rap4_co_b | commerces_coin | blender | oui |
| famille_quartier faubourg/enduit | faubourg/enduit | mai_h_b | habitat | blender | oui |
| famille_quartier faubourg/enduit | faubourg/enduit | rap5_br_b | habitat | blender | oui |
| famille_quartier faubourg/enduit | faubourg/enduit | hab_rg_b | habitat | blender | oui |
| famille_quartier faubourg/enduit | faubourg/enduit | hab_mi_b | habitat | blender | oui |
| famille_quartier faubourg/enduit | faubourg/enduit | hab_ma_b | habitat | blender | oui |
| famille_quartier faubourg/enduit | faubourg/enduit | hab_vl_a | habitat | blender | oui |
| famille_quartier faubourg/enduit | faubourg/enduit | hab_ba_a | habitat | blender | oui |
| famille_quartier faubourg/enduit | faubourg/enduit | hab_ch_a | habitat | blender | oui |
| famille_quartier faubourg/enduit | faubourg/enduit | hab_mi_a | habitat | blender | oui |
| famille_quartier faubourg/brique | faubourg/brique | rap3_br_b | habitat | blender | oui |
| famille_quartier faubourg/brique | faubourg/brique | rap3_br_a | habitat | blender | oui |
| famille_quartier faubourg/brique | faubourg/brique | rap5_br_b | habitat | blender | oui |
| famille_quartier faubourg/brique | faubourg/brique | bou3_c | commerces_coin | flux | oui |
| famille_quartier faubourg/brique | faubourg/brique | rap4_co_a | commerces_coin | blender (flux candidat) | oui |
| famille_quartier faubourg/brique | faubourg/brique | mai_h_a | habitat | blender (flux candidat) | oui |
| famille_quartier faubourg/brique | faubourg/brique | rap4_h_b | habitat | blender | oui |
| famille_quartier faubourg/brique | faubourg/brique | hab_mi_a | habitat | blender | oui |
| famille_quartier faubourg/brique | faubourg/brique | hab_rg_a | habitat | blender | oui |
| famille_quartier faubourg/brique | faubourg/brique | hab_ba_b | habitat | blender | oui |
| famille_quartier faubourg/brique | faubourg/brique | hab_vl_b | habitat | blender | oui |
| famille_quartier faubourg/brique | faubourg/brique | hab_co_a | habitat | blender | oui |
| famille_quartier faubourg/brique | faubourg/brique | hab_rg_c | habitat | blender | oui |
| famille_quartier pavillon/ardoise | pavillon/ardoise | mai_h_b | habitat | blender | oui |
| famille_quartier pavillon/ardoise | pavillon/ardoise | mai_cube_a | habitat | blender | oui |
| famille_quartier pavillon/ardoise | pavillon/ardoise | hab_vl_b | habitat | blender | oui |
| famille_quartier pavillon/ardoise | pavillon/ardoise | hab_bu_b | habitat | blender | oui |
| famille_quartier pavillon/ardoise | pavillon/ardoise | hab_ch_a | habitat | blender | oui |
| famille_quartier pavillon/ardoise | pavillon/ardoise | hab_cu_a | habitat | blender | oui |
| famille_quartier pavillon/tuile | pavillon/tuile | mai_h_a | habitat | blender (flux candidat) | oui |
| famille_quartier pavillon/tuile | pavillon/tuile | hab_vl_a | habitat | blender | oui |
| famille_quartier pavillon/tuile | pavillon/tuile | hab_bu_a | habitat | blender | oui |
| famille_quartier pavillon/tuile | pavillon/tuile | hab_ch_a | habitat | blender | oui |
| famille_quartier moderne/blanc | moderne/blanc | mai_cube_a | habitat | blender | oui |
| famille_quartier moderne/blanc | moderne/blanc | res5_lo_b | habitat | blender | oui |
| famille_quartier moderne/blanc | moderne/blanc | res5_ba_b | habitat | blender | oui |
| famille_quartier moderne/blanc | moderne/blanc | res4_lo_d | habitat | blender | oui |
| famille_quartier moderne/blanc | moderne/blanc | hab_ba_a | habitat | blender | oui |
| famille_quartier moderne/blanc | moderne/blanc | hab_ba_b | habitat | blender | oui |
| famille_quartier moderne/blanc | moderne/blanc | hab_pl_a | habitat | blender | oui |
| famille_quartier moderne/blanc | moderne/blanc | hab_pl_b | habitat | blender | oui |
| famille_quartier moderne/blanc | moderne/blanc | hab_cu_a | habitat | blender | oui |
| famille_quartier moderne/blanc | moderne/blanc | hab_co_b | habitat | blender | oui |
| famille_quartier moderne/blanc | moderne/blanc | hab_bu_a | habitat | blender | oui |
| type_equipement | hopital_ville | eq_hopital_a | equipements | blender | non |
| type_equipement | hopital_ville | eq_hopital_b | equipements | blender | non |
| type_equipement | hopital | eq_hopital_a | equipements | blender | non |
| type_equipement | hopital | eq_hopital_b | equipements | blender | non |
| type_equipement | commissariat_ville | eq_police_a | equipements | blender | non |
| type_equipement | commissariat_ville | eq_police_b | equipements | blender | non |
| type_equipement | commissariat | eq_police_a | equipements | blender | non |
| type_equipement | commissariat | eq_police_b | equipements | blender | non |
| type_equipement | caserne_pompiers | eq_pompiers_a | equipements | blender | non |
| type_equipement | caserne_pompiers | eq_pompiers_b | equipements | blender | non |
| type_equipement | ecole_maternelle | eq_maternelle_a | equipements | blender | non |
| type_equipement | ecole_maternelle | eq_maternelle_b | equipements | blender | non |
| type_equipement | creche | eq_creche_a | equipements | blender | non |
| type_equipement | creche | eq_creche_b | equipements | blender | non |
| type_equipement | college | eq_college_a | equipements | blender | non |
| type_equipement | college | eq_college_b | equipements | blender | non |
| type_equipement | lycee | eq_lycee_a | equipements | blender | non |
| type_equipement | lycee | eq_lycee_b | equipements | blender | non |
| type_equipement | hotel_de_ville | eq_mairie_a | equipements | blender | non |
| type_equipement | hotel_de_ville | eq_mairie_b | equipements | blender | non |
| type_equipement | mairie | eq_mairie_a | equipements | blender | non |
| type_equipement | mairie | eq_mairie_b | equipements | blender | non |
| type_equipement | stade_sport | spc_stade_a | speciaux | blender | non |
| type_equipement | stade_sport | spc_gymnase_a | speciaux | blender | non |
| type_equipement | station_tv | spc_tv_a | speciaux | blender | non |
| type_equipement | petit_marche_n1 | eq_marche_a | commerces_equip | blender | non |
| type_equipement | petit_marche_n1 | eq_marche_b | commerces_equip | blender | non |
| type_equipement | petit_marche_n2 | eq_marche_b | commerces_equip | blender | non |
| type_equipement | petit_marche_n2 | eq_marche_a | commerces_equip | blender | non |
| type_equipement | supermarche | eq_super_a | commerces_equip | blender | non |
| type_equipement | supermarche_n2 | eq_super_b | commerces_equip | blender | non |
| type_equipement | supermarche_n3 | eq_super_b | commerces_equip | blender | non |
| type_equipement | bat_supermarche | eq_super_a | commerces_equip | blender | non |
| type_equipement | bat_supermarche_n2 | eq_super_b | commerces_equip | blender | non |
| type_equipement | bat_supermarche_n3 | eq_super_b | commerces_equip | blender | non |
| type_equipement | hypermarche | eq_hyper_a | commerces_equip | blender | non |
| type_equipement | hypermarche_n2 | eq_hyper_b | commerces_equip | blender | non |
| type_equipement | hypermarche_n3 | eq_hyper_b | commerces_equip | blender | non |
| type_equipement | bat_hypermarche | eq_hyper_a | commerces_equip | blender | non |
| type_equipement | bat_hypermarche_n2 | eq_hyper_b | commerces_equip | blender | non |
| type_equipement | bat_hypermarche_n3 | eq_hyper_b | commerces_equip | blender | non |
| type_equipement | mega_centre_commercial | eq_mall_a | commerces_equip | blender (flux candidat) | non |
| type_equipement | bat_mega_centre_commercial | eq_mall_a | commerces_equip | blender (flux candidat) | non |
| type_equipement | banque | eq_banque_a | bureaux | REFUSÉ (ancien sprite) | non |
| type_equipement | banque | eq_banque_b | bureaux | blender | oui |
| type_equipement | banque_neoclassique | eq_banque_a | bureaux | REFUSÉ (ancien sprite) | non |
| type_equipement | banque_neoclassique | eq_banque_b | bureaux | blender | oui |
| type_equipement | agence_immo | eq_agence_a | commerces_equip | blender (flux candidat) | non |
| type_equipement | agence_immo | eq_agence_b | commerces_equip | blender | non |
| type_equipement | centre_rd | eq_rd_a | equipements | REFUSÉ (ancien sprite) | non |
| type_equipement | data_center | eq_datacenter_a | equipements | blender | non |
| type_equipement | data_center_campus | eq_datacenter_a | equipements | blender | non |
| type_equipement | entrepot | eq_entrepot_a | equipements | blender | non |
| type_equipement | entrepot | eq_entrepot_b | equipements | blender | non |
| type_equipement | siege_hq_n1 | eq_siege_a | bureaux | blender | oui |
| type_equipement | siege_hq_n2 | eq_siege_a | bureaux | blender | oui |
| type_equipement | siege_hq_n3 | eq_siege_a | bureaux | blender | oui |
| type_equipement | usine_petite_f1 | spc_usine1_b | speciaux | blender | non |
| type_equipement | usine_petite_f1 | spc_usine1_c | speciaux | blender | non |
| type_equipement | usine_moyenne_f2 | spc_usine2_b | speciaux | blender | non |
| type_equipement | usine_moyenne_f2 | spc_usine2_c | speciaux | blender | non |
| type_equipement | usine_grande_f3 | spc_usine3_b | speciaux | blender | non |
| type_equipement | usine_grande_f3 | spc_usine3_c | speciaux | blender | non |
| type_equipement | usine_f4_mega | spc_usine4_b | speciaux | blender | non |
| type_equipement | usine_f4_mega | spc_usine4_c | speciaux | blender | non |
| type_equipement | fonderie | spc_fonderie_b | speciaux | blender | non |
| type_equipement | terminal_portuaire | spc_port_a | speciaux | blender | non |
| type_equipement | centrale_charbon | spc_plant_b | speciaux | blender | non |
| type_equipement | centrale_nucleaire | spc_nuclear_b | speciaux | blender | non |
| type_equipement | centrale_solaire | spc_solar_a | speciaux | blender | non |
| type_equipement | eolienne | spc_wind_a | speciaux | blender | non |
| type_equipement | pylone_electrique | spc_pylon_a | speciaux | blender | non |
| type_equipement | puits_petrole | spc_puits_a | speciaux | blender | non |
| type_equipement | puits_gaz | spc_gaz_a | speciaux | blender | non |
| type_equipement | station_service | spc_station_a | speciaux | blender | non |
| type_equipement | station_recharge_electrique | spc_recharge_a | speciaux | blender | non |
| type_equipement | tour_logements | tw_log_a | tours | blender | oui |
| type_equipement | tour_tech | tw_tech_a | tours | blender | oui |
| type_equipement | tour_bureaux | tw_bur_a | tours | blender | oui |
| type_equipement | tour_pnj_a | tw25_a | tours | blender | oui |
| type_equipement | tour_pnj_b | tw25_b | tours | blender | oui |
| type_equipement | gare_ferroviaire | spc_gare_a | speciaux | blender | non |
| type_equipement | eglise_de_village | spc_eglise_a | speciaux | blender | non |
| type_equipement | hotel_de_luxe | spc_hotel_a | speciaux | blender | non |
| tour_ville | gratte_ciel_25_etages_a | tw25_a | tours | blender | oui |
| tour_ville | gratte_ciel_25_etages_b | tw25_b | tours | blender | oui |
| tour_ville | gratte_ciel_40_etages_a | tw40_a | tours | blender | oui |
| tour_ville | gratte_ciel_40_etages_b | tw40_b | tours | blender | oui |
| tour_ville | gratte_ciel_60_etages_a | tw60_a | tours | blender | oui |
| tour_ville | gratte_ciel_60_etages_b | tw60_b | tours | blender | oui |
| tour_ville | tour_bureaux_12_etages_a | tw12_a | tours | blender | oui |
| tour_ville | tour_bureaux_12_etages_b | tw12_b | tours | blender | oui |
| tour_ville | immeuble_bureaux_vitre | tw_vitre_a | tours | blender | oui |
| tour_ville | tour_de_verre | tw_verre_a | tours | blender | oui |
| tour_ville | immeuble_residentiel_moderne | tw_log_a | tours | blender | oui |
| tour_ville | banque_neoclassique | eq_banque_a | tours | REFUSÉ (ancien sprite) | non |
| tour_ville | hotel_de_luxe | spc_hotel_a | tours | blender | oui |
