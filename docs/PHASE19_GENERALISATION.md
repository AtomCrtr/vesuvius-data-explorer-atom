# Phase 19 · L’ordre des couches sur six fragments

**Sur 26 nouvelles zones d’EduceLab-Scrolls, le modèle A classe en moyenne mieux l’encre en allant du papyrus vers l’air. Frag3 fait exception dans ses trois zones évaluables.** Au pas de 128 px, la ROC-AUC moyenne atteint 0,693 dans ce sens (Z_out) et 0,519 dans le sens opposé (Z_in). Le gain de 0,175 est inférieur à celui de 0,302 observé sur PHerc0343P. Les deux expériences emploient des acquisitions, des préparations et des agrégations différentes.

**Décision pratique.** Utiliser Z_out au pas 128 comme premier essai. Sur Frag3, conserver les deux cartes et vérifier Z_in en priorité. Ne pas inverser systématiquement les fichiers. Sur ces six piles, le côté air retenu en phases 13 et 14 se situe aux indices élevés. Sur PHerc0343P, il se situe aux indices faibles.

## Résultats par fragment

Les colonnes indiquent des ROC-AUC moyennes par région. Δ mesure Z_out moins Z_in au pas 128. La dernière colonne réintègre les négatifs proches de l’encre.

| Fragment | Zones retenues | Z_out 128 | Z_in 128 | Δ à 301 µm | Z_out 256 | Z_in 256 | Δ à 0 µm |
|---|---:|---:|---:|---:|---:|---:|---:|
| Frag1 | 5/6 | 0,562 | 0,555 | 0,007 | 0,581 | 0,564 | -0,030 |
| Frag2 | 5/6 | 0,649 | 0,531 | 0,118 | 0,646 | 0,523 | 0,116 |
| Frag3 | 3/4 | 0,721 | 0,822 | -0,101 | 0,685 | 0,740 | -0,095 |
| Frag4 | 4/6 | 0,591 | 0,370 | 0,221 | 0,533 | 0,360 | 0,214 |
| Frag5 | 3/5 | 0,838 | 0,275 | 0,563 | 0,762 | 0,457 | 0,509 |
| Frag6 | 6/6 | 0,800 | 0,560 | 0,241 | 0,782 | 0,530 | 0,178 |
| **Moyenne par fragment** | **26/33** | **0,693** | **0,519** | **0,175** | **0,665** | **0,529** | **0,149** |

Z_out arrive en tête sur 18 des 26 régions et sur cinq des six fragments. Les trois écarts sur Frag3 valent −0,112, −0,055 et −0,137. Frag1 est presque à égalité et change de signe quand on réintègre les négatifs proches. Sur Frag5, les trois écarts dépassent 0,49. Le recouvrement apporte en moyenne 0,029 à Z_out et coûte 0,010 à Z_in.

## Quelle confiance accorder au gain ?

Le bootstrap descriptif de 9 999 tirages par fragment donne un intervalle à 95 % de **0,025 à 0,348** pour l’écart principal. En retirant un fragment à la fois, le gain moyen varie de 0,097 sans Frag5 à 0,230 sans Frag3. Avec tous les négatifs, l’intervalle passe à 0,007–0,309.

Un contrôle supplémentaire, décidé après les mesures, nuance ce résultat. Parmi les 64 façons de permuter les signes des six écarts, 6 donnent une moyenne au moins aussi grande en valeur absolue (p bilatéral de 0,094 sous hypothèse de symétrie). Six fragments offrent peu de précision. Les deux calculs restent exploratoires.

## Sélection et limites

Le [catalogue](https://dl.ash2txt.org/fragments/) et la [liste publique d’entraînement](https://github.com/ScrollPrize/villa/blob/c8f3ba45304f0a317a49a155929e30d294f201eb/deprecated/ink-detection/train_resnet3d_3d_decoder.py#L200-L207) ne permettent pas d’établir l’indépendance d’une autre pile comparable à 2 µm. PHerc0009B et PHerc0500P2 présentent des liens avec l’entraînement. Les six fragments historiques ne sont pas explicitement désignés dans cette liste, mais les identifiants opaques et le préentraînement empêchent de certifier leur exclusion.

Il s’agit d’une réplication spatiale non aveugle. Les annotations de ces fragments avaient déjà servi aux phases 12 à 16. Les 33 fenêtres sont séparées des zones de mesure antérieures par au moins 64 pixels natifs. La sélection privilégie une bonne couverture du masque dans deux bandes distantes. Elle ne constitue pas un échantillon aléatoire du papyrus.

Sur chaque grille 1 024 × 1 024, les quatre cartes partagent les mêmes pixels valides. Les négatifs principaux se trouvent à plus de 301 µm de l’encre. Sept régions ont moins de 1 000 positifs et sont exclues sans remplacement. Les effectifs figurent dans les [mesures](validation/phase19-eval.json). Chaque région retenue a le même poids au sein d’un fragment, puis les six fragments ont le même poids.

## Reproduction et contrôles

- **79be5cc** fixe le [protocole](validation/phase19-protocol.md) et les [coordonnées](validation/phase19-plan.json) avant les calculs.
- **59637af** ajoute les contrôles et les calculs appariés. **f116d24** enregistre les [empreintes des entrées](validation/phase19-inputs.json).
- **2b0effd** fige les [132 cartes](validation/phase19-scores.json) avant relecture des annotations. **c8c704b** enregistre les résultats.
- Les ROC-AUC calculées sur 4 096 classes concordent avec un décompte des paires à 10⁻¹² près. Les 33 empreintes de volumes, les distances aux anciennes zones et la moyenne principale ont été revérifiées. Suite standard hors réseau sous Windows, 340 réussites, 13 tests ignorés et 8 désélectionnés.

Le [script](validation/phase19.py) reprend les masques et annotations des phases 11, 13 et 14 et le modèle vérifié de la phase 6. Depuis la racine du dépôt, passer en second argument le chemin du répertoire data historique. Employer les étapes prepare, run sous CUDA, puis eval. Préserver une copie des manifestes avant toute nouvelle exécution. La préparation utilise requests et les dépendances des étapes précédentes.

**Suite scientifique.** Rechercher un échantillon annoté dont l’exclusion de l’entraînement est documentée. Figer l’orientation avant toute lecture de ses annotations. Ne pas utiliser Frag3 pour régler le modèle puis le compter comme test indépendant.

Données [EduceLab-Scrolls, Parsons et al. (2023)](https://arxiv.org/abs/2304.02084). [Conditions d’utilisation](https://dl.ash2txt.org/LICENSE.txt). Seuls des résultats agrégés, des paramètres et des empreintes accompagnent cette note.
