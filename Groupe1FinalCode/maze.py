"""Représentation, chargement et génération des labyrinthes (Richard)."""
from dataclasses import dataclass

import numpy as np


class MazeFormatError(ValueError):
    """Fichier de carte invalide."""


@dataclass
class Maze:
    grid: np.ndarray          # 0 = libre, 1 = mur, forme (lignes, colonnes)
    start: tuple[int, int]    # (ligne, colonne)
    goal: tuple[int, int]

    def neighbors(self, cell: tuple[int, int]) -> list[tuple[int, int]]:
        """Cases libres voisines, dans l'ordre Nord, Est, Sud, Ouest."""
        raise NotImplementedError


def load(path: str) -> Maze:
    """Charge une carte texte (#, ., S, G). Lève MazeFormatError si invalide."""
    raise NotImplementedError


def generate(n: int, extra: float = 0.0, seed: int = 0) -> Maze:
    """Génère un labyrinthe n x n (n impair >= 5), extra = fraction de murs retirés."""
    raise NotImplementedError
