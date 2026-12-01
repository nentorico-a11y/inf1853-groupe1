"""Campagne : cas sans solution, désaccord avec BFS, rejeu d'une ligne du CSV (F9)."""
import pytest
import experiments as ex
from maze import Maze, generate
from search import astar, SearchResult


def test_astar_unit_cost():
    m = generate(11, .1, 0)
    def forbidden(*args):
        raise AssertionError('Validation redondante')
    m.step_cost = forbidden
    assert astar(m).path is not None


def test_disconnected(monkeypatch, tmp_path):
    m = Maze([[0, 1], [1, 0]], (0, 0), (1, 1))
    monkeypatch.setattr(ex, 'generate', lambda *args: m)
    df = ex.run_benchmark([5], [0], [0], tmp_path / 'r.csv')
    assert not df.trouve.any()
    assert df.longueur.isna().all() and df.ratio_optimalite.isna().all()


def test_disagreement(monkeypatch, tmp_path):
    methods = dict(ex.ALGORITHMS)
    methods['DFS'] = lambda *a, **kw: SearchResult(None, 1, 1, .1)
    monkeypatch.setattr(ex, 'ALGORITHMS', methods)
    with pytest.raises(RuntimeError, match='Désaccord avec BFS'):
        ex.run_benchmark([5], [0], [0], tmp_path / 'r.csv')


def test_rejouer_une_ligne_du_csv(tmp_path):
    df = ex.run_benchmark([11], [0.1], [3], tmp_path / "r.csv")
    for i in range(len(df)):
        row, maze, res = ex.rejouer(i, tmp_path / "r.csv")
        assert len(res.path) - 1 == row.longueur
        assert res.nodes_expanded == row.etats_developpes
        assert res.max_frontier_entries == row.frontiere_max


def test_zero_length(monkeypatch, tmp_path):
    m = Maze([[0, 0], [0, 0]], (0, 0), (0, 0))
    monkeypatch.setattr(ex, 'generate', lambda *args: m)
    df = ex.run_benchmark([5], [0], [0], tmp_path / 'r.csv')
    assert df.longueur.eq(0).all() and df.ratio_optimalite.eq(1).all()


def test_replay_detects_modified_csv(tmp_path):
    path = tmp_path / 'r.csv'
    df = ex.run_benchmark([11], [0.1], [3], path)
    df.loc[0, 'etats_developpes'] += 1
    df.to_csv(path, index=False)
    with pytest.raises(RuntimeError, match='Rejeu incohérent'):
        ex.rejouer(0, path)
    with pytest.raises(IndexError):
        ex.rejouer(-1, path)
