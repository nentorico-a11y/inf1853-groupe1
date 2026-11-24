"""Vérifie que le squelette s'importe correctement sur chaque machine."""
import maze
import search


def test_les_modules_s_importent():
    assert hasattr(maze, "load")
    assert hasattr(search, "bfs")


def test_erreur_de_format_est_une_valueerror():
    assert issubclass(maze.MazeFormatError, ValueError)
