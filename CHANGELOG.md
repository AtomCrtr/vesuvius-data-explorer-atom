# Journal des versions

## 0.2.2 (26 décembre 2026)

Publiée sur [GitHub](https://github.com/AtomCrtr/vesuvius-data-explorer-atom/releases/tag/v0.2.2).
**À savoir avant de mettre à jour :** certains contrôles qui répondaient `pass` répondent maintenant `warn`.
Pas sur PyPI : installer depuis le tag, comme dans le [guide](docs/guide.md#1-installer).

- **Contrôle qualité : plus de « tout va bien » quand rien n'a pu être vérifié.** `warn` pour un volume dont
  toutes les ROI échantillonnées sont du fond, pour une surface sans point valide et pour une surface
  entièrement hors du volume. Le code de sortie reste 0 (`warn` n'est pas un échec).
- `vesuvius-qc` refuse une taille de voxel nulle ou négative et des limites de dérive ou de déplacement négatives.
- Les dossiers manquants de `-o` et `--html` sont créés, au lieu de perdre le contrôle à l'écriture.
- **Correction du tri :** les surfaces de PHerc1203 avaient été manquées ; 13 passent le seuil.
  [Détail](docs/validation/TRI-PLACEMENT.md#correction--pherc1203)
  Lues ensuite, sans ligne de lettres. [Bilan](docs/validation/LETTRES-bilan.md)
  `surface_watch.py` signale les surfaces et volumes nouvellement publiés.
- **Intégration continue.** Actions GitHub officielles mises à jour.

## 0.2.1 (24 décembre 2026)

Publiée sur [GitHub](https://github.com/AtomCrtr/vesuvius-data-explorer-atom/releases/tag/v0.2.1).
Pas encore sur PyPI : installer depuis le tag, comme dans le [guide](docs/guide.md#1-installer).

- **Recalage des segments** (`vesuvius-qc carte --recaler`). Chaque tuile fiable est désormais
  déplacée en bloc, sans atténuation à l'intérieur de la tuile. Les tuiles isolées reçoivent ainsi
  toute leur correction. En contrepartie, le maillage forme une marche à la frontière avec les tuiles
  gelées, au plus égale au plafond de 50 µm.
  [Validation](docs/validation/T10-carte-alignement.md#7-correctif-de-la-transition-et-critère-2b-révisé)
- **Intégration continue.** La suite tourne sous Python 3.11, 3.12 et 3.13, ainsi que sous Windows.
  Les deux tests réseau qui attendaient un volume réel sont maintenant exécutés chaque semaine.
- **Comparaison avec `tifxyz_snap`.** Sur 9 segments de PHerc0814, l'outil de ScrollFiesta place
  mieux les segments que notre recalage.
  [Résultats](docs/validation/T10-comparaison-tifxyz-snap-protocole.md)
- **Contrôle après `tifxyz_snap`.** La carte d'alignement ne repère pas mieux les erreurs restantes
  qu'un indice tiré de cet outil. [Résultats](docs/validation/T10-controle-apres-snap.md)
- **Encre après `tifxyz_snap`.** Sur 9 segments mesurés, la sortie brute de cet outil dégrade la détection
  d'encre du modèle `ink_9um`. [Résultats](docs/validation/T10-encre-apres-snap.md)
  Lisser la correction évite cette perte, mais n'apporte pas de gain démontré.
  [Résultats](docs/validation/T10-encre-snap-lisse.md)
- **Comparaison de quatre modèles d'encre à 9 µm.** `argus-v3` et `reader-v3` dépassent nettement `ink_9um` sur
  des segments absents de leur entraînement. [Résultats](docs/validation/ENCRE-comparaison-modeles-9um.md)
  Combiner `argus-v3` et `reader-v4` réduit trop peu les fausses traces pour être utile.
  [Résultats](docs/validation/ENCRE-combinaison-argus-reader.md)
  Le classement tient face à des lettres tracées à la main, sur cinq segments.
  [Résultats](docs/validation/ENCRE-annotations-humaines.md)
- **Recherche de lettres dans PHerc0813 :** aucune ligne de lettres trouvée sur dix surfaces,
  un peu moins bien placées que celles où des lettres se lisent.
  [Résultat](docs/validation/LETTRES-PHerc0813.md)
- **Tri par placement** de 531 surfaces de six rouleaux : PHerc0800 en tête, score encore fragile.
  [Classement](docs/validation/TRI-PLACEMENT.md)
  Aucune ligne de lettres trouvée sur ses dix surfaces les mieux notées.
  [Résultat](docs/validation/LETTRES-PHerc0800.md)
  Vingt surfaces de plus, sur trois rouleaux, sans ligne de lettres confirmée. Toutes les surfaces
  retenues par le tri sont lues. [Bilan](docs/validation/LETTRES-bilan.md)
- **Documentation.** Phases 17 à 28 indexées, feuilles de route à jour.

## 0.2.0 (21 novembre 2026, tag seulement)

Catalogue officiel, lecture partielle OME-Zarr avec cache local, contrôle qualité dans napari et en
ligne de commande, surfaces VC3D, contrôle en lot, carte d'alignement et comparaison de cartes d'encre.
