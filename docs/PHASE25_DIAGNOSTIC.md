# Phase 25 · Deux zones sans détection

**Conserver la normalisation actuelle.** Dans les fenêtres Frag1-0 et Frag5-0 de phase 24, le modèle A ne détecte aucun des 555 892 pixels annotés comme encrés au seuil de 0,221. Modifier la moyenne, l’écart-type ou les deux ne rétablit aucune détection. Les scores restent tous inférieurs à 0,180.

Les deux cas méritent des suites différentes. Sur **Frag1-0**, le modèle classe l’encre moins bien que le hasard. Sur **Frag5-0**, il distingue globalement l’encre du fond, mais ses scores les plus élevés sont presque tous des faux positifs potentiels. Il serait risqué de simplement baisser le seuil.

## Classement et intensités

Ces deux régions ont été choisies après observation de leurs résultats. Le diagnostic est rétrospectif. La ROC-AUC compare le classement des pixels des deux classes. La précision moyenne résume la courbe précision-rappel. Elle est distincte de la précision au seuil de 0,221, qui est indéfinie en l’absence de détection.

| Zone | Réglage | Médiane | Maximum | ROC-AUC | Précision moyenne |
|---|---|---:|---:|---:|---:|
| Frag1-0 | W2 initial | 0,1261 | 0,1676 | 0,4046 | 0,4636 |
| Frag1-0 | Moyenne locale | 0,1261 | 0,1683 | 0,4035 | 0,4634 |
| Frag1-0 | Écart-type local | 0,1264 | 0,1794 | 0,4142 | 0,4693 |
| Frag1-0 | Les deux | 0,1263 | 0,1765 | 0,4173 | 0,4714 |
| Frag5-0 | W2 initial | 0,1359 | 0,1737 | 0,8155 | 0,3739 |
| Frag5-0 | Moyenne locale | 0,1358 | 0,1751 | 0,8147 | 0,3693 |
| Frag5-0 | Écart-type local | 0,1359 | 0,1736 | 0,8156 | 0,3734 |
| Frag5-0 | Les deux | 0,1359 | 0,1748 | 0,8150 | 0,3697 |

- **Frag1-0** contient 406 052 pixels d’encre sur 744 671 (54,53 %). La précision moyenne initiale de 46,36 % est inférieure à cette proportion. La moyenne et l’écart-type CT locaux valent 23 788 et 7 830 contre 24 207 et 8 242 dans la normalisation du fragment.
- **Frag5-0** contient 149 840 pixels d’encre sur 793 608 (18,88 %). La précision moyenne initiale atteint 37,39 %. La moyenne et l’écart-type locaux valent 24 852 et 9 022 contre 25 642 et 9 067 pour le fragment.

Sur le plan CT central, l’écart-type est de 9 222 sur Frag1-0 et de 9 894 sur Frag5-0. Utiliser directement l’intensité pour classer l’encre donne des ROC-AUC de 0,517 et 0,494. La dispersion seule ne suffit pas à séparer les classes. Sur l’ensemble des quatre réglages, moins de 0,61 % des valeurs de chaque volume dans le masque valent zéro et moins de 0,15 % dépassent 200 avant saturation. Aucun écrêtage massif n’est visible.

## Pourquoi une bonne ROC-AUC peut masquer un échec

Contrôle ajouté après les mesures. Les pixels sont triés par score W2 décroissant. Les pourcentages indiquent la part d’encre parmi les pixels retenus.

| Zone | Premier 1 % | Premiers 5 % | Premiers 10 % | Zone entière |
|---|---:|---:|---:|---:|
| Frag1-0 | 14,36 % | 16,14 % | 27,03 % | 54,53 % |
| Frag5-0 | 0,69 % | 19,44 % | 30,56 % | 18,88 % |

Sur Frag5-0, le premier centile comprend seulement 55 pixels d’encre sur 7 936. L’ensemble des dix premiers centiles en comprend 24 254 sur 79 360. Un bon classement sur toutes les paires ne garantit donc pas que les premiers pixels à franchir un seuil seront encrés.

## Alignement des références

