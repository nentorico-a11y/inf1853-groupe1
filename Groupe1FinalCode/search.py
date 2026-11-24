"""Algorithmes de recherche BFS, DFS et A* (Elie)."""
from dataclasses import dataclass

from maze import Maze


@dataclass
class SearchResult:
    path: list[tuple[int, int]] | None          # None = absence de solution
    nodes_expanded: int                         # le but sélectionné n'est pas compté
    max_frontier_entries: int                   # entrées réellement stockées
    time_ms: float                              # recherche seule
    explored: list[tuple[int, int]] | None = None  # rempli seulement si trace=True


def bfs(maze: Maze, trace: bool = False) -> SearchResult:
    raise NotImplementedError


def dfs(maze: Maze, trace: bool = False) -> SearchResult:
    raise NotImplementedError


def astar(maze: Maze, heuristic: str = "manhattan", trace: bool = False) -> SearchResult:
    raise NotImplementedError
