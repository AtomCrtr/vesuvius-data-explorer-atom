# Feuille de route scientifique

## Après la phase 28 (22 décembre 2026)

**Bilan des phases 19 à 28.** Le modèle A classe l'encre mieux que le hasard en moyenne, mais il en
manque l'essentiel : 83,67 % des pixels annotés au meilleur seuil testé, 0,221 ([phase 24](PHASE24_SEUIL.md)).

| Piste testée | Résultat |
| --- | --- |
| Ordre des couches ([19](PHASE19_GENERALISATION.md), [20](PHASE20_SELECTION.md)) | Garder Z_out par défaut ; Frag3 fait exception ; la stabilité ne permet pas de choisir l'ordre |
| Recalage local ([21](PHASE21_RECALAGE.md)) | Aucun gain moyen fiable sur l'encre |
| Zones à vérifier ([22](PHASE22_FIABILITE.md)) | Relire les 20 % de surface les plus proches du seuil retrouve 38,0 % des erreurs en moyenne |
| Seuil, calibration ([23](PHASE23_CALIBRATION.md), [24](PHASE24_SEUIL.md)) | Baisser le seuil aide un peu ; calibration logistique et seuil adaptatif écartés |
| Normalisation, vote ([25](PHASE25_DIAGNOSTIC.md), [26](PHASE26_FAUX_POSITIFS.md)) | Écartés |
| Recalage CT et infrarouge, amas de Frag6 ([27](PHASE27_RECALAGE_IR.md), [28](PHASE28_CAS_PERSISTANTS.md)) | Pas de translation fiable ; 56,75 % des faux positifs de deux zones résistent à tous les contrôles |

**Proposition, à valider par le PO.** Ne pas prolonger la série sur Frag6, qui porte sur un seul
fragment hors des volumes admissibles aux prix. Dans l'ordre :

1. Mesurer ce que le recalage T10 apporte à l'encre visible sur plusieurs rouleaux, avant et après,
   et face à `tifxyz_snap`, qui place mieux les segments que T10 sur PHerc0814
   ([comparaison](validation/T10-comparaison-tifxyz-snap-protocole.md)). La phase 21 invite à la prudence : l'effet peut être nul.
   **Fait en partie (22 décembre 2026), sur PHerc0814 et pour `tifxyz_snap` seulement :** sa sortie brute dégrade l'encre
   détectée ([résultats](validation/T10-encre-apres-snap.md)), et une correction lissée n'apporte pas de gain
   démontré ([résultats](validation/T10-encre-snap-lisse.md)). **Décision du PO (23 décembre 2026) : le
   recalage est arrêté.**
