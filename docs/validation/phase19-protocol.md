# Phase 19 · Protocole spatial du 12 décembre 2026

Étude exploratoire non aveugle sur Frag1 à Frag6. Annotations déjà consultées dans les phases 12 à 16. Indépendance vis-à-vis du modèle non garantie. Aucune nouvelle annotation utilisée pour choisir les zones. Les 33 coordonnées natives de phase19-plan.json sont fixes. Deux bandes distantes par fragment, jusqu’à trois carrés de 706 px par bande, masque ≥ 80 %, marge ≥ 64 px entre carrés et par rapport aux fenêtres nominales et corrigées des phases 11 à 16.

Préparation des phases 13 et 14, grille 1024² à 2,215 µm, coordonnées de profondeur et fenêtre W2 inchangées. Modèle A vérifié, CUDA FP32 déterministe, tuiles 256². Pour chaque ordre physique, calculer les scores au pas 128 avec Hann et réutiliser les tuiles d’origine multiple de 256 pour le pas 256 sans recouvrement. Hacher les cartes avant de relire les annotations.

Support commun aux quatre cartes, masque érodé de 16 px, poids au pas 128 ≥ 25 % du maximum, scores finis. Encre > 127, négatifs à plus de 301 µm de toute encre, distance calculée sur la grille native entière à 3,24 µm puis échantillonnée au plus proche. Sensibilité à 0 µm sur les mêmes régions. Retenir à 301 µm au moins 1 000 pixels par classe et par région. Documenter toutes les exclusions sans remplacement.

Critère principal, ROC-AUC sur 4 096 classes de Z_out moins Z_in au pas 128, moyenne des écarts par région puis moyenne à poids égal des fragments évaluables. Intervalle descriptif à 95 % par bootstrap de fragments, 9 999 tirages, graine 319. Rapporter les signes par fragment et les moyennes en retirant successivement chaque fragment. Comparaisons secondaires au pas 256 et effet du pas dans chaque ordre. Aucun réglage après consultation des scores.
