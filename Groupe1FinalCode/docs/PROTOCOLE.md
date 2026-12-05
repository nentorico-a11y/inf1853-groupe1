# Protocole commun

## Problème

Grille rectangulaire : 0 libre, 1 mur ; coordonnées (ligne, colonne), à partir de 0.
Quatre actions dans l'ordre Nord, Est, Sud, Ouest ; coût unitaire ; pas de diagonales.
Environnement connu, observable, déterministe, statique, discret et mono-agent.
Une solution est une suite de cases adjacentes, libres, du départ à l'arrivée.
Sa longueur est le nombre de déplacements, donc `len(path) - 1`.

Le format TXT utilise exclusivement `#`, `.`, `S`, `G`, un départ et une arrivée.
Les cartes sans solution sont valides. Le cas départ = arrivée est autorisé
en mémoire et testé ; son export TXT est refusé avant toute écriture.

## Génération et comparaison

Tailles 11, 21, 41, 81 ; fractions de murs admissibles ajoutés 0, 0.10, 0.20 ;
graines entières 0 à 29. Total : 4 × 3 × 30 = 360 labyrinthes.
Ces fractions ne désignent pas le pourcentage de toutes les cases de la grille.

Un DFS aléatoire construit un arbre de cellules sur coordonnées impaires.
Les bordures et piliers (pair, pair) sont conservés. Pour une même taille et graine,
une liste fixe de murs admissibles mélangés est utilisée : on ouvre son préfixe
de longueur `round(extra * nombre_murs)`. Les variantes sont donc emboîtées.
Les cartes générées sont connexes. Les cas sans solution sont testés séparément.

BFS, DFS, les deux A* et le glouton utilisent exactement la même carte. BFS sert de référence
pour la longueur optimale. Les deux heuristiques sont admissibles et cohérentes
dans ce problème à quatre déplacements de coût 1. Les égalités sur `f = g + h`
sont départagées uniquement par ordre d'insertion, sans priorité secondaire à `h`.
Le glouton meilleur d'abord trie la frontière sur `h` seule (Manhattan), égalités
par ordre d'insertion ; chaque case n'est découverte qu'une fois. Il est complet sur
une grille finie, mais ni lui ni DFS ne sont garantis optimaux. Le nombre d'états développés peut dépendre des égalités ;
ne pas transformer une observation expérimentale en garantie universelle.

## Compteurs et temps

- État développé : état retiré de la frontière dont les successeurs sont examinés.
  Le but est testé avant développement et n'est donc pas compté.
- Frontière maximale : nombre maximal d'entrées physiques stockées, y compris
  les entrées périmées éventuelles du tas A*. Ce n'est pas une mesure en octets.
- Un échauffement non enregistré, puis cinq exécutions chronométrées par carte
  et configuration ; aucune trace ni animation.
- Le temps interne inclut reconstruction du chemin et structures de recherche.
  Il exclut génération, validation, lecture/écriture des fichiers et affichage.
- Conservation des cinq temps et de leur médiane. Ordre des cinq configurations
  tournant de manière déterministe d'une carte à la suivante.
- Tous les chemins mesurés sont vérifiés. Les cinq exécutions doivent fournir
  le même chemin et les mêmes compteurs. Les A* doivent égaler la longueur BFS.

CSV principal : `taille,extra,graine,methode,trouve,longueur,ratio_optimalite,`
`etats_developpes,frontiere_max,temps_ms`.
Ratio = longueur / longueur BFS ; 1 pour une longueur nulle optimale.
Les cartes générées sont connexes. Les cas sans solution sont enregistrés séparément ; tout désaccord avec BFS arrête la campagne.

Les graphiques montrent les moyennes entre cartes, sauf le temps : médiane des
médianes par carte. Le CSV brut permet une analyse de dispersion complémentaire.
La synthèse donne aussi la proportion de solutions optimales, utile pour DFS et le glouton.
Ne pas additionner les répétitions comme s'il s'agissait de nouveaux labyrinthes.
Les temps comparent ces implémentations Python : ils reflètent aussi le coût du
tas, du calcul heuristique et des validations de transition. Un A* qui développe
moins d'états n'est donc pas nécessairement plus rapide que BFS dans ce prototype.
