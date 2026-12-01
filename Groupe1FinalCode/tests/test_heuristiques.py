"""Propriétés théoriques des heuristiques de A* (rapport, section 2.2).

Vérifie, case par case, ce que le rapport démontre :
- h(but) = 0 ;
- admissibilité : h(n) <= h*(n), distance réelle au but (calculée par BFS inverse) ;
- cohérence : h(n) <= c(n, n') + h(n') pour tout voisin n' (coût unitaire) ;
- dominance : Euclidienne <= Manhattan, donc Manhattan est plus informée.
Ces tests ne modifient aucun algorithme : ils contrôlent seulement les hypothèses
qui garantissent l'optimalité de A*.
"""
from collections import deque
from pathlib import Path
import pytest
from maze import STEP_COST, generate, load
from search import _heuristic_value

DATA = Path(__file__).resolve().parent.parent / "data"
HEURISTIQUES = ("manhattan", "euclidean")
EPS = 1e-9  # tolérance pour les racines carrées de l'Euclidienne


def _cartes():
    cartes = [(nom, load(DATA / f"{nom}.txt"))
              for nom in ("exemple", "couloir", "deux_chemins", "cycles", "piege_u")]
    cartes += [(f"generee_{n}_{extra}_{seed}", generate(n, extra, seed))
               for n in (11, 21) for extra in (0.0, 0.2) for seed in (0, 1)]
    return cartes


CARTES = _cartes()
IDS = [nom for nom, _ in CARTES]


def _distances_au_but(maze):
    """h* : distance réelle de chaque case accessible jusqu'au but (BFS depuis le but)."""
    dist = {maze.goal: 0}
    file = deque([maze.goal])
    while file:
        case = file.popleft()
        for voisin in maze.neighbors(case):
            if voisin not in dist:
                dist[voisin] = dist[case] + STEP_COST
                file.append(voisin)
    return dist


@pytest.mark.parametrize("heuristique", HEURISTIQUES)
@pytest.mark.parametrize("maze", [m for _, m in CARTES], ids=IDS)
def test_nulle_au_but(maze, heuristique):
    assert _heuristic_value(maze.goal, maze.goal, heuristique) == 0


@pytest.mark.parametrize("heuristique", HEURISTIQUES)
@pytest.mark.parametrize("maze", [m for _, m in CARTES], ids=IDS)
def test_admissible(maze, heuristique):
    for case, vraie in _distances_au_but(maze).items():
        assert _heuristic_value(case, maze.goal, heuristique) <= vraie + EPS


@pytest.mark.parametrize("heuristique", HEURISTIQUES)
@pytest.mark.parametrize("maze", [m for _, m in CARTES], ids=IDS)
def test_coherente(maze, heuristique):
    for case in _distances_au_but(maze):
        h = _heuristic_value(case, maze.goal, heuristique)
        for voisin in maze.neighbors(case):
            assert h <= STEP_COST + _heuristic_value(voisin, maze.goal, heuristique) + EPS


@pytest.mark.parametrize("maze", [m for _, m in CARTES], ids=IDS)
def test_manhattan_domine_euclidienne(maze):
    for case in _distances_au_but(maze):
        assert (_heuristic_value(case, maze.goal, "euclidean")
                <= _heuristic_value(case, maze.goal, "manhattan") + EPS)


def test_heuristique_inconnue_refusee():
    with pytest.raises(ValueError):
        _heuristic_value((1, 1), (3, 3), "inconnue")
