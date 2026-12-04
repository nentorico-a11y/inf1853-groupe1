"""Algorithmes de recherche et mesures communes."""
from collections import deque
from dataclasses import dataclass
from functools import partial
from itertools import count
from math import hypot, inf
from heapq import heappop, heappush
from time import perf_counter
from maze import Maze, STEP_COST
Cell = tuple[int, int]
@dataclass
class SearchResult:
    path: list[Cell] | None
    nodes_expanded: int
    max_frontier_entries: int
    time_ms: float
    explored: list[Cell] | None = None
def _result(parents, goal, expanded, peak, start_time, explored):
    path = None
    if goal in parents:
        path = []
        while goal is not None:
            path.append(goal)
            goal = parents[goal]
        path.reverse()
    return SearchResult(path, expanded, peak,
                        (perf_counter() - start_time) * 1000, explored)
def _uninformed(maze, trace, depth_first):
    """BFS : file FIFO ; DFS : pile LIFO. Chaque état est développé une fois."""
    t0 = perf_counter()
    frontier = deque([maze.start])
    parents = {maze.start: None}
    expanded, peak = 0, 1
    explored = [] if trace else None
    while frontier:
        current = frontier.pop() if depth_first else frontier.popleft()
        if maze.is_goal(current):
            return _result(parents, current, expanded, peak, t0, explored)
        expanded += 1
        if trace:
            explored.append(current)
        neighbors = maze.neighbors(current)
        # Inverser l'empilement pour visiter Nord, Est, Sud, Ouest.
        for neighbor in reversed(neighbors) if depth_first else neighbors:
            if neighbor not in parents:
                parents[neighbor] = current
                frontier.append(neighbor)
        peak = max(peak, len(frontier))
    return _result(parents, maze.goal, expanded, peak, t0, explored)
def bfs(maze: Maze, trace=False) -> SearchResult:
    return _uninformed(maze, trace, False)
def dfs(maze: Maze, trace=False) -> SearchResult:
    return _uninformed(maze, trace, True)
def _heuristic_value(cell, goal, heuristic):
    dr, dc = abs(cell[0] - goal[0]), abs(cell[1] - goal[1])
    if heuristic == 'manhattan':
        return dr + dc
    if heuristic == 'euclidean':
        return hypot(dr, dc)
    raise ValueError(f'Heuristique inconnue : {heuristic}')
def astar(maze: Maze, heuristic='manhattan', trace=False) -> SearchResult:
    """Priorité f = g + h ; égalités départagées uniquement par ordre d’insertion."""
    t0 = perf_counter()
    order = count()
    h = _heuristic_value(maze.start, maze.goal, heuristic)
    frontier = [(h, next(order), maze.start)]
    parents = {maze.start: None}
    costs = {maze.start: 0}
    closed = set()
    expanded, peak = 0, 1
    explored = [] if trace else None
    while frontier:
        _, _, current = heappop(frontier)
        if maze.is_goal(current):
            return _result(parents, current, expanded, peak, t0, explored)
        if current in closed:
            continue
        closed.add(current)
        expanded += 1
        if trace:
            explored.append(current)
        for neighbor in maze.neighbors(current):
            g = costs[current] + STEP_COST  # direct : step_cost() fausserait le temps
            if neighbor not in closed and g < costs.get(neighbor, inf):
                costs[neighbor], parents[neighbor] = g, current
                h = _heuristic_value(neighbor, maze.goal, heuristic)
                heappush(frontier, (g + h, next(order), neighbor))
        peak = max(peak, len(frontier))
    return _result(parents, maze.goal, expanded, peak, t0, explored)
def glouton(maze: Maze, heuristic='manhattan', trace=False) -> SearchResult:
    """Glouton meilleur d'abord : priorité h seule (g ignoré), égalités par ordre d'insertion.

    Recherche en graphe (ensemble fermé, chaque case découverte une seule fois) :
    complète sur une grille finie, mais non optimale.
    """
    t0 = perf_counter()
    order = count()
    frontier = [(_heuristic_value(maze.start, maze.goal, heuristic), next(order), maze.start)]
    parents = {maze.start: None}
    expanded, peak = 0, 1
    explored = [] if trace else None
    while frontier:
        _, _, current = heappop(frontier)
        if maze.is_goal(current):
            return _result(parents, current, expanded, peak, t0, explored)
        expanded += 1
        if trace:
            explored.append(current)
        for neighbor in maze.neighbors(current):
            if neighbor not in parents:
                parents[neighbor] = current
                h = _heuristic_value(neighbor, maze.goal, heuristic)
                heappush(frontier, (h, next(order), neighbor))
        peak = max(peak, len(frontier))
    return _result(parents, maze.goal, expanded, peak, t0, explored)
ALGORITHMS = {
    'BFS': bfs,
    'DFS': dfs,
    'A* (Manhattan)': partial(astar, heuristic='manhattan'),
    'A* (Euclidienne)': partial(astar, heuristic='euclidean'),
    'Glouton (Manhattan)': partial(glouton, heuristic='manhattan'),
}
# Méthodes dont l'optimalité est garantie (coût unitaire, heuristique admissible).
OPTIMALES = ('BFS', 'A* (Manhattan)', 'A* (Euclidienne)')