2. Reprendre l'encre avec les modèles récents, sur des volumes admissibles, en respectant
   les régions réservées. [Règles des prix](https://scrollprize.org/prizes)
   **Première étape faite (23 décembre 2026) :** sur 12 segments absents de leur entraînement, `argus-v3` et `reader-v3`
   retrouvent bien mieux l'encre qu'`ink_9um` ([comparaison](validation/ENCRE-comparaison-modeles-9um.md)).
   Combiner `argus-v3` et `reader-v4` n'apporte pas de gain utile ([essai](validation/ENCRE-combinaison-argus-reader.md)).
   Le classement tient face à des lettres tracées à la main ([essai](validation/ENCRE-annotations-humaines.md)).
   Suite : aucune ligne de lettres trouvée sur dix surfaces de PHerc0813 ([essai](validation/LETTRES-PHerc0813.md)),
   puis [tri par placement](validation/TRI-PLACEMENT.md) des autres rouleaux : PHerc0800 en tête.
   Aucune ligne de lettres non plus sur les dix surfaces les mieux notées de PHerc0800
   ([essai](validation/LETTRES-PHerc0800.md)).
   Toutes les surfaces retenues par le tri sont lues, sans ligne de lettres confirmée
   ([bilan](validation/LETTRES-bilan.md), 24 décembre 2026). La recherche attend de meilleures surfaces.
   **25 décembre 2026 :** 13 surfaces retenues de PHerc1203, d'abord manquées par le tri
   ([détail](validation/TRI-PLACEMENT.md#correction--pherc1203)), sont lues à leur tour, sans ligne de lettres
   ([bilan](validation/LETTRES-bilan.md)).
   **1er janvier 2027 :** le [prix First Letters est clos](https://scrollprize.org/2027_first_letters), ses 10 prix ont été
   gagnés. Cette piste s'arrête là.
3. Ne reprendre le modèle A que si l'attestation d'entraînement demandée arrive.

## Après la phase 11

**Priorité : valider, pas développer.** L'infrastructure suffit. Ce qui manque est une mesure d'encre contre une référence indépendante, avec un protocole gelé avant de regarder les résultats.

## Décisions

Les trois décisions ci-dessous ont été appliquées le 21 novembre 2026 (tolérance 301 µm, fenêtre W2, envoi). [Décisions](PHASE11_DECISIONS.md)

### Options examinées

| Décision | Options | Recommandation |
| --- | --- | --- |
| Critère de recalage pour une référence optique grossière | Garder 2 px CT (inatteignable) ; passer à `max(2 px CT, 2 px optiques)` ; travailler avec une tolérance spatiale explicite | Tolérance explicite de 3σ ≈ 200 µm sur Frag4, avec analyse de sensibilité au décalage |
| Envoi des demandes aux mainteneurs | Envoyer la note et les trois questions ; attendre | Envoyer, après relecture, la note corrigée et les questions d'attestation |
| Fenêtre d'intensité de Frag4 | `>> 8` brut (actuel) ; fenêtre air → 0 fixée sur le CT | Fenêtre fixée sur le CT seul, gelée avant les étiquettes |

## Après la phase 16

T2 est faite ([rapport](PHASE16_REAL_PITCH.md)) : le pas réel de la PPM n'améliore pas le classement (−0,009 [−0,022 ; +0,004] sur 37 ROI). On garde le pas nominal. Le travail sur le checkpoint A et les fragments EduceLab est mis en pause au profit de T10 (Progress Prize). Si l'axe encre reprend :

1. Viser un volume admissible aux prix plutôt que les fragments EduceLab.
2. Comparer l'inférence 3D native depuis le CT avec la voie 2,5D sur les mêmes régions.
3. Bootstrap par ROI ou par composante d'encre dans tout nouveau protocole (déjà appliqué en phase 16).

## Après la phase 15 (suite faite en phase 16)

L'audit a posteriori est fait ([rapport](PHASE15_AUDIT.md)). H3 résiste au retrait de chaque ROI, et les ROI presque parfaites ne sont pas des artefacts de bord. Frag5 repose surtout sur une ROI. Prochaines étapes :

1. Dans le prochain protocole, ajouter un bootstrap par ROI ou par composante d'encre, et un minimum de composantes par ROI.
2. Comparer la préparation au pas réel de la PPM avec le pas nominal de 3,24 µm sur les ROI déjà vues (tâche T2).
3. Comparer l'inférence 3D native depuis le CT avec la voie 2,5D sur les mêmes régions.

## Après la phase 14 (examen fait en phase 15)

Z_out est validé comme ordre par défaut sur trois fragments réservés : ROC-AUC 0,63 sur Frag2, 0,73 sur Frag5 et 0,77 sur Frag6 ([rapport](PHASE14_HELDOUT_ORDER.md)). Prochaines étapes :

1. Examiner en local les deux ROI presque parfaites (Frag5 ROI 1, Frag6 ROI 7) pour écarter un artefact d'étiquette ou de support.
2. Comparer la préparation au pas réel de la PPM avec le pas nominal de 3,24 µm sur les ROI déjà vues (tâche T2).
3. Comparer l'inférence 3D native depuis le CT avec la voie 2,5D sur les mêmes régions.

## Après la phase 13

La phase 13 est faite ([rapport](PHASE13_INK_GENERALIZATION.md)). Z_out classe l'encre sur Frag4 (0,82) et Frag1 (0,67), pas sur Frag3 (0,52, où Z_in fait mieux) : la généralisation n'est pas établie. Prochaines étapes :

1. Obtenir des mainteneurs l'ordre et la normalisation d'entraînement ([villa#2627](https://github.com/ScrollPrize/villa/issues/2627)).
2. Pré-enregistrer un critère sans étiquettes qui prédirait l'ordre utile pour chaque fragment, puis le vérifier sur Frag2, Frag5 et Frag6.

## Phase 13 (faite) : confirmer ou infirmer le classement de Z_out

La phase 12 est faite ([rapport](PHASE12_INK_EVALUATION.md)). H1 et H2 sont rejetées, et Z_out classe l'encre sur les ROI 2 et 5 sans la détecter. Les ROI 2 et 5 sont désormais vues : elles ne servent plus à confirmer.

1. Geler **H3 : ROC-AUC(Z_out) > 0,5 + demi-largeur à 95 %** et **H4 : PR-AUC(Z_out) > PR-AUC(Z_in)**, ainsi que de nouvelles ROI de Frag4 tirées par la règle géométrique (patchs non encore utilisés), avant de calculer quoi que ce soit.
2. Répéter sur Frag1 et Frag3 avec la même recette.
3. Ajouter un témoin non appris (texture locale ou filtre sur plusieurs plans) pour situer l'apport de A par rapport à l'intensité.
4. Envoyer le complément à villa#2627 après accord ([brouillon](PHASE12_COMMUNITY_FOLLOWUP.md)).

## Phase 12 (faite) : première évaluation Frag4, exploratoire et pré-enregistrée

1. **Geler** (fait : [phase12-protocol.json](validation/phase12-protocol.json)) dans un fichier haché et commité avant toute mesure : ROI (règle géométrique existante), fenêtre d'intensité, tolérance spatiale, seuils, métriques, ordre(s) Z évalués, critère de succès.
2. **Ouvrir** ensuite seulement `PHercParis1Fr39_54keV_inklabels.png` et calculer VP/FP/FN, Dice, Jaccard, PR-AUC à tolérance, pour `Z_in` et `Z_out`, avec intervalles par blocs et sensibilité au décalage (0, ±25, ±50, ±100 µm).
3. **Intituler** le résultat « exploratoire, exclusion directe probable » tant que l'attestation manque.

C'est l'expérience la plus prometteuse : la face écrite de Frag4 est connue, l'encre y est visible en IR, la chaîne géométrique est validée, et l'effet Z y est fort. Elle dira si l'ordre qui « répond » correspond à l'encre.

## En parallèle

- Demander l'attestation d'entraînement de A (liste exacte, ascendance des étiquettes, pré-entraînement), la normalisation ÷ 255/÷ 200 et l'ordre attendu pour une surface exposée.
- Abandonner PHerc0500P2 comme banc d'évaluation de A (P0-S1). Garder la demande ν2 seulement si elle sert un autre modèle.
- Étendre l'expérience Z aux autres fragments EduceLab (Frag1, Frag3) avec la même recette, pour sortir du cas unique.

## Tâches pour Codex

| ID | Tâche | Critère d'acceptation |
| --- | --- | --- |
| T1 | Extraire la recette d'entrée et l'inférence (préparation des tuiles, ordre Z, normalisation, fusion Hann) des scripts `phase6/7/8/11` vers un module `vesuvius_data_explorer.inference`, sans dépendance à torch à l'import. | Tests unitaires sans GPU (tuile synthétique, fusion, ordre) ; les quatre scripts l'utilisent ; sorties phase 11 identiques au bit près. |
| T2 | Rééchantillonnage Frag4 au pas réel de la PPM (lecture de la PPM par plages, métrique locale), au lieu du pas nominal 3,24 µm. | Carte du facteur d'échelle local ; test sur une PPM synthétique non isométrique. |
| T3 | Commande `vesuvius-qc protocole geler <fichier>` : écrit le protocole JSON, son SHA-256 et l'horodatage ; les scripts d'évaluation refusent de tourner si le protocole n'est pas gelé ou a changé. | Test de refus et d'acceptation. |
| T4 | Ajouter `Frag4/54keV_3.24um_.zarr` à `core/geometry.py:_VERIFIED` après comparaison des niveaux adjacents (moyenne 2³), comme en phase 4. | Script de vérification et test. |
| T5 | Transformer les liens `../data/…` des rapports en mentions d'artefacts locaux, ou publier les manifestes correspondants. | Aucun lien mort vers `data/` dans `docs/`. |
