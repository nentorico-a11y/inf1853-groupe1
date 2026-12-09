"""Génération de cartes depuis l'interface : modes manuel et automatique, logo."""
import random
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pytest
from maze import generate, load
from search import ALGORITHMS
from visualize import GRAINE_MAX, TAILLES_AUTO, TAUX_AUTO, MazeVisualizer


@pytest.fixture
def viz(tmp_path, monkeypatch):
    monkeypatch.setattr(MazeVisualizer, "LOGO_PATH", tmp_path / "absent.png")
    v = MazeVisualizer(load("data/exemple.txt"), ALGORITHMS, "A* (Manhattan)",
                       save_path=tmp_path / "map.txt")
    yield v
    plt.close(v.fig)


def _saisir(v, taille, taux, graine):
    v.size_box.set_val(taille)
    v.rate_box.set_val(taux)
    v.seed_box.set_val(graine)


def test_mode_manuel_par_defaut(viz):
    assert viz.mode == "Manuel"
    assert all(b.get_active() for b in (viz.size_box, viz.rate_box, viz.seed_box))
    assert viz.gen_button.label.get_text() == "Générer"


@pytest.mark.parametrize("taux_saisi", ["0.2", "0,2"])
def test_generation_manuelle_reproduit_la_carte(viz, taux_saisi):
    _saisir(viz, "21", taux_saisi, "4")
    viz.generate_new()
    assert np.array_equal(viz.maze.grid, generate(21, extra=0.2, seed=4).grid)
    assert viz.result.path is not None and viz.current_frame == 0
    assert not viz.is_running  # en manuel, on attend « Lancer »


@pytest.mark.parametrize("taille, taux, graine", [
    ("20", "0.1", "0"),    # taille paire
    ("3", "0.1", "0"),     # taille < 5
    ("21", "1.5", "0"),    # taux hors de [0, 1]
    ("abc", "0.1", "0"),   # pas un nombre
    ("21", "0.1", "x"),    # graine invalide
])
def test_saisie_invalide_garde_la_carte(viz, taille, taux, graine):
    avant = viz.maze.grid.copy()
    _saisir(viz, taille, taux, graine)
    viz.generate_new()
    assert np.array_equal(viz.maze.grid, avant)
    assert viz.phase_text.get_text().startswith("Paramètres invalides")


def test_mode_automatique_tire_des_valeurs_reproductibles(viz):
    viz.rng = random.Random(0)
    viz.mode_radio.set_active(0)
    assert viz.mode == "Automatique"
    assert not any(b.get_active() for b in (viz.size_box, viz.rate_box, viz.seed_box))
    for _ in range(5):
        viz.generate_new()
        n, taux, graine = int(viz.size_box.text), float(viz.rate_box.text), int(viz.seed_box.text)
        assert n in TAILLES_AUTO and taux in TAUX_AUTO and 0 <= graine <= GRAINE_MAX
        assert viz.maze.shape == (n, n)
        assert np.array_equal(viz.maze.grid, generate(n, extra=taux, seed=graine).grid)


def test_lancer_aussitot(viz):
    viz.rng = random.Random(1)
    viz.mode_radio.set_active(0)
    viz.generate_new()
    assert viz.is_running  # case cochée par défaut
    viz.auto_check.set_active(0)
    viz.generate_new()
    assert not viz.is_running


def test_retour_au_mode_manuel(viz):
    viz.mode_radio.set_active(0)
    viz.mode_radio.set_active(1)
    assert viz.mode == "Manuel"
    assert all(b.get_active() for b in (viz.size_box, viz.rate_box, viz.seed_box))


def test_logo_absent_ou_present(tmp_path, monkeypatch):
    m = load("data/exemple.txt")
    monkeypatch.setattr(MazeVisualizer, "LOGO_PATH", tmp_path / "absent.png")
    v = MazeVisualizer(m, ALGORITHMS)
    assert not hasattr(v, "logo_ax")
    plt.close(v.fig)
    logo = tmp_path / "logo.png"
    plt.imsave(logo, np.zeros((8, 8, 3)))
    monkeypatch.setattr(MazeVisualizer, "LOGO_PATH", logo)
    v = MazeVisualizer(m, ALGORITHMS)
    assert hasattr(v, "logo_ax")
    plt.close(v.fig)
