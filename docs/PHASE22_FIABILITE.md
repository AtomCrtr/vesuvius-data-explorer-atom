# Phase 22 · Où vérifier les prédictions d’encre ?

**Sur les six fragments EduceLab-Scrolls, examiner les 20 % de surface les plus proches du seuil de décision permet de retrouver en moyenne 38,0 % des erreurs.** Le désaccord après retournement horizontal en repère 32,6 %. Un tirage uniforme en retrouverait 20 % en moyenne. La méthode par retournement échoue au critère préétabli de supériorité sur la proximité du seuil.

La vue napari signale des zones à examiner. Aucune des deux méthodes ne fournit une probabilité d’erreur calibrée. Sur Frag3, les deux sélections captent moins d’erreurs que le tirage uniforme attendu. **Ne pas écarter les zones non signalées.**

## Ce que mesure le résultat

Pour chaque zone, on divise le nombre de pixels mal classés dans la sélection par le nombre total de pixels mal classés. On calcule la moyenne des zones de chaque fragment, puis la moyenne des six fragments. Les pourcentages expriment la part des erreurs retrouvées, pas la proportion d’erreurs parmi les pixels signalés. Les erreurs désignent des désaccords avec les tracés publiés.

| Fragment | Zones retenues | Retournement | Proximité du seuil |
|---|---:|---:|---:|
| Frag1 | 3/4 | 31,1 % | 32,4 % |
| Frag2 | 6/6 | 20,2 % | 22,3 % |
| Frag3 | 3/3 | 16,4 % | 16,8 % |
| Frag4 | 5/6 | 36,8 % | 39,8 % |
| Frag5 | 1/1 | 49,5 % | 73,9 % |
| Frag6 | 4/6 | 41,7 % | 42,6 % |
| **Moyenne** | **22/26** | **32,6 %** | **38,0 %** |

Le gain de la proximité du seuil sur le retournement est de 5,35 points, avec un intervalle descriptif à 95 % de 0,99 à 13,12 points. La différence reste positive si l’on retire chaque fragment à tour de rôle. Sans Frag5, représenté par une seule zone, elle tombe à 1,53 point. Le gain sur le tirage uniforme atteint 17,95 points [5,05 à 33,50]. Ces intervalles proviennent de 9 999 tirages appariés par fragment, sur seulement six fragments.

## Le seuil manque la majorité de l’encre

Au seuil de 0,5, sur les 26 zones regroupées pixel par pixel, le modèle A détecte 227 243 des 3 250 270 pixels annotés comme encrés, soit **7,0 % de rappel**. Il manque 3 023 027 pixels annotés et produit 196 881 faux positifs. Dans 17 zones contenant de l’encre, aucun pixel annoté comme encré n’atteint le seuil. Ce décompte global répond à une autre question que la moyenne par fragment ci-dessus.

| Contrôle | Zones | Retournement | Proximité du seuil |
|---|---:|---:|---:|
| Fausses alertes | 7 | 86,0 % | 90,0 % |
| Encre manquée | 21 | 30,0 % | 35,3 % |
| Négatifs à plus de 301 µm | 22 | 31,7 % | 37,1 % |
| Au moins 1 000 pixels de chaque classe | 21 | 31,5 % | 36,7 % |

Les sélections ne changent pas entre les contrôles. Les résultats sur les fausses alertes concernent seulement sept zones de quatre fragments. Sur Frag3, aucun des 293 554 pixels annotés comme encrés n’est correctement détecté au seuil fixé. La proximité de 0,5 sélectionne surtout les scores les plus élevés quand presque tous restent sous le seuil. Elle ne suffit donc pas à repérer les omissions les plus marquées.

## Méthode et traçabilité

1. **Réserver 26 zones.** Sélection par masque à au moins 64 pixels natifs des fenêtres des phases 11 à 21. Les fragments sont connus et les annotations avaient servi dans d’autres zones. Le [protocole](validation/phase22-protocol.md) et les [coordonnées](validation/phase22-plan.json) ont été figés dans dd0b483.
2. **Produire deux prédictions par zone.** Le modèle A reçoit la surface nominale en ordre papyrus vers air, avec la normalisation W2, des tuiles de 256 px espacées de 128 px et une fusion de Hann. La seconde passe retourne la pile de gauche à droite. On réaligne sa sortie avant de calculer la différence absolue. La prédiction évaluée reste celle de la première passe.
3. **Sélectionner sans annotations.** Les signaux sont la différence absolue et la proximité du seuil, égale à 1 − 2 × |score − 0,5|. Chaque signal est lissé par gaussienne de sigma 8 px en tenant compte du masque valide. On retient les 20 % les plus élevés dans chaque zone. Les [entrées](validation/phase22-inputs.json) et [empreintes des sélections](validation/phase22-scores.json) ont été enregistrées dans ec394ad et 6dce9a7 avant évaluation.
4. **Évaluer et vérifier.** Quatre zones ont moins de 100 erreurs (0, 0, 3 et 0). Leurs effectifs restent dans les [résultats détaillés](validation/phase22-eval.json), commit 96539e5. Un calcul indépendant par matrice de confusion reproduit les deux moyennes. Six nouveaux tests couvrent séparation spatiale, retournement, masques, égalités, comptage et pondération. La suite standard totalise 355 réussites, 13 tests ignorés et 8 désélectionnés.

## Examiner les cartes dans napari

La vue expérimentale s’ouvre depuis la copie de travail qui contient les cartes locales. Utiliser le lanceur PowerShell fourni dans le dossier des livrables, par exemple depuis ce dossier.

~~~powershell
.\Ouvrir-Phase22.ps1 -Zone Frag3-1
~~~

Les identifiants sont propres à cette phase. Les plages vont de 0 à 3 pour Frag1, 0 à 5 pour Frag2 et Frag4, 0 à 2 pour Frag3, 0 pour Frag5 et 0 à 5 pour Frag6. Le lanceur dépend de l’environnement Python local et des fichiers de cette machine.

Le score initial est en gris. La sélection par proximité du seuil apparaît en cyan. Désactiver cette couche puis activer la sélection en magenta pour le retournement. Les deux cartes continues sont disponibles séparément. La vue a été vérifiée sur données synthétiques et sur Frag3-1. Elle ne modifie pas le plugin installé.

Pour reproduire depuis le dépôt, exécuter [phase22.py](validation/phase22.py) avec les étapes download, prepare, run sous CUDA, puis eval. Le second argument est le dossier data historique. Pour consulter une carte déjà calculée, utiliser show et son identifiant à la place du dossier. Les modules des phases antérieures sont nécessaires.

**Suite proposée.** Évaluer la calibration du seuil sur un ensemble de développement distinct et réserver des fragments ou des zones indépendantes pour la vérification finale. Les scores de classement ROC-AUC obtenus précédemment ne garantissent pas qu’un seuil de 0,5 soit adapté.

Données [EduceLab-Scrolls, Parsons et al. (2023)](https://arxiv.org/abs/2304.02084). [Conditions](https://dl.ash2txt.org/LICENSE.txt). Les images et les prédictions restent locales.
