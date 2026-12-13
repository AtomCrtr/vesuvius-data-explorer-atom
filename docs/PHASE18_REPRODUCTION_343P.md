# PHerc0343P · Dans quel ordre lire les couches pour détecter l’encre ?

**Pour le modèle A sur cette surface, retenir les couches 63 → 02, des tuiles de 256 px espacées de 128 px et une fusion de Hann.** À pas identique, la ROC-AUC passe de 0,623 à 0,925. Autrement dit, dans environ 92,5 % des paires formées d’un pixel annoté comme encré et d’un négatif retenu, le modèle classe l’encre devant le négatif, avec demi-crédit pour les ex æquo.

Étude exploratoire non aveugle du 12 décembre 2026. Les résultats d’EconLearn étaient connus. PHerc0343P ne figure pas explicitement dans la liste d’entraînement. Des identifiants opaques empêchent de garantir son indépendance. Le résultat concerne un seul fragment, un seul modèle et une sélection de pixels. Il ne mesure ni la lecture de lettres ni la précision sur un rouleau fermé.

## Ordre et recouvrement

ROC-AUC et intervalles à 95 % par composante. Z_out désigne l’ordre décroissant, du papyrus vers l’air selon la règle de texture. Z_in suit les fichiers dans l’ordre croissant. Le pas de 256 px supprime le recouvrement.

| Carte | N · grille native | E · grille approchée |
|---|---|---|
| Z_out_s128 | 0,9250 [0,8709 à 0,9670] | 0,9306 [0,8905 à 0,9604] |
| Z_in_s128 | 0,6229 [0,5652 à 0,7230] | 0,6208 [0,5441 à 0,7349] |
| Z_out_s256 | 0,8967 [0,8555 à 0,9350] | 0,9008 [0,8734 à 0,9307] |
| Z_in_s256 | 0,6150 [0,5587 à 0,7048] | 0,6124 [0,5382 à 0,7164] |
| Z_out_s128_w0162 | 0,9273 [0,8762 à 0,9685] | 0,9310 [0,8936 à 0,9605] |
| Z_in_s128_w0162 | 0,6278 [0,5704 à 0,7340] | 0,6252 [0,5505 à 0,7409] |
| B1 | 0,4744 [0,4438 à 0,5149] | 0,5160 [0,4826 à 0,5533] |
| B2 | 0,5008 [0,4451 à 0,5335] | 0,4814 [0,4348 à 0,5117] |

Sur N, inverser les couches au pas 256 apporte 0,2817. Ajouter ensuite le recouvrement apporte 0,0283 [0,0029 à 0,0491]. Sur E, les gains correspondants sont 0,2884 puis 0,0298. Cet ordre de comparaison attribue environ 9 % du gain total au recouvrement sur chaque support. Si l’on change le pas en premier, le gain sur N est de 0,0079. L’interaction entre ordre et pas reste incertaine sur N, à 0,0204 [−0,0101 à 0,0466], comme sur E, à 0,0213 [−0,0025 à 0,0433].

## Hypothèses au pas de 128 px

| Critère | N | E · descriptif |
|---|---|---|
| H1 · Avantage de Z_out sur Z_in | 0,3021 [0,1810 à 0,3802] | 0,3098 [0,1753 à 0,4040] |
| H2 · ROC-AUC de Z_out supérieure à 0,5 | 0,9250 [0,8709 à 0,9670] | 0,9306 [0,8905 à 0,9604] |
| H3 · Avantage sur le meilleur témoin B1 ou B2 | 0,4242 [0,3649 à 0,4670] | 0,4146 [0,3523 à 0,4606] |

Les trois critères sont satisfaits sur N. Sur E, les bornes passent aussi les seuils mais la reconstruction a échoué au critère préétabli. Le bootstrap apparié utilise 1 999 tirages sur seulement 10 composantes pour N et 9 pour E. Sur N, le tirage par région donne un intervalle de 0,202 à 0,398 pour H1. Les blocs de 64 px donnent un intervalle plus étroit, de 0,282 à 0,323, qui risque de sous-estimer l’incertitude.

## Quels pixels ont été comparés ?

