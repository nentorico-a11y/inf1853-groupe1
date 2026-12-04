"""Recherche gloutonne meilleur d'abord : complétude, non-optimalité, déterminisme."""
from pathlib import Path
import pytest
from checks import verifier_chemin
from maze import generate, load
from search import ALGORITHMS, OPTIMALES, bfs, glouton

DATA = Path(__file__).resolve().parent.parent / "data"


def test_glouton_dans_algorithms_et_non_optimal_declare():
    assert "Glouton (Manhattan)" in ALGORITHMS
    assert "Glouton (Manhattan)" not in OPTIMALES
    assert len(ALGORITHMS) == 5


@pytest.mark.parametrize("n,extra,seed", [(11, 0.0, 0), (21, 0.1, 3), (41, 0.2, 5)])
def test_complet_et_chemin_valide(n, extra, seed):
    """Recherche en graphe sur grille finie : trouve une solution dès que BFS en trouve une."""
    m = generate(n, extra, seed)
    res = glouton(m)
    assert (res.path is None) == (bfs(m).path is None)
    assert verifier_chemin(m, res.path)


def test_jamais_plus_court_que_bfs():
    for seed in range(10):
        m = generate(21, 0.2, seed)
        assert len(glouton(m).path) >= len(bfs(m).path)


def test_chaque_case_developpee_une_seule_fois():
    m = generate(41, 0.2, 1)
    res = glouton(m, trace=True)
    assert len(res.explored) == len(set(res.explored)) == res.nodes_expanded


def test_deterministe():
    m = load(DATA / "piege_glouton.txt")
    a, b = glouton(m), glouton(m)
    assert (a.path, a.nodes_expanded, a.max_frontier_entries) == \
           (b.path, b.nodes_expanded, b.max_frontier_entries)


def test_moins_d_etats_que_astar_sur_piege_glouton_mais_plus_long():
    """Compromis typique : moins d'états développés, chemin plus long."""
    m = load(DATA / "piege_glouton.txt")
    g, a = glouton(m), ALGORITHMS["A* (Manhattan)"](m)
    assert g.nodes_expanded < a.nodes_expanded
    assert len(g.path) > len(a.path)
