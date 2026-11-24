"""Tests de maze.py — lancer avec : python -m pytest test_maze.py"""
from collections import deque

import numpy as np
import pytest

from maze import MazeFormatError, generate, load


def ecrire(tmp_path, texte):
    p = tmp_path / "carte.txt"
    p.write_text(texte, encoding="utf-8")
    return str(p)


def accessibles(maze):
    """Ensemble des cases atteignables depuis le départ (parcours en largeur)."""
    vus, file = {maze.start}, deque([maze.start])
    while file:
        for v in maze.neighbors(file.popleft()):
            if v not in vus:
                vus.add(v)
                file.append(v)
    return vus



def test_load_simple(tmp_path):
    m = load(ecrire(tmp_path, "####\n#S.#\n#.G#\n####\n"))
    assert m.start == (1, 1) and m.goal == (2, 2)
    assert m.grid.shape == (4, 4)
    assert m.grid[1, 1] == 0 and m.grid[0, 0] == 1


@pytest.mark.parametrize("texte", [
    "S\n",                      # trop petit
    "S.\n.G.\n",                # pas rectangulaire
    "S.\n..\n",                 # pas de G
    "SS\n.G\n",                 # deux S
    "S.\n.X\n",                 # caractère inconnu
])
def test_load_invalide(tmp_path, texte):
    with pytest.raises(MazeFormatError):
        load(ecrire(tmp_path, texte))


def test_load_sans_solution_accepte(tmp_path):
    m = load(ecrire(tmp_path, "S#\n#G\n"))
    assert m.goal not in accessibles(m)


def test_neighbors_ordre(tmp_path):
    m = load(ecrire(tmp_path, "...\n.S.\n..G\n"))
    assert m.neighbors((1, 1)) == [(0, 1), (1, 2), (2, 1), (1, 0)]  # N, E, S, O



@pytest.mark.parametrize("n", [5, 11, 21, 41, 81])
def test_generate_parfait(n):
    m = generate(n, 0.0, seed=3)
    assert m.grid.shape == (n, n)
    assert m.start == (1, 1) and m.goal == (n - 2, n - 2)
    assert np.all(m.grid[0, :] == 1) and np.all(m.grid[-1, :] == 1)
    assert np.all(m.grid[:, 0] == 1) and np.all(m.grid[:, -1] == 1)
    libres = int(np.sum(m.grid == 0))
    assert len(accessibles(m)) == libres          # tout est connecté
    cellules = ((n - 1) // 2) ** 2
    assert libres == 2 * cellules - 1             # arbre : cellules + (cellules - 1) passages


def test_generate_reproductible():
    assert np.array_equal(generate(21, 0.1, 7).grid, generate(21, 0.1, 7).grid)
    assert not np.array_equal(generate(21, 0.1, 7).grid, generate(21, 0.1, 8).grid)


def test_generate_variantes_emboitees():
    base, p10, p20 = (generate(41, x, seed=5).grid for x in (0.0, 0.10, 0.20))
    assert np.all(p10 <= base) and np.all(p20 <= p10)   # 20 % contient 10 %
    assert np.sum(p20 == 0) > np.sum(p10 == 0) > np.sum(base == 0)


def test_generate_pas_de_pilier_retire():
    g = generate(21, 1.0, seed=1).grid
    for l in range(2, 20, 2):
        for c in range(2, 20, 2):
            assert g[l, c] == 1


@pytest.mark.parametrize("n, extra", [(4, 0.0), (3, 0.0), (6, 0.0), (11, -0.1), (11, 1.5), (True, 0.0)])
def test_generate_invalide(n, extra):
    with pytest.raises(ValueError):
        generate(n, extra)


def test_save_puis_load(tmp_path):
    m = generate(11, 0.2, seed=2)
    chemin = str(tmp_path / "g.txt")
    m.save(chemin)
    m2 = load(chemin)
    assert np.array_equal(m.grid, m2.grid) and m.start == m2.start and m.goal == m2.goal
