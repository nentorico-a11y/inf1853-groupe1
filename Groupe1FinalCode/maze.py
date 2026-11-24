"""Labyrinthe : représentation, validation, lecture TXT et génération (Richard)."""
import random
from dataclasses import dataclass
from numbers import Integral, Real
from pathlib import Path
import numpy as np

DIRECTIONS = ((-1, 0), (0, 1), (1, 0), (0, -1))
STEP_COST = 1

class MazeFormatError(ValueError):
    """Carte invalide."""

@dataclass
class Maze:
    grid: np.ndarray
    start: tuple[int, int]
    goal: tuple[int, int]

    def __post_init__(self):
        raw = np.asarray(self.grid, dtype=object)
        if raw.ndim != 2 or not raw.size:
            raise MazeFormatError("Grille rectangulaire non vide requise")
        if any(not isinstance(v, (int, np.integer)) or isinstance(v, (bool, np.bool_))
               or v not in (0, 1) for v in raw.flat):
            raise MazeFormatError("La grille doit contenir des entiers 0 ou 1")
        self.grid = raw.astype(int)
        self.set_start(self.start)
        self.set_goal(self.goal)

    @property
    def shape(self):
        return self.grid.shape

    @staticmethod
    def _coords(cell):
        """(ligne, colonne) en entiers Python, ou None si la forme est invalide."""
        if not isinstance(cell, (list, tuple, np.ndarray)) or np.shape(cell) != (2,):
            return None
        if any(not isinstance(v, (int, np.integer)) or isinstance(v, (bool, np.bool_)) for v in cell):
            return None
        return int(cell[0]), int(cell[1])

    def _libre(self, r, c):  # test rapide, coordonnées déjà entières
        rows, cols = self.grid.shape
        return 0 <= r < rows and 0 <= c < cols and self.grid[r, c] == 0

    def is_free(self, cell):
        rc = self._coords(cell)
        return rc is not None and bool(self._libre(*rc))

    def _position(self, cell):
        rc = self._coords(cell)
        if rc is None:
            raise MazeFormatError("Deux coordonnées entières requises")
        if not self._libre(*rc):
            raise MazeFormatError("Position hors grille ou dans un mur")
        return rc

    def set_start(self, cell):
        self.start = self._position(cell)

    def set_goal(self, cell):
        self.goal = self._position(cell)

    def is_goal(self, state):
        return state == self.goal

    def neighbors(self, cell):
        r, c = cell
        return [(r+dr, c+dc) for dr, dc in DIRECTIONS if self._libre(r+dr, c+dc)]

    def step_cost(self, state, next_state):
        if (not (self.is_free(state) and self.is_free(next_state))
                or abs(state[0]-next_state[0]) + abs(state[1]-next_state[1]) != 1):
            raise MazeFormatError("Transition invalide")
        return STEP_COST

    def formal_description(self):
        rows, cols = self.shape
        return dict(dimensions=self.shape, total_cells=rows*cols,
                    state_space_size=int(np.sum(self.grid == 0)), initial_state=self.start,
                    goal_state=self.goal, actions=["Nord (-1,0)", "Est (0,1)", "Sud (1,0)", "Ouest (0,-1)"],
                    branching_factor_max=4, step_cost=STEP_COST,
                    environment_properties=dict(observability="Complètement observable",
                    determinism="Déterministe", episodic="Séquentiel", dynamism="Statique",
                    discreteness="Discret", agents="Mono-agent", knowledge="Connu"))

    def to_text(self):
        if self.start == self.goal or min(self.shape) < 2:
            raise MazeFormatError("Carte non représentable en TXT")
        return "\n".join("".join("S" if (r,c)==self.start else "G" if (r,c)==self.goal
                         else "#" if self.grid[r,c] else "." for c in range(self.shape[1]))
                         for r in range(self.shape[0])) + "\n"
    def save(self, path):
        text = self.to_text()  # Valider avant de créer ou modifier un fichier.
        destination = Path(path)
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(text, encoding="utf-8")


def load(path: str) -> Maze:
    lines = Path(path).read_text(encoding="utf-8").splitlines()
    while lines and not lines[-1].strip():
        lines.pop()
    if len(lines)<2 or len(lines[0])<2 or any(len(r)!=len(lines[0]) for r in lines):
        raise MazeFormatError("Grille rectangulaire de 2 x 2 minimum")
    text = "".join(lines)
    if set(text)-set("#.SG") or text.count("S")!=1 or text.count("G")!=1:
        raise MazeFormatError("Caractères # . S G et un seul S et G requis")
    return Maze([[int(c=="#") for c in r] for r in lines],
                divmod(text.index("S"),len(lines[0])), divmod(text.index("G"),len(lines[0])))


def generate(n: int, extra: float = 0.0, seed: int = 0):
    """
    Génère un labyrinthe reproductible de dimensions carrées impaires >= 5.
    1. Construit un labyrinthe parfait (arbre couvrant via Randomized DFS) préservant la bordure extérieure.
    2. Supprime aléatoirement une fraction `extra` (ex. 0.0, 0.10, 0.20) des murs internes
       pour introduire des cycles et des chemins alternatifs.
    """
    if isinstance(n, bool) or not isinstance(n, Integral) or n < 5 or n % 2 == 0:
        raise ValueError("Les dimensions doivent être des entiers impairs >= 5.")
    if (isinstance(extra, bool) or not isinstance(extra, Real)
            or not 0 <= extra <= 1):
        raise ValueError("Le taux de passages ajoutés doit être compris entre 0.0 et 1.0.")

    if isinstance(seed, (bool, np.bool_)) or not isinstance(seed, Integral):
        raise ValueError("seed doit être un entier Python ou NumPy, sans booléen.")

    rows = cols = int(n)
    rng = random.Random(int(seed))
    grid = np.ones((rows, cols), dtype=int)

    start = (1, 1)
    goal = (rows - 2, cols - 2)

    grid[start] = 0
    stack: list[tuple[int, int]] = [start]

    while stack:
        r, c = stack[-1]
        candidates: list[tuple[int, int, int, int]] = []
        for dr, dc in DIRECTIONS:
            nr, nc = r + 2 * dr, c + 2 * dc
            if 1 <= nr < rows - 1 and 1 <= nc < cols - 1 and grid[nr, nc] == 1:
                candidates.append((nr, nc, r + dr, c + dc))

        if candidates:
            nr, nc, wall_r, wall_c = rng.choice(candidates)
            grid[wall_r, wall_c] = 0
            grid[nr, nc] = 0
            stack.append((nr, nc))
        else:
            stack.pop()

    # Exclure les piliers et utiliser le même ordre pour chaque taux.
    walls = [(r, c) for r in range(1, rows - 1)
             for c in range(1, cols - 1)
             if (r + c) % 2 == 1 and grid[r, c] == 1]
    rng.shuffle(walls)
    for cell in walls[:round(len(walls) * extra)]:
        grid[cell] = 0

    return Maze(grid=grid, start=start, goal=goal)
