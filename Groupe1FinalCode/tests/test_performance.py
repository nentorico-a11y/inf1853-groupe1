"""Neutralité des mesures de temps : aucune recherche n'appelle step_cost()."""
import pytest
from maze import generate
from search import ALGORITHMS

@pytest.mark.parametrize("name", list(ALGORITHMS))
def test_recherches_n_appellent_pas_step_cost(name):
    maze = generate(11, 0.1, 0)
    def interdit(*args):
        raise AssertionError("step_cost appelé pendant une recherche chronométrée")
    maze.step_cost = interdit
    assert ALGORITHMS[name](maze).path is not None
