# Phase 20 · Peut-on choisir l’ordre des couches sans annotations ?

**Conserver la lecture du papyrus vers l’air (Z_out) comme premier essai.** Sur six fragments EduceLab-Scrolls, choisir l’ordre dont les prédictions résistent le mieux à un déplacement de grille donne une ROC-AUC moyenne de 0,559, contre 0,693 pour Z_out. La stabilité spatiale seule ne permet donc pas de choisir le sens qui classe le mieux l’encre sur cet échantillon.

Sur **Frag3**, l’ordre opposé (Z_in) reste meilleur en moyenne aux trois profondeurs testées. Cette préférence varie localement. Un simple décalage uniforme de la fenêtre ne suffit pas à l’expliquer. Sur ce fragment, examiner les deux cartes et commencer par Z_in à la profondeur nominale.

## Comment le choix a été testé

Pour chaque ordre, on déplace de 128 pixels sur les deux axes une grille de tuiles de 256 pixels sans recouvrement. On compare les rangs des scores dans la zone commune. Un écart médian de corrélation de Spearman positif favorise Z_in. Les 33 zones contribuent au choix, avant toute sélection selon les annotations. La comparaison utilise ensuite les cartes au pas 128 des 26 zones évaluables de phase 19. Chaque fragment pèse autant dans la moyenne.

| Fragment | Écart de corrélation | Choix | ROC-AUC Z_out | ROC-AUC Z_in | Gain sur Z_out |
|---|---:|---|---:|---:|---:|
| Frag1 | 0,254 | Z_in | 0,562 | 0,555 | -0,007 |
| Frag2 | 0,120 | Z_in | 0,649 | 0,531 | -0,118 |
| Frag3 | 0,263 | Z_in | 0,721 | 0,822 | 0,101 |
| Frag4 | 0,151 | Z_in | 0,591 | 0,370 | -0,221 |
| Frag5 | 0,147 | Z_in | 0,838 | 0,275 | -0,563 |
| Frag6 | -0,092 | Z_out | 0,800 | 0,560 | 0,000 |

Le sélecteur retient le meilleur ordre sur Frag3 et Frag6. Frag5 montre la principale erreur. Z_in y résiste mieux au déplacement, mais sa ROC-AUC tombe à 0,275 contre 0,838 pour Z_out. Même en retirant Frag5, le sélecteur perd 0,049 en moyenne. La perte reste comprise entre 0,049 et 0,182 quel que soit le fragment retiré.

| Règle | Négatifs à plus de 301 µm | Tous les négatifs |
|---|---:|---:|
| Toujours Z_out | 0,693 | 0,676 |
| Toujours Z_in | 0,519 | 0,527 |
| Stabilité par fragment | 0,559 | 0,557 |
| Stabilité par région | 0,650 | 0,641 |

## Pourquoi Frag3 se distingue-t-il ?

Les quatre régions de Frag3 ont davantage de texture du côté des indices faibles. Le rapport des écarts-types médians des treize premiers et derniers plans varie de 4,29 à 7,33. Les autres fragments ont le même sens de contraste. Une inversion évidente de l’orientation physique paraît donc peu probable. Cette mesure ne garantit pas la position exacte de la surface.

Pour isoler l’effet de la profondeur, on déplace les 62 plans ensemble de trois couches natives de chaque côté, en gardant les mêmes pixels annotés et les mêmes paramètres du modèle. Les données additionnelles viennent des couches réelles 08 à 10 et 54 à 56. La fenêtre nominale reconstruite est identique octet par octet pour les quatre régions. Trois régions réunissent assez de positifs et de négatifs.

| Décalage en profondeur | Z_out | Z_in | Avantage Z_in | Régions favorisant Z_in |
|---|---:|---:|---:|---:|
| −9,72 µm | 0,781 | 0,820 | 0,039 | 2/3 |
| Nominal | 0,721 | 0,822 | 0,101 | 3/3 |
| +9,72 µm | 0,730 | 0,775 | 0,045 | 1/3 |

La région Frag3-1 change de préférence dans les deux directions. À +9,72 µm, sa ROC-AUC Z_in passe de 0,699 à 0,470, alors que celle de Frag3-0 monte de 0,796 à 0,915. La moyenne masque cette hétérogénéité. En réintégrant les négatifs proches de l’encre, l’avantage moyen de Z_in à −9,72 µm tombe à 0,003. Il serait prématuré de corriger la profondeur de tout le fragment.

## Limites et suite

Étude exploratoire du 13 décembre 2026. Le calcul du choix automatique n’utilise aucune annotation. Les performances antérieures étaient connues lors de la conception du test. Trois régions d’un fragment ne permettent pas d’établir une cause. Le modèle et les paramètres par défaut de l’application restent inchangés.

Le prochain test utile serait de mesurer localement la position de la surface à partir du scan seul, puis de vérifier sur des zones réservées si ce repère explique les changements de préférence. Les annotations ne doivent pas servir à choisir le décalage.

## Traçabilité

- [Protocole](validation/phase20-protocol.md) figé dans 6830865. [Script](validation/phase20.py) et [entrées](validation/phase20-inputs.json) dans 6217c7b.
- [Choix sans annotations](validation/phase20-choices.json) dans 43e4bbe. [Empreintes des cartes décalées](validation/phase20-depth.json) dans 14081fd. [Résultats détaillés](validation/phase20-eval.json) dans e069557.
- Les corrélations des 33 régions ont été recalculées à partir des rangs. Les deux tolérances, les empreintes des cartes et les ROC-AUC nominales ont été vérifiées. Suite standard hors réseau sous Windows, 343 réussites, 13 tests ignorés et 8 désélectionnés.
- Depuis la racine du dépôt, exécuter docs/validation/phase20.py avec les étapes prepare, select, depth et eval, en donnant en second argument le chemin du répertoire data historique. Employer Python avec CUDA pour select et depth. Les données locales de phase 19 sont nécessaires. Les étapes réécrivent leurs manifestes locaux.

Données [EduceLab-Scrolls, Parsons et al. (2023)](https://arxiv.org/abs/2304.02084). Les fichiers accompagnant ce rapport contiennent du code, des statistiques et des empreintes.
