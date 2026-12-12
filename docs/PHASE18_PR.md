# Phase 18 · Comparaison appariée sur PHerc0343P

Les six cartes CUDA et les deux témoins sont évalués sur les mêmes pixels par support. L’ordre 63 → 02 gagne 0,3021 de ROC-AUC au pas 128 sur la grille native. La reconstruction du support externe dépasse la tolérance de 2 %. Les chiffres externes restent indicatifs.

[Rapport](PHASE18_REPRODUCTION_343P.md) · [Brouillon non envoyé](PHASE18_COMMUNITY_FOLLOWUP.md)

Les commits 2db6beb, 02cd6ae et 70f49b1 séparent le gel des cartes, le choix des pixels et les mesures. Les fichiers lourds restent hors Git. Aucun seuil ni code du modèle n’a changé.

Tests hors réseau réussis, avec 336 succès en environnement standard et 399 avec napari sous Windows.
