"""bfs dfs and a* search that return the same path trace and stats format"""

from __future__ import annotations

from collections import deque
from heapq import heappop, heappush
from itertools import count
from numbers import Real
from typing import Callable

from maze_grid import Maze, Position, open_neighbors, validate_maze


Heuristic = Callable[[Position, Position], int | float]
SearchResult = tuple[list[Position], list[Position], dict[str, int | float]]


def manhattan_distance(node: Position, goal: Position) -> int:
    """count the moves between two cells on an empty grid"""
    return abs(node[0] - goal[0]) + abs(node[1] - goal[1])


def bfs(maze: Maze, start: Position, goal: Position) -> SearchResult:
    """return a shortest path and the breadth first search trace"""
    return _uninformed_search(maze, start, goal, depth_first=False)


def dfs(maze: Maze, start: Position, goal: Position) -> SearchResult:
    """return a valid path and the depth first search trace"""
    return _uninformed_search(maze, start, goal, depth_first=True)


def astar(maze: Maze, start: Position, goal: Position, heuristic: Heuristic = manhattan_distance) -> SearchResult:
    """return a cost optimal path and the a star search trace"""
    validate_maze(maze, start, goal)
    sequence = count()
    start_estimate = _checked_heuristic(heuristic, start, goal)
    # entries sort by f then by h so ties favour cells nearer the goal
    frontier = [(start_estimate, start_estimate, next(sequence), start, 0)]
    parents: dict[Position, Position | None] = {start: None}
    g_scores: dict[Position, int] = {start: 0}
    expanded_costs: dict[Position, int] = {}
    visited_order: list[Position] = []

    while frontier:
        _, _, _, current, queued_cost = heappop(frontier)
        current_cost = g_scores.get(current)
        # a cheaper route makes older heap entries for this cell stale
        if current_cost is None or queued_cost != current_cost:
            continue

        previous_cost = expanded_costs.get(current)
        if previous_cost is not None and current_cost >= previous_cost:
            continue
        expanded_costs[current] = current_cost
        visited_order.append(current)

        if current == goal:
            break

        # reopen a neighbour each time a cheaper route reaches it
        for neighbor in open_neighbors(maze, current):
            tentative_cost = current_cost + 1
            if tentative_cost >= g_scores.get(neighbor, float("inf")):
                continue

            parents[neighbor] = current
            g_scores[neighbor] = tentative_cost
            estimate = _checked_heuristic(heuristic, neighbor, goal)
            heappush(frontier, (tentative_cost + estimate, estimate, next(sequence), neighbor, tentative_cost))

    path = _reconstruct_path(parents, start, goal)
    return path, visited_order, _make_stats(path, visited_order, g_scores.get(goal, 0))


# the run session looks solvers up by name through this one table
ALGORITHMS: dict[str, Callable[..., SearchResult]] = {"bfs": bfs, "dfs": dfs, "astar": astar}


def _uninformed_search(maze: Maze, start: Position, goal: Position, depth_first: bool) -> SearchResult:
    """share one loop between bfs as a queue and dfs as a stack"""
    validate_maze(maze, start, goal)
    frontier = deque([start])
    parents: dict[Position, Position | None] = {start: None}
    visited_order: list[Position] = []

    while frontier:
        # a stack takes the newest cell and a queue takes the oldest
        current = frontier.pop() if depth_first else frontier.popleft()
        visited_order.append(current)

        if current == goal:
            break

        neighbors = list(open_neighbors(maze, current))
        # dfs pushes in reverse so the first direction comes off the stack first
        for neighbor in reversed(neighbors) if depth_first else neighbors:
            # marking cells on discovery keeps duplicates out of the frontier
            if neighbor in parents:
                continue
            parents[neighbor] = current
            frontier.append(neighbor)

    path = _reconstruct_path(parents, start, goal)
    return path, visited_order, _make_stats(path, visited_order, len(path) - 1)


def _reconstruct_path(parents: dict[Position, Position | None], start: Position, goal: Position) -> list[Position]:
    """walk parent links back from the goal and return the route from the start"""
    if goal not in parents:
        return []

    path: list[Position] = []
    current: Position | None = goal
    while current is not None:
        path.append(current)
        if current == start:
            return path[::-1]
        current = parents[current]

    return []


def _make_stats(path: list[Position], visited_order: list[Position], path_cost: int | float) -> dict[str, int | float]:
    """report zero length and cost for a search that found no route"""
    return {
        "nodes_expanded": len(visited_order),
        "path_length": len(path),
        "path_cost": path_cost if path else 0,
    }


def _checked_heuristic(heuristic: Heuristic, node: Position, goal: Position) -> int | float:
    """stop a custom heuristic that returns a negative or non-numeric estimate"""
    value = heuristic(node, goal)
    if not isinstance(value, Real):
        raise TypeError("heuristic must return a number")
    if value < 0:
        raise ValueError("heuristic must return a non-negative value")
    return value
