# Phase 23 · Quel seuil utiliser pour repérer l’encre ?

**Le seuil de 0,235 mérite une validation indépendante. Le seuil par défaut reste inchangé.** Sur 22 zones réservées d’EduceLab-Scrolls, le modèle A retrouve 16,42 % des pixels d’encre annotés au lieu de 9,17 %. Pour 235 628 pixels d’encre supplémentaires, il produit 234 334 fausses alertes supplémentaires. Environ une nouvelle détection sur deux est donc confirmée par le tracé.

Le seuil de classification et la calibration des probabilités répondent à deux questions différentes. Le seuil plus bas retrouve davantage d’encre. L’ajustement logistique des probabilités dégrade les deux mesures de calibration sur les données réservées. Nous ne le retenons pas.

## Comparaison sur la validation

| Indicateur | Seuil 0,500 | Seuil 0,235 |
|---|---:|---:|
| Encre retrouvée | 298 269 | 533 897 |
| Encre manquée | 2 953 933 | 2 718 305 |
| Fausses alertes | 115 216 | 349 550 |
| Pixels sans encre correctement classés | 15 884 465 | 15 650 131 |
| Rappel | 9,17 % | 16,42 % |
| Précision | 72,14 % | 60,43 % |
| Taux de faux positifs | 0,72 % | 2,18 % |
| F1 | 0,1627 | 0,2582 |

Le rappel est la part de l’encre annotée retrouvée. La précision est la part des détections confirmées. Le taux de faux positifs mesure la fraction des pixels sans encre annotée classés comme encrés. Avec le nouveau seuil, 83,58 % des pixels d’encre restent manqués. Les pixels voisins sont corrélés et ne représentent pas autant de lettres indépendantes.

Le gain de rappel de **7,25 points** a un intervalle descriptif à 95 % de **2,14 à 14,54 points**, obtenu par 9 999 tirages appariés de fragments entiers avec remise. En retirant un fragment à la fois, le gain va de 4,04 points sans Frag6 à 9,24 points sans Frag4. À poids égal par fragment, le rappel passe de 8,20 % à 15,86 %.

## Les résultats varient selon le fragment

Les quatre dernières colonnes comparent les résultats au seuil de 0,235 ou les ajouts par rapport à 0,500.

| Fragment | Rappel initial | Nouveau rappel | Précision | Taux de faux positifs | Encre en plus | Fausses alertes en plus |
|---|---:|---:|---:|---:|---:|---:|
| Frag1 | 0,00 % | 0,01 % | 3,79 % | 0,04 % | 35 | 889 |
| Frag2 | 3,28 % | 7,80 % | 65,68 % | 0,77 % | 37872 | 22608 |
| Frag3 | 0,00 % | 0,85 % | 1,25 % | 5,87 % | 601 | 37473 |
| Frag4 | 2,02 % | 4,29 % | 37,29 % | 1,55 % | 21127 | 42048 |
| Frag5 | 14,80 % | 35,45 % | 84,11 % | 1,96 % | 40945 | 10495 |
| Frag6 | 29,10 % | 46,75 % | 65,69 % | 5,20 % | 135048 | 120821 |

Frag6 fournit 57,3 % de l’encre supplémentaire. Frag1 et Frag3 restent sous le plancher de précision d’un tiers. Frag3 et Frag6 dépassent le plafond de 3 % de faux positifs. Frag3 et Frag5 ne sont représentés que par une zone chacun. Avec sept zones contenant de l’encre où aucune détection n’est confirmée au seuil de 0,235, ce seuil ne suffit pas à lui seul à rendre le modèle fiable sur toutes les surfaces.

## Développement séparé et choix des limites

Les deux limites expérimentales, fixées avant calcul faute de coût métier précisé, s’appliquent aux pixels regroupés. Elles autorisent au plus 3 % de faux positifs parmi les pixels sans encre et exigent au moins une détection confirmée sur trois. Elles ne constituent pas des exigences du Vesuvius Challenge.

Sur les 26 zones de la phase 22, 266 des 500 seuils satisfont ces limites. Le meilleur rappel admissible est de 10,65 % à 0,235, avec 37,31 % de précision et 2,978 % de faux positifs. Le seuil de 0,234 atteint 3,003 % de faux positifs. Le seuil de 0,235 a ensuite été figé. Les 22 autres zones, distantes d’au moins 64 pixels natifs des fenêtres antérieures, ont toutes été conservées. Elles viennent des six mêmes fragments, déjà connus. Il s’agit d’une validation spatiale et non d’un test sur de nouveaux fragments.

## Calibration des probabilités

La transformation logistique estime la probabilité d’encre à partir d’une constante de −0,57624 et d’une pente de 0,69826 appliquée au logit du score brut. Elle est ajustée uniquement sur la phase 22 et évaluée séparément sur la phase 23. Pour les deux indicateurs, une valeur plus faible est préférable.

| Indicateur | Brut | Ajusté |
|---|---:|---:|
| Score de Brier | 0,12957 | 0,13142 |
| Erreur de calibration absolue pondérée, dix intervalles | 0,01875 | 0,02480 |

Le score de Brier est l’erreur quadratique moyenne des probabilités. Le deuxième indicateur compare la fréquence observée à la probabilité moyenne de chaque intervalle. Environ 94 % des scores bruts sont compris entre 0,1 et 0,2. Une faible erreur globale peut donc masquer des écarts aux scores plus élevés.

## Traçabilité

- **04aa2cd** · [Protocole](validation/phase23-protocol.md) et [zones réservées](validation/phase23-plan.json). Surface nominale, Z_out, normalisation W2, pas 128 et Hann.
- **8ca8b0f** · [Seuil et paramètres figés](validation/phase23-fit.json) avant validation.
- **026ebf5** · [Script](validation/phase23.py) et tests. **9e64873** · [Entrées](validation/phase23-inputs.json). **9106985** · [Cartes figées](validation/phase23-scores.json).
- **c460a37** · [Résultats par région et fragment](validation/phase23-eval.json). Un second calcul par tri des scores a confirmé les 44 matrices de confusion. Le calcul direct des probabilités a reproduit les deux scores de Brier. Suite standard hors réseau sous Windows, 361 tests réussis, 13 ignorés et 8 désélectionnés.

Pour reproduire depuis le dépôt, exécuter docs/validation/phase23.py avec les étapes fit, download, prepare, run sous CUDA, puis eval. Le second argument est le dossier data historique. Il faut les artefacts locaux de la phase 22 et les modules des phases antérieures. Les empreintes protègent le protocole et les paramètres sélectionnés.

**Prochaine vérification.** Tester le seuil figé sur des fragments distincts avant tout déploiement. Comparer les coûts des omissions et des fausses alertes avec les personnes qui relisent les cartes.

Données [EduceLab-Scrolls, Parsons et al. (2023)](https://arxiv.org/abs/2304.02084). [Conditions](https://dl.ash2txt.org/LICENSE.txt). Seuls des résultats agrégés, des paramètres, des empreintes et du code accompagnent le rapport.
