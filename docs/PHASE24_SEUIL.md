# Phase 24 · Faut-il adapter le seuil à chaque zone ?

**Ne pas adopter la règle adaptative testée.** Sur 20 nouvelles zones d’EduceLab-Scrolls, le seuil fixe de 0,221 retrouve 14 560 pixels d’encre de plus que la règle locale et produit 7 829 fausses alertes de moins. C’est le meilleur compromis observé ici parmi les quatre méthodes. Il reste à valider sur d’autres fragments avant tout changement du logiciel.

## Résultats sur les mêmes pixels

Les 20 zones contiennent 2 129 093 pixels annotés comme encrés et 14 848 756 pixels sans encre annotée. Toutes les zones ont été conservées. Les résultats regroupent les effectifs avant le calcul des taux.

| Seuil | Rappel | Précision | Taux de faux positifs | F1 | Encre retrouvée | Fausses alertes |
|---|---:|---:|---:|---:|---:|---:|
| Initial 0,500 | 6,43 % | 45,87 % | 1,09 % | 0,113 | 136 919 | 161 555 |
| Référence 0,235 | 15,16 % | 45,35 % | 2,62 % | 0,227 | 322 851 | 389 107 |
| Adaptatif | 15,65 % | 43,59 % | 2,90 % | 0,230 | 333 117 | 431 157 |
| Fixe réoptimisé 0,221 | 16,33 % | 45,09 % | 2,85 % | 0,240 | 347 677 | 423 328 |

Le rappel donne la part d’encre retrouvée. La précision donne la part des détections confirmées. Le taux de faux positifs rapporte les fausses alertes aux pixels sans encre annotée. Les critères expérimentaux imposent une précision d’au moins un tiers et un taux de faux positifs d’au plus 3 % sur l’ensemble.

Par rapport à 0,235, l’adaptation récupère 10 266 pixels d’encre supplémentaires et ajoute 42 050 fausses alertes. Le gain de rappel de **0,48 point** a un intervalle descriptif à 95 % allant de −1,77 à +3,03 points. À poids égal par fragment, le rappel baisse de 9,84 % à 9,55 %. Le seuil de 0,221 ajoute 24 826 vrais positifs et 34 221 fausses alertes par rapport à 0,235. Il manque encore 83,67 % des pixels d’encre annotés.

## D’où vient le gain apparent ?

Les deux dernières colonnes donnent les écarts de l’adaptatif par rapport à 0,235. Un écart négatif indique moins de pixels signalés.

| Fragment | Zones | Rappel 0,235 | Rappel local | Rappel 0,221 | Écart vrais positifs | Écart fausses alertes |
|---|---:|---:|---:|---:|---:|---:|
| Frag1 | 1 | 0,00 % | 0,00 % | 0,00 % | 0 | 0 |
| Frag2 | 6 | 1,92 % | 0,47 % | 2,18 % | -4562 | -2229 |
| Frag3 | 1 | 3,60 % | 0,28 % | 4,56 % | -4484 | -7690 |
| Frag4 | 6 | 10,42 % | 8,70 % | 10,81 % | -9055 | -21145 |
| Frag5 | 1 | 0,00 % | 0,00 % | 0,00 % | 0 | 0 |
| Frag6 | 5 | 43,07 % | 47,83 % | 46,53 % | 28367 | 73114 |

Frag6 est le seul fragment où la règle locale augmente le rappel. Elle y ajoute 28 367 vrais positifs et 73 114 fausses alertes. Sans Frag6, le gain global devient une perte de 1,18 point. Sur Frag3, la règle relève le seuil à 0,304 et ne retrouve que 378 pixels d’encre sur les 4 862 retrouvés à 0,235. Sur Frag1 et Frag5, les quatre méthodes ne signalent aucun pixel. Ces trois fragments ne comptent chacun qu’une zone de validation.

## Comment les seuils ont été déterminés

Le [protocole](validation/phase24-protocol.md) réserve [20 fenêtres](validation/phase24-plan.json) à au moins 64 pixels natifs des fenêtres antérieures. Le développement utilise les 48 zones des phases 22 et 23. Les six fragments sont connus. Cette validation spatiale ne démontre pas la généralisation à de nouveaux fragments. Les annotations peuvent être incomplètes.

La règle emploie deux caractéristiques des pixels valides. C mesure le contraste CT, entre les 90e et 10e percentiles de l’intensité moyenne des plans W2 d’indices 30 et 31. P désigne le 95e percentile des scores du modèle. Chaque variable est centrée par sa médiane de développement, divisée par son écart interquartile, puis limitée à ±2.

- C normalisé = (C − 82) / 19,625.
- P normalisé = (P − 0,1676111862) / 0,1521386735.
- Seuil = 0,300 + 0,030 × C normalisé − 0,060 × P normalisé, arrondi au millième et borné entre 0,120 et 0,500. Les [seuils réellement appliqués](validation/phase24-thresholds.json) vont de 0,174 à 0,337.

Sur 1 476 règles examinées, 792 satisfont les contraintes sur le développement. La règle retenue maximise le nombre de vrais positifs sous ces contraintes. Son rappel de développement atteint 15,03 % pour 2,93 % de faux positifs. En réajustant la règle sur cinq fragments pour prédire le sixième à tour de rôle, le taux de faux positifs monte à 7,36 % et la précision chute à 32,11 %. Les deux limites sont alors dépassées. Les paramètres n’ont pas été ajustés après ce contrôle.

## Décision et vérifications

Les limites globales sont respectées sur les 20 zones, mais trois conditions échouent. La borne basse du gain est négative, retirer Frag6 inverse le résultat et le seuil fixe réoptimisé obtient un meilleur rappel. Les intervalles reposent sur 9 999 tirages par fragment avec remise. Avec six fragments, ils restent descriptifs.

- **edcf1c3** · Protocole et plan. **5140ef4** · [Paramètres et validation croisée](validation/phase24-fit.json).
- **23bf406** · [Calcul et tests](validation/phase24.py). **7e5dc4c** · [Empreintes des entrées](validation/phase24-inputs.json). **94bfa75** · [Cartes](validation/phase24-scores.json) et seuils enregistrés avant lecture des annotations de validation.
- **719429d** · [Résultats détaillés](validation/phase24-eval.json). Un calcul indépendant par tri des scores retrouve la même règle et les 80 matrices de confusion. La suite standard hors réseau compte 367 succès, 13 tests ignorés et 8 désélectionnés.

Pour reproduire les calculs, lancer docs/validation/phase24.py depuis la racine du dépôt avec les étapes fit, download, prepare, run sous CUDA, freeze et eval. Passer le dossier data historique en second argument. Les artefacts des phases 22 et 23, les masques historiques et le modèle A vérifié sont nécessaires. Conserver les manifestes originaux avant toute réexécution.

**Prochaine vérification proposée.** Vérifier pourquoi les scores de Frag1 et Frag5 restent sous les seuils malgré la présence d’encre annotée, notamment l’alignement des tracés et la distribution des scores. Garder ces zones pour le diagnostic et réserver de nouvelles données pour toute décision future.

Données [EduceLab-Scrolls, Parsons et al. (2023)](https://arxiv.org/abs/2304.02084). [Conditions](https://dl.ash2txt.org/LICENSE.txt). Seuls des résultats agrégés, des paramètres, des empreintes et du code accompagnent le rapport.
