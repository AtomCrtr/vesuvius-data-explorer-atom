# Encre visible avant et après `tifxyz_snap`

Protocole figé le 22 décembre 2026, avant toute comparaison. Script :
[`T10_ink_after_snap.py`](T10_ink_after_snap.py). Suite de la
[comparaison des recalages](T10-comparaison-tifxyz-snap-protocole.md).

## Question

Un segment mieux placé dans sa feuille donne-t-il une détection d'encre plus juste ?

## Faisabilité (vérifiée)

- **Modèle.** [`scrollprize/ink_9um`](https://huggingface.co/scrollprize/ink_9um), `hybrid_3d2d-seed43`,
  étape 20 000 (SHA-256 `b89b2ebc…0bdf1c9`), celui des cartes publiées sur PHerc0814. Code : villa, branche
  `merge-ink-pipelines`, commit `47a9c37f6f8e99afdab47bb46ad425aa726f5dc0`. Il tourne sans carte graphique, à
  0,23 s par tuile. Sur une zone de 512 × 512 pixels, il reproduit la carte publiée (corrélation 0,9998).
- **Rendu.** Notre rendu du CT le long des normales reproduit le volume de surface publié (corrélation 0,98).
  Sur une zone hors échantillon, la carte d'encre qui en découle est corrélée à 0,93 à la carte publiée, hors
  d'une marge de 65 pixels où les tuiles du modèle se recouvrent mal. Cette marge n'est pas notée.
- **Référence.** Deux cartes d'encre publiées, faites par d'autres modèles sur d'autres scans du même
  rouleau, à 1,129 et 2,399 µm. Elles ne sont fiables que là où elles concordent.

## Échantillon

Volume `20250804134230` de PHerc0814 (9,362 µm). Pour chaque segment qui a une carte `ink_9um` publiée, la
fenêtre de 64 × 96 points où les deux cartes fines sont le mieux corrélées (grille de 16 points, au moins 60 % de
pixels communs), si cette corrélation atteint 0,5. Il en reste 11. La carte à 9 µm n'a pas servi à ce choix.

## Mesure

La même fenêtre est rendue sur le segment **publié** et après **`tifxyz_snap`** (mode par défaut), avec les
mêmes normales, puis passée dans le modèle. Chaque rendu est fait à trois profondeurs (−3, 0 et +3 voxels),
car le modèle est sensible à un décalage constant et `tifxyz_snap` vise une autre profondeur.

Pixels de référence : **encre** si les deux cartes fines dépassent 127 sur 255, **sans encre** si les
deux sont entre 6 et 79. Les autres sont ignorés. Le score est l'AUC, sur les mêmes pixels pour les deux variantes.

Pour chaque segment, la profondeur de chaque variante est celle qui donne la meilleure AUC moyenne sur
**les autres segments**.

## Règle de décision

`tifxyz_snap` **améliore** l'encre si l'AUC monte sur au moins 9 segments sur 11 et si le gain médian atteint
0,02. Il la **dégrade** dans le cas symétrique. Sinon, aucun effet n'est démontré. Il faut au moins 9
segments mesurés ; à 9 ou 10, il en faut 8 ou 9 dans le même sens.

Contrôle : à profondeur 0, le segment publié doit redonner la carte publiée (corrélation d'au moins 0,85, hors marge),
sinon le segment est exclu et signalé.

Rapportés sans seuil : AUC à chaque profondeur, gain à profondeur 0. Rien ne change après les mesures.

## Limites connues d'avance

- Les cartes de référence viennent de modèles, pas d'une lecture humaine, et de rendus faits sur le
  segment **publié** : cela peut avantager la variante publiée.
- `ink_9um` a été entraîné sur des segments non recalés, dont un de ce rouleau.
- Un seul volume et un seul modèle ; des segments qui peuvent se recouvrir.

## Résultats (22 décembre 2026)

**Selon la règle figée, `tifxyz_snap` dégrade la détection d'encre.** L'AUC baisse sur les 9 segments
mesurés, avec une perte médiane de 0,048 (0,088 à profondeur 0). Deux segments sont exclus par le contrôle ;
à profondeur 0, ils baissent aussi.

| Segment | Contrôle | AUC publié | AUC `tifxyz_snap` | Écart | Écart à profondeur 0 |
|---|---:|---:|---:|---:|---:|
| 20250925161630 | 0,910 | 0,72 | 0,60 | −0,118 | −0,124 |
| 20250925182632 | 0,931 | 0,71 | 0,62 | −0,090 | −0,066 |
| 20250925212701 | 0,891 | 0,64 | 0,60 | −0,040 | +0,005 |
| 20250925222237 | 0,883 | 0,74 | 0,69 | −0,048 | −0,090 |
| 20250926051122 | 0,901 | 0,71 | 0,60 | −0,105 | −0,088 |
| 20250926165636 | 0,839 | exclu | exclu | – | −0,081 |
| 20250926203608 | 0,871 | 0,65 | 0,52 | −0,135 | −0,135 |
| 20250928235953 | 0,931 | 0,68 | 0,66 | −0,019 | −0,050 |
| 20250929040153 | 0,924 | 0,73 | 0,69 | −0,042 | −0,100 |
| 20250930083742 | 0,848 | exclu | exclu | – | −0,077 |
| 20251001060526 | 0,886 | 0,74 | 0,71 | −0,031 | −0,060 |

La détection reste modeste dans les deux cas : AUC moyenne de 0,71 pour le segment publié et de 0,64 au mieux
après `tifxyz_snap`, toutes profondeurs comprises.

## Pourquoi : diagnostic décidé après coup

Script : [`T10_ink_diagnostic.py`](T10_ink_diagnostic.py), sur le centre (40 × 64 points) des 4 premières
fenêtres mesurées. Les AUC diffèrent donc du tableau précédent.

| Segment | Publié | Publié, à la profondeur médiane de snap | Snap | Snap recentré | Snap lu tous les 20 voxels, recentré | Snap lissé, recentré |
|---|---:|---:|---:|---:|---:|---:|
| 20250925161630 | 0,57 | 0,57 | 0,51 | 0,55 | 0,60 | 0,63 |
| 20250925182632 | 0,69 | 0,74 | 0,60 | 0,62 | 0,67 | 0,71 |
| 20250925212701 | 0,64 | 0,64 | 0,68 | 0,68 | 0,66 | 0,65 |
| 20250925222237 | 0,74 | 0,71 | 0,67 | 0,67 | 0,70 | 0,76 |

- **La profondeur n'est pas en cause.** `tifxyz_snap` décale la surface de 0,6 à 1,4 voxel en médiane.
  Annuler ce décalage ne rattrape presque rien.
- **L'irrégularité l'est probablement.** Deux points distants de 20 voxels sont décalés l'un par rapport à
  l'autre de 3 à 4 voxels ou plus dans 5 % des cas. Le modèle lirait alors des couches hachées.
  Un segment sur les 4 contredit cette explication : sur 20250925212701, la sortie brute fait mieux que la surface publiée.
- **Lisser la correction** (gaussienne, écart type de 40 voxels) rend une AUC au moins égale à celle du segment
  publié sur les 4 segments (gain médian de 0,02). C'est une piste, pas un résultat : 4 fenêtres,
  réglage choisi après coup et non comparé à d'autres. **Testée ensuite sur des zones neuves, elle n'est pas
  confirmée** ([essai du 23 décembre 2026](T10-encre-snap-lisse.md)).

## Portée

L'essai ne dit pas que `tifxyz_snap` place mal les segments : il montre que sa sortie brute, en mode par
défaut, sert mal ce modèle d'encre. Les limites annoncées plus haut restent entières, surtout la
référence, calculée sur les segments publiés. `ink_9um` a aussi été entraîné sur des surfaces lisses.

Données : [t10-encre-apres-snap.json](t10-encre-apres-snap.json).