- **N** conserve 11 des 17 régions candidates. Il faut au moins 1 000 pixels de chaque classe. À 301 µm de distance minimale de l’encre pour les négatifs, on compte 3 732 761 positifs et 31 239 093 négatifs. La précision moyenne de Z_out atteint 0,746 contre 0,202 pour Z_in, pour 10,7 % de positifs.
- **E** utilise la grille de 8,64 µm. Sur 216 combinaisons, la variante 75 minimise le plus grand écart relatif aux cinq effectifs de référence. Elle arrondit les dimensions, conserve toute présence dans le masque et les annotations, moyenne l’infrarouge par aire et applique la distance de Manhattan sur la grille réduite. La médiane provient de la région valide.
- PHerc0343P fournit 248 410 positifs et 1 986 709 négatifs sur 4 306 455 pixels valides. PHerc0500P2 fournit 1 010 316 positifs et 7 691 754 négatifs. Ces derniers expliquent l’écart maximal de **4,48 %** par rapport aux 8 052 681 attendus, au-delà des 2 % autorisés. E remplace le projet de protocole 17b, laissé intact.

## Robustesse et placement des annotations

Avec des distances de 100 puis 0 µm, les ROC-AUC de Z_out et Z_in valent respectivement 0,9202 contre 0,6161 et 0,9126 contre 0,6119 sur N. Sur E, retirer le filtre infrarouge donne 0,9122 contre 0,6257. Les scores bruts ou la réduction au plus proche voisin donnent tous deux 0,9307 contre 0,6208.

La fenêtre secondaire 62 → 01 obtient le meilleur score ponctuel sur N, de 0,0023 au-dessus de la fenêtre principale. Le protocole ne prévoit pas de décision sur cette différence. On conserve donc 63 → 02.

Sur E, le placement réel en Z_out dépasse les 2 000 décalages cycliques des annotations. Le maximum décalé est de 0,7691 et le 99e percentile de 0,6949. En Z_in, le placement réel dépasse 1 926 décalages, avec un maximum décalé de 0,7285 et un 99e percentile de 0,6596.

## Comparaison avec EconLearn

Par rapport aux références initiales, E donne 0,9306 contre 0,936 en Z_out au pas 128 et 0,6124 contre 0,599 en Z_in au pas 256. Les [effectifs initiaux](https://github.com/ScrollPrize/villa/issues/2627#issuecomment-7154464352) diffèrent de ceux du [suivi à pas égal](https://github.com/ScrollPrize/villa/issues/2627#issuecomment-7209601820), qui rapporte 0,919 contre 0,598 au pas 256. Le [test avec Villa](https://github.com/ScrollPrize/villa/issues/2627#issuecomment-7220411238) donne 0,931 contre 0,619 au pas 128. Le sens de l’effet concorde. Les empreintes d’EconLearn ne sont pas disponibles dans ce fil pour une comparaison fichier par fichier.

## Chronologie et vérification

1. Base Git 473ba69. Les SHA-256 des 63 couches et du masque concordent avec le pilote. Pile locale NPY sans perte. Torch 2.8.0, CUDA 12.6, RTX 4080 Laptop, FP32 déterministe sans TF32. Les six cartes totalisent 21 108 tuiles en 6 145,5 s. Les six tuiles de contrôle donnent un écart nul à la répétition.
2. Commit 2db6beb avant ouverture des annotations et de l’infrarouge. Empreintes des six prédictions, des deux témoins et des poids.
3. Commit 02cd6ae avant toute ROC-AUC. Gel des effectifs et de la sélection.
4. Commit 70f49b1 pour les mesures. Un second calcul par comptage des paires sur 4 096 classes reproduit les huit ROC-AUC principales de N à moins de 10⁻¹⁰ près.

La suite standard hors réseau compte 336 succès, 13 tests ignorés et 8 désélectionnés, soit 22 succès de plus qu’en phase 17. Sous Windows avec napari, 399 succès, un test ignoré et 8 désélectionnés. Le mode Qt hors écran avait échoué sur OpenGL. L’affichage natif passe.

**Suite proposée.** Vérifier les effectifs et les empreintes avec EconLearn, puis tester un fragment indépendant. PHerc0500P2 a servi uniquement au contrôle des effectifs. Son essai facultatif demanderait environ 5 h 47 de GPU selon le masque et serait descriptif, car le fragment est associé à l’entraînement.

Données et annotations de l’équipe du Vesuvius Challenge, [PHerc0343P](https://dl.ash2txt.org/fragments/PHerc0343P/) et [PHerc0500P2](https://dl.ash2txt.org/fragments/PHerc0500P2/), CC BY-NC 4.0. Seules des statistiques agrégées et des empreintes sont diffusables ici.

[Protocole](validation/phase18-protocol.json) · [Cartes et empreintes](validation/phase18-scores.json) · [Effectifs](validation/phase18-supports.json) · [Mesures détaillées](validation/phase18-eval.json)