Les dimensions concordent sur chaque fragment pour les couches CT, le masque, le tracé et l’infrarouge. Une seconde reconstruction des coordonnées retrouve les mêmes étiquettes. Sur un cœur éloigné des bords, 81 décalages de l’IR ont été testés entre −32 et +32 pixels natifs par pas de 8 dans chaque direction.

| Zone | ROC-AUC noirceur IR à zéro | Meilleur score IR | Décalage IR (ligne, colonne) | Corrélation des gradients CT et IR à zéro | Maximum |
|---|---:|---:|---:|---:|---:|
| Frag1-0 | 0,9779 | 0,9779 | (0, 0) | −0,0280 | 0,0565 |
| Frag5-0 | 0,9968 | 0,9974 | (0, +8) | −0,0242 | 0,0269 |

Les tracés coïncident bien avec les zones sombres des photographies dont ils sont issus. Le gain de 0,0006 à +8 pixels sur Frag5-0 ne justifie pas de translation. Les maxima de corrélation des gradients CT et IR sont faibles et situés en bord de recherche, à (−32, −8) et (−32, +32). **L’alignement physique entre scanner et photographie reste incertain.** Aucune coordonnée n’a été modifiée.

## Effet sur les 20 zones de phase 24

| Réglage | Rappel | Précision | Taux de faux positifs | F1 |
|---|---:|---:|---:|---:|
| W2 initial | 16,33 % | 45,09 % | 2,85 % | 0,2398 |
| Moyenne locale | 16,30 % | 44,87 % | 2,87 % | 0,2391 |
| Écart-type local | 16,73 % | 45,30 % | 2,90 % | 0,2444 |
| Les deux | 16,79 % | 45,20 % | 2,92 % | 0,2449 |

Les deux corrections ensemble apportent 9 840 vrais positifs et 10 152 fausses alertes supplémentaires. Ces changements proviennent exclusivement des 18 autres zones. Sur ces seules zones, le rappel passe de 22,10 % à 22,73 % et le taux de faux positifs de 3,05 % à 3,13 %. Frag6-4 fournit à elle seule 11 837 vrais positifs supplémentaires. Le gain global est donc fragile.

## Reproduction et suite

- **3a2552d** · [Protocole](validation/phase25-protocol.md). **bf7636c** · [Calcul](validation/phase25.py) et tests. **70e6b19** · [Volumes et statistiques CT](validation/phase25-inputs.json). **568f8aa** · [Empreintes des cartes](validation/phase25-scores.json).
- **862250d** · [Résultats des variantes](validation/phase25-eval.json) et [81 décalages par zone](validation/phase25-geometry.json). **7c58645** · [Contrôle indépendant](validation/phase25_audit.py) et [classement des scores élevés](validation/phase25-rank-audit.json).
- Les 20 volumes témoins ont été reproduits octet par octet. Les deux répétitions GPU donnent un écart maximal nul. Le second calcul retrouve les 80 matrices de confusion et les ROC-AUC définies à moins de 10⁻¹² près. La suite standard hors réseau compte 372 succès, 13 tests ignorés et 8 désélectionnés.

Depuis la racine du dépôt, utiliser docs/validation/phase25.py avec prepare, run sous CUDA, geometry et eval, en donnant en second argument le dossier data historique. Pour le contrôle, utiliser docs/validation/phase25_audit.py avec le même dossier. Les artefacts de phase 24 sont nécessaires. Les modules précédents fournissent la lecture des volumes et le modèle vérifié. Seuls des résultats agrégés, des paramètres et des empreintes accompagnent le code.

**Suite proposée.** Vérifier des repères géométriques CT et IR indépendants du tracé d’encre. Sur Frag5-0, examiner si les scores extrêmes correspondent à des structures du papyrus ou à la grille de tuilage. Sur Frag1-0, tester la robustesse du classement au sens de profondeur. Réserver d’autres données avant toute décision de déploiement.

Données [EduceLab-Scrolls, Parsons et al. (2023)](https://arxiv.org/abs/2304.02084). Sources [Frag1](https://dl.ash2txt.org/fragments/Frag1/PHercParis2Fr47.volpkg/working/54keV_exposed_surface/) et [Frag5](https://dl.ash2txt.org/fragments/Frag5/PHerc1667Cr1Fr3.volpkg/working/PHerc1667Cr01Fr03_70keV_3.24um/surface_processing/).
