"""Commandes et cas particuliers de l'animation (déplacés de test_regressions)."""
from types import SimpleNamespace
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pytest
from visualize import update_frame
from maze import Maze, load
from search import ALGORITHMS
from visualize import MazeVisualizer

@pytest.mark.parametrize("name", list(ALGORITHMS))
def test_animation_controls(name, tmp_path):
    m = load("data/piege_u.txt")
    v = MazeVisualizer(m, ALGORITHMS, name, save_path=tmp_path / "map.txt")
    try:
        assert v.buttons[-1].label.get_text() == "Enregistrer TXT"
        v.start(); update_frame(v); v.pause()
        frame = v.current_frame
        update_frame(v)
        assert v.current_frame == frame
        v.change_speed(20); v.start()
        for _ in range(v.total_frames + 2):
            update_frame(v)
        assert not v.is_running
        assert v.agent_marker.get_xdata()[0] == m.goal[1]
        v.reset()
        assert v.current_frame == 0
        v.click(SimpleNamespace(inaxes=v.ax, xdata=2, ydata=1, button=1))
        assert m.start == (1, 2)
        v.click(SimpleNamespace(inaxes=v.ax, xdata=3, ydata=1, button=3))
        assert m.goal == (1, 3)
        v.save()
        assert load(tmp_path / "map.txt").goal == m.goal
    finally:
        plt.close(v.fig)


@pytest.mark.parametrize("same", [False, True])
def test_animation_special_cases(same, tmp_path):
    m = Maze([[0, 1], [1, 0]], (0, 0), (0, 0) if same else (1, 1))
    v = MazeVisualizer(m, ALGORITHMS, save_path=tmp_path / "map.txt")
    try:
        v.start()
        for _ in range(v.total_frames + 2):
            update_frame(v)
        assert not v.is_running
        if same:
            assert v.result.path == [(0, 0)]
            v.save()
            assert not (tmp_path / "map.txt").exists()
        else:
            assert v.result.path is None and "Aucun chemin" in v.phase_text.get_text()
    finally:
        plt.close(v.fig)
