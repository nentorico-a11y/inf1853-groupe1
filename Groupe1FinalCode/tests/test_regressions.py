"""Régressions sur les corrections et le protocole expérimental."""
import matplotlib
matplotlib.use("Agg")
import numpy as np
import pandas as pd
import pytest
from maze import Maze, MazeFormatError, generate
from search import ALGORITHMS, astar
from experiments import run_benchmark
from experiments import SIZES, RATES, SEEDS


@pytest.mark.parametrize("seed", [None, True, np.bool_(False), 1.5, "3"])
def test_invalid_seed(seed):
    with pytest.raises(ValueError):
        generate(11, seed=seed)


@pytest.mark.parametrize("pos", [None, 1, (), (1,), (1, 1, 1), [[1], [1]],
                                  np.array(1), np.array([[1, 1]]), (True, 1)])
def test_invalid_coordinates(pos):
    with pytest.raises(ValueError):
        Maze(np.zeros((3, 3), dtype=int), pos, (2, 2))


def test_numpy_coordinates_and_seed():
    m = generate(np.int64(11), seed=np.int64(3))
    m.set_start(np.array([1, 1]))
    assert m.start == (1, 1) and m.shape == (11, 11)
    assert not m.is_free((1.0, 1)) and not m.is_free(None)


def test_invalid_save_preserves_file(tmp_path):
    m = Maze([[0, 0], [0, 0]], (0, 0), (0, 0))
    p = tmp_path / "existing.txt"
    p.write_text("à conserver", encoding="utf8")
    with pytest.raises(MazeFormatError):
        m.save(p)
    assert p.read_text(encoding="utf8") == "à conserver"
    with pytest.raises(MazeFormatError):
        m.save(tmp_path / "absent.txt")
    assert not (tmp_path / "absent.txt").exists()


def test_astar_insertion_tie():
    m = Maze([[0] * 3 for _ in range(3)], (0, 0), (2, 2))
    r = astar(m, trace=True)
    # Tous les f valent 4 : FIFO explore (1,0) avant (0,2).
    assert r.explored[:4] == [(0, 0), (0, 1), (1, 0), (0, 2)]


def test_protocol_and_five_measurements(tmp_path):
    assert SIZES == [11, 21, 41, 81]
    assert RATES == [0, .1, .2] and SEEDS == list(range(30))
    df = run_benchmark([5], [0], [0], tmp_path / "resultats.csv")
    raw = pd.read_csv(tmp_path / "mesures_brutes.csv")
    assert len(df) == len(ALGORITHMS) and len(raw) == 5 * len(ALGORITHMS)
    for name in ALGORITHMS:
        expected = raw[raw.methode == name].temps_ms.median()
        assert df[df.methode == name].temps_ms.iloc[0] == pytest.approx(expected)
    assert len(pd.read_csv(tmp_path / "manifest_cartes.csv")) == 1
    assert len(list((tmp_path / "cartes").glob("*.txt"))) == 1
    assert (tmp_path / "synthese.csv").exists()


def test_warmup_and_traces_disabled(monkeypatch, tmp_path):
    import experiments
    from search import bfs
    calls = []
    def counted(maze, trace=False):
        calls.append(trace)
        return bfs(maze, trace=trace)
    monkeypatch.setattr(experiments, "ALGORITHMS", {"BFS": counted})
    run_benchmark([5], [0], [0], tmp_path / "resultats.csv")
    assert calls == [False] * 6
