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
