# Comparaison de BFS, DFS et A* pour la navigation dans des labyrinthes

INF1853 — Introduction à l'intelligence artificielle, UQO, Automne 2026 — Groupe 1
Richard, Elie, Jean Désiré

## Installation

Python 3.10 ou plus récent.

```
cd Groupe1FinalCode
python -m venv .venv
# Windows : .venv\Scripts\activate    macOS/Linux : source .venv/bin/activate
pip install -r requirements.txt
```

## Utilisation

À compléter : démo (`python main.py`), expériences (`python experiments.py`), tests (`pytest`).

## Structure

- `maze.py` : représentation, chargement et génération des labyrinthes
- `search.py` : BFS, DFS, A*
- `visualize.py` : affichage
- `experiments.py` : expériences et export CSV
- `main.py` : démonstration
- `tests/` : tests automatiques
- `data/` : cartes manuelles de vérification
- `results/` : CSV et graphiques produits
