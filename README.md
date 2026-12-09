# INF1853 — Groupe 1 — Comparaison de BFS, DFS, A* et du glouton dans des labyrinthes (V15)

UQO, Automne 2026 — Richard, Elie, Jean Désiré.
Cinq méthodes comparées : BFS, DFS, A* (Manhattan), A* (euclidienne) et recherche gloutonne
meilleur d'abord (Manhattan), sur des labyrinthes en grille (4 directions, coût 1 par déplacement).

## Installation (Windows, PowerShell, Anaconda)

```powershell
& "$env:USERPROFILE\anaconda3\shell\condabin\conda-hook.ps1"
conda activate base
cd Groupe1FinalCode
python -m pip install -r requirements.txt
python -m pytest -q
```

Sans Anaconda : `python -m venv .venv`, `.venv\Scripts\Activate.ps1`, puis les mêmes commandes.
Python 3.10 ou plus récent.

## Utilisation

```powershell
python main.py                                  # carte data/exemple.txt
python main.py --size 21 --rate 0.10 --seed 7   # labyrinthe généré
python main.py --map data/sans_solution.txt     # cas sans solution
python main.py --map data/deux_chemins.txt      # DFS fait un détour, BFS et A* non
python main.py --map data/piege_glouton.txt     # le glouton fait un détour (21 contre 15)
python main.py --rejouer 0                      # rejoue la ligne 0 de results/resultats.csv (F9)
python experiments.py                           # campagne complète (360 cartes)
python experiments.py --valider                 # contrôle des résultats produits
```

Interface : choisir une configuration, puis **Lancer**. Phase 1 : les cases développées apparaissent
dans l'ordre de la recherche (ce n'est pas le déplacement d'un agent). Phase 2 : un marqueur suit le
chemin final, case par case. **Pause**, **Réinitialiser**, curseur de vitesse ; clic gauche = départ,
clic droit = arrivée ; **Enregistrer TXT** écrit `data/carte_personnalisee.txt`.
Les temps affichés dans l'interface incluent la collecte des traces : pour comparer les méthodes,
utiliser les résultats de `experiments.py`, mesurés sans traces.

**Générer une carte depuis l'interface** (en bas à droite) :
- mode **Manuel** : saisir Taille (impaire, au moins 5), Taux (0 à 1) et Graine, puis **Générer** ;
- mode **Automatique** : **Générer** tire une taille (11, 21, 41 ou 81), un taux (0, 0,1 ou 0,2) et une
  graine. Les valeurs restent affichées, ce qui permet de refaire la même carte en mode Manuel. Si la
  case **Lancer aussitôt** est cochée, l'animation démarre tout de suite.

Le logo `data/logo.png` est facultatif : sans ce fichier, l'interface démarre normalement.

## Structure

| Fichier | Contenu |
|---|---|
| `maze.py` | Classe `Maze` (validation, voisins N/E/S/O), lecture TXT `load()`, génération `generate()` |
| `search.py` | `bfs`, `dfs`, `astar` (Manhattan, euclidienne), `glouton` (Manhattan) et `SearchResult` |
| `checks.py` | `verifier_chemin()` : contrôle indépendant de chaque chemin |
| `visualize.py` | Affichage statique `afficher()`, animation, interface interactive, génération de cartes (modes Manuel et Automatique) |
| `experiments.py` | Protocole, campagne, exports CSV, graphiques, validation (`--valider`) |
| `main.py` | Démonstration |
| `tests/` | Tests automatiques (`python -m pytest`) |
| `data/` | Cartes manuelles (`#` mur, `.` libre, `S` départ, `G` arrivée) : `exemple`, `couloir`, `deux_chemins`, `cycles`, `piege_u`, `piege_glouton`, `sans_solution` |
| `results/` | `resultats.csv`, `mesures_brutes.csv`, `synthese.csv`, `manifest_cartes.csv`, `environnement.json`, `graphiques/` |

## Protocole expérimental

Tailles 11, 21, 41, 81 ; passages ajoutés 0.0, 0.10, 0.20 ; graines 0 à 29 : 360 cartes,
les mêmes pour les cinq méthodes (1 800 résultats, 9 000 temps). Pour chaque couple carte–configuration :
1 échauffement, puis médiane de 5 temps ; chemin et compteurs identiques d'une exécution à l'autre ;
chaque chemin vérifié par `verifier_chemin()`. A* : priorité f = g + h ; glouton : priorité h seule ;
égalités départagées par ordre d'insertion dans les deux cas. L'ordre des méthodes tourne d'une carte
à l'autre. Une carte sans solution est enregistrée (`trouve = False`, longueur et ratio vides) ;
une méthode en désaccord avec BFS sur l'existence d'une solution arrête la campagne.
Les 360 cartes sont stockées dans `results/cartes/` et se régénèrent à l'identique avec
(taille, extra, graine), et `manifest_cartes.csv` conserve leur empreinte SHA-256.

Le rejeu F9 vérifie la solution, la longueur, le ratio et les compteurs du CSV, hors temps.
La validation indépendante est également accessible par `python validate_results.py`.

## Changements suite aux nouvelles consignes de l'enseignant (1er décembre 2026)

Suite aux nouvelles consignes de l'enseignant (groupe de trois personnes : rapport d'au moins
15 pages, 4 à 5 modèles ou algorithmes à comparer, présentation de 15 minutes, soit 5 minutes
par membre), nous avons procédé aux changements suivants :

1. **Cinquième méthode : recherche gloutonne meilleur d'abord** (`glouton` dans `search.py`,
   heuristique de Manhattan). Elle trie la frontière sur h seule, sans tenir compte du coût g
   déjà parcouru. Elle complète la comparaison par une méthode informée **non optimale** : on
   peut ainsi distinguer l'apport de l'heuristique (guidage) de celui de f = g + h (optimalité).
2. **Nouvelle carte manuelle `data/piege_glouton.txt`** (11 × 15) : le plus court chemin fait
   15 déplacements (BFS, A*), mais le glouton, attiré vers le but, passe par l'autre ouverture
   et en fait 21.
3. **Campagne relancée sur cinq méthodes** : 360 cartes, 1 800 résultats, 9 000 temps. Les
   résultats de BFS, DFS et des deux A* (longueurs, états développés, frontière) sont inchangés.
4. **Tests et validation adaptés** : `tests/test_glouton.py` (complétude, non-optimalité,
   déterminisme), carte `piege_glouton` dans `tests/test_cartes_manuelles.py`, comptes de
   `validate_results.py` calculés à partir du nombre de méthodes ; 208 tests réussis.
5. **Interface** : le glouton est sélectionnable dans la liste des méthodes (démonstration).
6. **Après la présentation : génération de cartes dans l'interface** (taille, taux, graine),
   modes Manuel et Automatique, lancement automatique, logo. Nouveau fichier
   `tests/test_interface_generation.py` (12 tests) : **220 tests réussis**. Le code de recherche
   et la campagne n'ont pas changé, donc les résultats sont identiques.

## Remarques

Les résultats fournis ont été mesurés dans l'environnement de validation : relancer
`python experiments.py` sur la machine retenue par le groupe avant la rédaction du rapport.
L'utilisation d'outils d'IA générative (aide au code et à la vérification) est déclarée dans le rapport,
conformément aux consignes du cours ; chaque membre doit comprendre et expliquer son code.
