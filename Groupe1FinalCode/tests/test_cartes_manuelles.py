"""Cartes manuelles de data/ : résultats attendus (cahier des charges, section 4)."""
from pathlib import Path
import pytest
from checks import verifier_chemin
from maze import load
from search import ALGORITHMS, OPTIMALES

DATA = Path(__file__).resolve().parent.parent / "data"
LONGUEUR = lambda res: len(res.path) - 1


@pytest.mark.parametrize("name", list(ALGORITHMS))
def test_exemple(name):
    res = ALGORITHMS[name](load(DATA / "exemple.txt"))
    assert verifier_chemin(load(DATA / "exemple.txt"), res.path)
    if name in OPTIMALES:
        assert LONGUEUR(res) == 40


def test_couloir_meme_chemin_pour_tous():
    m = load(DATA / "couloir.txt")
    chemins = {tuple(f(m).path) for f in ALGORITHMS.values()}
    assert len(chemins) == 1 and LONGUEUR(ALGORITHMS["BFS"](m)) == 96


def test_deux_chemins_bfs_et_astar_optimaux_dfs_plus_long():
    m = load(DATA / "deux_chemins.txt")
    longueurs = {name: LONGUEUR(f(m)) for name, f in ALGORITHMS.items()}
    assert longueurs["BFS"] == longueurs["A* (Manhattan)"] == longueurs["A* (Euclidienne)"] == 12
    assert longueurs["DFS"] == 28         # DFS part au Nord (ordre N, E, S, O) et fait le détour


@pytest.mark.parametrize("name", list(ALGORITHMS))
def test_cycles_terminent_avec_un_chemin_valide(name):
    m = load(DATA / "cycles.txt")
    res = ALGORITHMS[name](m)
    assert verifier_chemin(m, res.path)
    if name in OPTIMALES:
        assert LONGUEUR(res) == 24


@pytest.mark.parametrize("carte", ["sans_solution.txt"])
@pytest.mark.parametrize("name", list(ALGORITHMS))
def test_arrivee_isolee(carte, name):
    assert ALGORITHMS[name](load(DATA / carte)).path is None


def test_piege_glouton_glouton_non_optimal():
    """Le glouton suit h vers l'ouverture de gauche ; le plus court passe à droite."""
    m = load(DATA / "piege_glouton.txt")
    longueurs = {name: LONGUEUR(f(m)) for name, f in ALGORITHMS.items()}
    assert all(longueurs[name] == 15 for name in OPTIMALES)
    assert longueurs["Glouton (Manhattan)"] == 21
    assert verifier_chemin(m, ALGORITHMS["Glouton (Manhattan)"](m).path)
