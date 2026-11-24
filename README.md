# INF1853 — Groupe 1 — Comparaison de BFS, DFS et A* dans des labyrinthes (V13)

UQO, Automne 2026 — Richard, Elie, Jean Désiré.
Quatre configurations : BFS, DFS, A* (Manhattan) et A* (euclidienne), sur des labyrinthes en grille
(4 directions, coût 1 par déplacement).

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

## Structure

| Fichier | Contenu |
|---|---|
| `maze.py` | Classe `Maze` (validation, voisins N/E/S/O), lecture TXT `load()`, génération `generate()` |
| `search.py` | `bfs`, `dfs`, `astar` (Manhattan, euclidienne) et `SearchResult` |
| `checks.py` | `verifier_chemin()` : contrôle indépendant de chaque chemin |
| `visualize.py` | Affichage statique `afficher()`, animation, interface interactive |
| `experiments.py` | Protocole, campagne, exports CSV, graphiques, validation (`--valider`) |
| `main.py` | Démonstration |
| `tests/` | Tests automatiques (`python -m pytest`) |
| `data/` | Cartes manuelles (`#` mur, `.` libre, `S` départ, `G` arrivée) : `exemple`, `couloir`, `deux_chemins`, `cycles`, `piege_u`, `sans_solution` |
| `results/` | `resultats.csv`, `mesures_brutes.csv`, `synthese.csv`, `manifest_cartes.csv`, `environnement.json`, `graphiques/` |

## Protocole expérimental

Tailles 11, 21, 41, 81 ; passages ajoutés 0.0, 0.10, 0.20 ; graines 0 à 29 : 360 cartes,
les mêmes pour les quatre configurations. Pour chaque couple carte–configuration :
1 échauffement, puis médiane de 5 temps ; chemin et compteurs identiques d'une exécution à l'autre ;
chaque chemin vérifié par `verifier_chemin()`. A* : priorité f = g + h, égalités départagées par
ordre d'insertion. Une carte sans solution est enregistrée (`trouve = False`, longueur et ratio vides) ;
une méthode en désaccord avec BFS sur l'existence d'une solution arrête la campagne.
Les 360 cartes sont stockées dans `results/cartes/` et se régénèrent à l'identique avec
(taille, extra, graine), et `manifest_cartes.csv` conserve leur empreinte SHA-256.

Le rejeu F9 vérifie la solution, la longueur, le ratio et les compteurs du CSV, hors temps.
La validation indépendante est également accessible par `python validate_results.py`.

## Remarques

Les résultats fournis ont été mesurés dans l'environnement de validation : relancer
`python experiments.py` sur la machine retenue par le groupe avant la rédaction du rapport.
L'utilisation d'outils d'IA générative (aide au code et à la vérification) est déclarée dans le rapport,
conformément aux consignes du cours ; chaque membre doit comprendre et expliquer son code.
