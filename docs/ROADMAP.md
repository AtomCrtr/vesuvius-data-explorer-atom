# Feuille de route

Objectif : un outil d'**exploration** et de **contrôle qualité** des données CT du Vesuvius
Challenge, basé sur napari ([ADR 0001](adr/0001-napari-interface-principale.md)).

## Rôles et méthode

- **Product Owner** : objectifs scientifiques, arbitrages, validation des fonctionnalités.
- **Orchestrateur** : architecture, découpage, spécifications (`docs/tasks/`), revue de code.
- **Développeur** : implémentation, tests, documentation, une branche par tâche.

Cycle : spécification dans `docs/tasks/` → branche dédiée → pull request → revue → corrections →
fusion après validation.

## Décisions du Product Owner

- **Interface :** napari, application de bureau ([ADR 0001](adr/0001-napari-interface-principale.md)).
  L'app Streamlit d'origine est retirée depuis T5.
- **Fond masqué :** la valeur 0 des volumes `*-masked.zarr` est du fond, exclue des contrôles
  d'intensité (réglable par TOML). Validé sur PHerc0332 ([T3](validation/T3-donnees-reelles.md)).
- **Seuils QC :** provisoires, à réviser sur davantage de volumes réels. `surface.valid` est
  informatif depuis T5 ; `surface.holes` note les trous intérieurs.
- **Surfaces (T5) :** seules les copies `tifxyz-transformed` sont superposées ; budget de 64 Mio par
  grille, lecture décimée au-delà ; Pillow et scipy dans le cœur. Écarts acceptés : trace sur la
  coupe calculée par le plugin ; `surface.normal_flips` local (warn 0,5 %, fail 2 %).
- **Alignement (T5.1) :** pic de brillance le plus proche ; 36 patchs par défaut, budget de
  80 Mi-voxels (écarts acceptés) ; notation décidée le 18 novembre 2026 après deux calibrations
  (option 1) : `warn` au-delà de 30 µm si la proéminence est ≥ 1,0 et la taille de voxel connue ; un saut de feuille entière n'est pas détectable ; portée ±200 µm, voxel ≤ 10 µm.
- **Performance (T6) :** lecture Zarr directe (Dask conservé dans l'API `open_multiscale`), cache
  local de chunks activé par défaut (10 Gio, 30 jours, bouton pour le vider), 64 lectures
  concurrentes, contraste initial hors fond.
- **Accès aux données :** HTTPS accepté pour le seul domaine officiel `data.aws.ash2txt.org` ;
  codec `vc-delta3d` pris en charge en option (extra `[vcdelta3d]`, Python 3.12 ou plus).
- **Positionnement :** pas de concurrence avec `vesuvius-gui` sur la vitesse de navigation ; la valeur
  du projet est le contrôle qualité reproductible dans l'écosystème Python et napari.

## Tâches

| # | Tâche | Statut |
|---|---|---|
| T1 | [Cœur sans interface + accès aux données réelles](tasks/T1-core-donnees-reelles.md) | Fusionnée (PR #3) |
| T1.1 | [Corrections de revue : OME-NGFF 0.5, chemin inexistant](tasks/T1.1-corrections-revue-t1.md) | Fusionnée (PR #5) |
| T2 | [Plugin napari minimal : ouvrir un OME-Zarr réel multi-échelles](tasks/T2-plugin-napari-minimal.md) | Fusionnée (PR #6) |
| T3 | [Moteur QC + CLI `vesuvius-qc` → rapport JSON/HTML](tasks/T3-moteur-qc-cli.md) | Fusionnée (PR #7), avec gestion du fond masqué |
| T4 | [QC dans napari : rapport, navigation vers les anomalies, mesure de la vue](tasks/T4-panneaux-qc-napari.md) | Fusionnée (PR #9) |
| I1 | [Investigation : formats réels, catalogue officiel, surfaces VC3D](investigations/I1-ecosysteme-donnees.md) | Terminée |
| T4.1 | [Accès aux données : HTTPS officiel (Scroll 1), codec `vc-delta3d` optionnel](tasks/T4.1-acces-donnees.md) | Fusionnée (PR #11) |
| T4.2 | [Sélecteur de volume par le catalogue officiel, taille de voxel en µm](tasks/T4.2-catalogue-volumes.md) | Fusionnée (PR #12) |
| T5 | [Surfaces VC3D superposées au volume, indicateurs révisés (trous, bornes)](tasks/T5-surfaces-vc3d.md) | Fusionnée (PR #14) |
| R1 | Retrait de l'app Streamlit (`app.py`, extra `[streamlit]`) | Fusionnée (PR #15) |
| T5.1 | [Alignement surface–volume : profil d'intensité le long des normales](tasks/T5.1-alignement-surface-volume.md), exploratoire | Fusionnée (PR #17), 36 patchs, informatif |
| A1 | Corrections de l'audit de GPT-6 : mesure de la vue, rapport sur un autre volume, échelles OME absentes, budget tifxyz, préférence async, tests réseau hebdomadaires ; alignement indéterminé (dans T5.1) | Fusionnée (PR #18) |
| T6 | [Performance S3 : lecture Zarr directe, cache local de chunks, contraste hors fond](tasks/T6-performance-s3.md) | Fusionnée (PR #21) |
| T5.2 | [Recalibration de l'alignement sur un second échantillon](validation/T5.1-alignement.md#5-second-échantillon-recalibration-18-novembre-2026), proposition de notation | Fusionnée (PR #22) |
| T5.3 | Notation de l'alignement : `warn` au-delà de 30 µm pour les mesures fiables (proéminence ≥ 1,0) | Fusionnée (PR #23) |
| T7 | [Contrôle qualité en lot des segments d'un volume](tasks/T7-qc-en-lot.md) | Fusionnée (PR #24) |
| T8 | [Guide d'utilisation](guide.md) et README court | Fusionnée (PR #25) |
| T9 | [Publication PyPI et napari hub](publication.md) | Fusionnée (PR #26) ; release GitHub `v0.2.1` publiée le 24 décembre 2026 ; envoi à PyPI échoué (éditeur de confiance introuvable), mis de côté par le PO ; release GitHub `v0.2.2` publiée le 26 décembre 2026, même échec à l'envoi à PyPI |
| I2 | [État de l'art 2026 : communauté, IA, lois mathématiques, manques](investigations/I2-etat-de-l-art-2026.md) | Terminée |
| T10 | [Carte d'alignement et recalage des surfaces tifxyz (Progress Prize)](tasks/T10-carte-alignement.md) | Livrée (PR #28, #29, #40), [validée](validation/T10-carte-alignement.md) avec un critère en échec (2b-2). Pas de candidature (décision du PO, 22 décembre 2026) : [dossier conservé](validation/T10-progress-prize-2026-12-en.md) |
| T11 | [Orientation des piles à 2 µm](tasks/T11-orientation-piles-2um.md) (phase 17) | Fusionnée (PR #41) |
| T12 | [Reproduction sur PHerc0343P](tasks/T12-reproduction-343p-nos-negatifs.md) (phase 18) | Fusionnée (PR #42 à #45) |
| Phases 19 à 28 | [Validation de la détection d'encre sur les fragments EduceLab](README.md#suivre-les-expériences) | Fusionnées (PR #46) ; [bilan et suite](ROADMAP_SCIENTIFIC_NEXT_STEPS.md) |
