"""Validation indépendante des solutions (Jean Désiré)."""
from numbers import Integral


def verifier_chemin(maze, path):
    """Vrai uniquement pour un chemin valide du départ au but."""
    if not path or path[0] != maze.start or path[-1] != maze.goal:
        return False
    for cell in path:
        if (not isinstance(cell, tuple) or len(cell) != 2
                or any(isinstance(v, bool) or not isinstance(v, Integral) for v in cell)
                or not maze.is_free(cell)):
            return False
    return all(abs(a[0]-b[0])+abs(a[1]-b[1]) == 1
               for a,b in zip(path, path[1:]))
