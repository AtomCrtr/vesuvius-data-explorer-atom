# Phase 21 · Le recalage local améliore-t-il la détection d’encre ?

**Conserver la surface nominale.** Sur 17 nouvelles zones évaluables de six fragments EduceLab-Scrolls, la ROC-AUC moyenne du modèle A passe de 0,6579 à 0,6544 avec la correction locale. L’écart moyen de −0,0036 a un intervalle descriptif à 95 % de −0,0151 à +0,0073. Ces résultats ne montrent aucun gain moyen fiable. Ils ne démontrent pas non plus une dégradation systématique.

## Comparaison appariée du 13 décembre 2026

Chaque ligne est une moyenne des ROC-AUC par zone dans le sens papyrus vers air (Z_out). Chaque fragment pèse ensuite autant dans le total. La comparaison principale garde les négatifs distants de plus de 301 µm de l’encre. La dernière colonne réintègre les négatifs proches dans les mêmes zones. Les écarts sont calculés avant arrondi.

| Fragment | Zones retenues | Nominale | Recalée | Écart à 301 µm | Écart à 0 µm |
|---|---:|---:|---:|---:|---:|
| Frag1 | 2/4 | 0,6550 | 0,6570 | 0,0020 | -0,0010 |
| Frag2 | 6/6 | 0,5744 | 0,5463 | -0,0280 | -0,0111 |
| Frag3 | 3/3 | 0,4539 | 0,4527 | -0,0012 | -0,0088 |
| Frag4 | 3/6 | 0,5814 | 0,5994 | 0,0180 | 0,0097 |
| Frag5 | 1/3 | 0,8419 | 0,8411 | -0,0008 | -0,0040 |
| Frag6 | 2/6 | 0,8409 | 0,8296 | -0,0113 | -0,0085 |
| **Moyenne** | **17/28** | **0,6579** | **0,6544** | **−0,0036** | **−0,0039** |

La correction améliore 8 zones et en dégrade 9. Frag2 concentre à la fois le plus grand gain local (+0,1223) et la plus forte perte (−0,2361). Sans Frag2, la moyenne des gains atteint +0,0013. Les cinq autres retraits donnent une moyenne négative. En incluant tous les négatifs, l’intervalle à 95 % va de −0,0087 à +0,0022. Les trois critères d’adoption du [protocole](validation/phase21-protocol.md) échouent.

## Frag3 · Un point de comparaison pour la phase 20

| Ordre | Nominale | Recalée | Écart |
|---|---:|---:|---:|
| Papyrus vers air | 0,4539 | 0,4527 | −0,0012 |
| Air vers papyrus | 0,6598 | 0,5607 | −0,0991 |

Dans les trois nouvelles régions de Frag3, la correction réduit la ROC-AUC de Z_in. La plus forte baisse se situe dans Frag3-1, de 0,6486 à 0,4385. L’avantage moyen de Z_in sur Z_out diminue parce que Z_in perd en qualité. La position de la transition détectée par cette méthode ne suffit donc pas à expliquer la préférence de Frag3. Les identifiants locaux de cette phase désignent de nouvelles coordonnées.

## Méthode et contrôles

1. **Réserver les zones.** Le masque de papyrus a servi à choisir 28 fenêtres de 706 × 706 pixels natifs à au moins 64 pixels des zones précédentes. Les annotations des mêmes fragments avaient déjà servi à d’autres expériences. Le choix de la méthode a tenu compte de profils CT de phase 19. Il s’agit d’un test spatial exploratoire sur des fragments connus.
2. **Localiser la transition.** Sur les couches 24 à 40, lisser le signal CT et estimer la pente descendante la plus forte entre 27 et 37. Interpoler le pic, soustraire la position médiane des pics fiables, puis lisser les résidus. Conserver un déplacement nul si le pic est absent ou en bord de recherche. Limiter le déplacement à ±3 couches (±9,72 µm). Le déplacement absolu moyen sur les 28 fenêtres vaut 3,04 µm. C’est une mesure de la correction appliquée, sans référence géométrique indépendante.
3. **Isoler l’effet du déplacement.** Les deux volumes partagent les mêmes données natives, l’interpolation trilinéaire, les coordonnées latérales, la normalisation W2 et les 62 plans d’entrée. Le modèle A en FP32 déterministe produit 56 cartes Z_out et 6 cartes supplémentaires Z_in sur Frag3 avec des tuiles de 256 px, un pas de 128 et une fusion de Hann.
4. **Évaluer.** Les cartes sont figées avant de relire les annotations. Onze régions ne contiennent aucun pixel positif valide. Aucune n’est remplacée. Les 17 autres dépassent 1 000 pixels par classe et utilisent le même support dans les deux conditions. Les intervalles reposent sur 9 999 tirages par fragment avec remise. Six fragments et une seule zone retenue sur Frag5 limitent la précision.
5. **Vérifier.** Un décompte indépendant des rangs sans discrétisation donne un écart moyen de −0,003564 contre −0,003556 avec 4 096 classes. Les effectifs concordent en arrondissant après ajout de l’origine native, comme dans la phase 19. L’écart maximal entre deux ROC-AUC calculées sur les mêmes pixels est de 0,000202 au plus. À déplacement nul, la comparaison avec l’ancienne interpolation sur Frag1-0 relève 123 différences sur 65 011 712 valeurs, toutes d’un niveau de gris. Les deux conditions de phase 21 utilisent la même implémentation.

## Reproduction et suite

[Plan figé](validation/phase21-plan.json) et protocole dans 64f1591. [Implémentation](validation/phase21.py) et tests dans b55debf. [Entrées et déplacements](validation/phase21-inputs.json) dans 4b2ec49. [Empreintes des cartes](validation/phase21-scores.json) dans bc3650f. [Résultats détaillés](validation/phase21-eval.json) dans 8a952ad. Suite standard hors réseau sous Windows, 349 réussites dont six nouveaux tests, 13 tests ignorés et 8 désélectionnés.

Depuis la racine du dépôt, exécuter docs/validation/phase21.py en passant successivement download, prepare, run et eval comme premier argument et le dossier data historique comme second argument. Employer l’environnement CUDA pour run. Le script dépend des modules des phases antérieures, des masques et annotations historiques et du modèle de phase 6. Les étapes réécrivent leurs manifestes locaux. Conserver les originaux pour comparaison.

Avant de tester une autre correction, examiner les deux régions extrêmes de Frag2 et vérifier si la pente suit bien la feuille recherchée. Une annotation géométrique indépendante permettrait de distinguer un mauvais repérage de la surface d’une sensibilité du modèle à l’interpolation. Réserver d’autres zones pour toute nouvelle décision.

Données [EduceLab-Scrolls, Parsons et al. (2023)](https://arxiv.org/abs/2304.02084). [Conditions](https://dl.ash2txt.org/LICENSE.txt). Seuls le code, les paramètres, les empreintes et les statistiques accompagnent ce rapport.
