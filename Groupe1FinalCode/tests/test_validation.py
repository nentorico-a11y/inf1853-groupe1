import numpy as np
import pytest
from maze import Maze, MazeFormatError, generate, load
from checks import verifier_chemin
from search import bfs

@pytest.mark.parametrize('grid', [[[0, 2]], [[0], [0, 1]], [[0.0]], [[True]], []])
def test_grid(grid):
    with pytest.raises(MazeFormatError):
        Maze(grid, (0, 0), (0, 0))

@pytest.mark.parametrize('start', [(0, 1), (-1, 0), (0.0, 0), (True, 0)])
def test_position(start):
    with pytest.raises(MazeFormatError):
        Maze([[0, 1]], start, (0, 0))

def test_numpy_integer():
    assert generate(np.int64(11), seed=np.int64(2)).shape == (11, 11)

def test_checks():
    m = load('data/exemple.txt')
    assert verifier_chemin(m, bfs(m).path)
    for path in (None, [], [m.start, m.goal], [m.start, (0, 1), m.goal]):
        assert not verifier_chemin(m, path)

def test_same_position_save(tmp_path):
    m = Maze([[0]], (0, 0), (0, 0))
    assert verifier_chemin(m, bfs(m).path)
    with pytest.raises(MazeFormatError):
        m.save(tmp_path/'invalid.txt')
