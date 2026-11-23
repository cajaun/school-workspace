"""generate practice mazes and keep the assignment maze untouched"""

from __future__ import annotations

import random

from maze_data import BENCHMARK_GOAL, BENCHMARK_MAZE, BENCHMARK_START, copy_maze
from maze_grid import Maze, Position, open_neighbors
from ui_theme import MAZE_PRESETS


MazeBundle = tuple[list[list[str]], Position, Position]

# carving jumps two cells so a wall stays between passages
_CARVE_STEPS = ((2, 0), (0, 2), (-2, 0), (0, -2))


def generate_maze(rows: int, cols: int, seed: int | None = None) -> MazeBundle:
    """carve a connected maze with recursive backtracking and a fixed seed option for tests"""
    if rows < 5 or cols < 5:
        raise ValueError("generated mazes must be at least 5 by 5")

    # odd sizes give the carver a solid outer wall on all four sides
    rows = rows if rows % 2 else rows - 1
    cols = cols if cols % 2 else cols - 1
    rng = random.Random(seed)
    maze = [["1" for _ in range(cols)] for _ in range(rows)]
    start = (1, 1)
    goal = (rows - 2, cols - 2)
    stack = [start]
    maze[start[0]][start[1]] = "0"

    while stack:
        current_row, current_col = stack[-1]
        choices = []
        for row_change, col_change in _CARVE_STEPS:
            next_row = current_row + row_change
            next_col = current_col + col_change
            if 1 <= next_row < rows - 1 and 1 <= next_col < cols - 1 and maze[next_row][next_col] == "1":
                choices.append((next_row, next_col, row_change // 2, col_change // 2))

        # a dead end sends the carver back to the last cell with uncarved neighbours
        if not choices:
            stack.pop()
            continue

        next_row, next_col, wall_row, wall_col = rng.choice(choices)
        maze[current_row + wall_row][current_col + wall_col] = "0"
        maze[next_row][next_col] = "0"
        stack.append((next_row, next_col))

    maze[start[0]][start[1]] = "S"
    maze[goal[0]][goal[1]] = "G"
    return maze, start, goal


def create_maze(preset_name: str, seed: int | None = None) -> MazeBundle:
    """return a fresh copy of the chosen preset so a run cannot edit the source"""
    if preset_name == "benchmark":
        return copy_maze(BENCHMARK_MAZE), BENCHMARK_START, BENCHMARK_GOAL

    preset = MAZE_PRESETS.get(preset_name)
    if preset is None or "rows" not in preset or "cols" not in preset:
        raise ValueError(f"unknown maze preset: {preset_name}")
    return generate_maze(preset["rows"], preset["cols"], seed)


def maze_is_connected(maze: Maze, start: Position, goal: Position) -> bool:
    """flood out from the start and report whether the flood reached the goal"""
    frontier = [start]
    seen = {start}
    while frontier:
        current = frontier.pop()
        if current == goal:
            return True
        for neighbor in open_neighbors(maze, current):
            if neighbor not in seen:
                seen.add(neighbor)
                frontier.append(neighbor)
    return False
