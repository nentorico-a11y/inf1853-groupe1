import pytest
from maze import Maze, generate, load
from search import astar, bfs, dfs, glouton

def assert_valid_path(maze: Maze, path: list[tuple[int, int]]) -> None:
    assert path is not None and len(path) >= 1
    assert path[0] == maze.start
    assert path[-1] == maze.goal

    rows, cols = maze.shape
    for r, c in path:
        assert 0 <= r < rows and 0 <= c < cols
        assert maze.grid[r, c] == 0

    for (r1, c1), (r2, c2) in zip(path, path[1:]):
        assert abs(r1 - r2) + abs(c1 - c2) == 1

@pytest.mark.parametrize(
    "search_fn",
    [
        lambda m, t=False: bfs(m, trace=t),
        lambda m, t=False: dfs(m, trace=t),
        lambda m, t=False: astar(m, heuristic="manhattan", trace=t),
        lambda m, t=False: astar(m, heuristic="euclidean", trace=t),
        lambda m, t=False: glouton(m, trace=t),
    ],
)
def test_all_algorithms_exemple(search_fn):
    maze = load("data/exemple.txt")
    res = search_fn(maze, True)
    assert res.path is not None
    assert_valid_path(maze, res.path)
    assert len(res.path) - 1 >= 40   # 40 = optimum (BFS, A*) ; DFS et glouton peuvent faire un détour
    assert res.explored is not None
    assert maze.goal not in res.explored

@pytest.mark.parametrize(
    "search_fn",
    [
        lambda m: bfs(m),
        lambda m: dfs(m),
        lambda m: astar(m, heuristic="manhattan"),
        lambda m: astar(m, heuristic="euclidean"),
        lambda m: glouton(m),
    ],
)
def test_start_equals_goal(search_fn):
    maze = Maze(grid=[[1, 1, 1], [1, 0, 1], [1, 1, 1]], start=(1, 1), goal=(1, 1))
    res = search_fn(maze)
    assert res.path == [(1, 1)]
    assert len(res.path) - 1 == 0
    assert res.nodes_expanded == 0

@pytest.mark.parametrize(
    "search_fn",
    [
        lambda m: bfs(m),
        lambda m: dfs(m),
        lambda m: astar(m, heuristic="manhattan"),
        lambda m: astar(m, heuristic="euclidean"),
        lambda m: glouton(m),
    ],
)
def test_isolated_goal(search_fn):
    maze = Maze(
        grid=[
            [1, 1, 1, 1, 1],
            [1, 0, 1, 0, 1],
            [1, 1, 1, 1, 1],
        ],
        start=(1, 1),
        goal=(1, 3),
    )
    res = search_fn(maze)
    assert res.path is None

def test_optimality_and_dominance_on_generated_mazes():
    for seed in (1, 7, 42):
        maze = generate(21, extra=0.25, seed=seed)
        res_bfs = bfs(maze)
        res_dfs = dfs(maze)
        res_man = astar(maze, heuristic="manhattan")
        res_euc = astar(maze, heuristic="euclidean")

        assert res_bfs.path is not None
        assert res_dfs.path is not None
        assert res_man.path is not None
        assert res_euc.path is not None

        assert_valid_path(maze, res_bfs.path)
        assert_valid_path(maze, res_dfs.path)
        assert_valid_path(maze, res_man.path)
        assert_valid_path(maze, res_euc.path)

        opt_len = len(res_bfs.path) - 1
        assert len(res_man.path) - 1 == opt_len
        assert len(res_euc.path) - 1 == opt_len
        assert len(res_dfs.path) - 1 >= opt_len
        res_glo = glouton(maze)
        assert_valid_path(maze, res_glo.path)
        assert len(res_glo.path) - 1 >= opt_len

