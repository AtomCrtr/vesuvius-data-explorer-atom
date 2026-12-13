# Phase 28 · Cas persistants

Étude rétrospective. Analyse principale sur Frag6-1 et Frag6-2, contrôle descriptif sur les 18 autres zones de phase 26. Conserver le seuil 0,221 et les cœurs valides. Vérifier les effectifs par nombre de votes contre ceux de phase 26.

Un faux positif initial reste hors du tracé pour toutes les translations entières de ±r sur chaque axe si sa distance de Chebyshev au pixel annoté le plus proche est strictement supérieure à r sur la grille native. Mesurer r = 0, 4, 8, 16, 32. Compter séparément les votes des trois grilles décalées. Le critère principal exige r = 32 et trois votes sur trois en plus de la détection initiale. Vérifier le résultat par somme rectangulaire indépendante.

Sur le masque final, dénombrer les composantes à huit voisins et mesurer la part de la plus grande. Indexer celles d’au moins 256 pixels du modèle par zone, boîte englobante et point intérieur de score minimal intergrilles maximal, départagé en ordre ligne puis colonne. Conserver des effectifs agrégés et coordonnées pour la revue, sans images. Un cas persistant reste un candidat à vérifier, sans garantie d’absence d’encre. Aucun apprentissage ou changement du logiciel.
