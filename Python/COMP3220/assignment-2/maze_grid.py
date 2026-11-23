"""grid rules shared by the solvers the generator and the screens"""

from __future__ import annotations

from typing import Iterator, Sequence


Position = tuple[int, int]
Maze = Sequence[Sequence[object]]

# bfs and dfs explore neighbours in this order so it shapes their traces
DIRECTIONS = ((1, 0), (0, 1), (-1, 0), (0, -1))
OPEN_SYMBOLS = {"0", "S", "G"}


def is_open_cell(value: object) -> bool:
    """accept text cells from the handout and integer cells from tests"""
    if isinstance(value, str):
        return value in OPEN_SYMBOLS
    return value == 0


def is_wall(value: object) -> bool:
    """match a wall written as the text 1 or the number 1"""
    return str(value) == "1"


def validate_maze(maze: Maze, start: Position, goal: Position) -> tuple[int, int]:
    """reject mazes the solvers cannot search and return the grid size"""
    if not maze:
        raise ValueError("maze must contain at least one row")

    width = len(maze[0])
    if width == 0 or any(len(row) != width for row in maze):
        raise ValueError("maze must be rectangular and non-empty")

    rows = len(maze)
    for name, position in (("start", start), ("goal", goal)):
        if len(position) != 2:
            raise ValueError(f"{name} must be a (row, col) pair")
        row, col = position
        if not (0 <= row < rows and 0 <= col < width):
            raise ValueError(f"{name} is outside the maze")
        if not is_open_cell(maze[row][col]):
            raise ValueError(f"{name} must be on an open cell")

    return rows, width


def open_neighbors(maze: Maze, position: Position) -> Iterator[Position]:
    """yield the in-bounds open cells one step away"""
    row, col = position
    rows, cols = len(maze), len(maze[0])
    for row_change, col_change in DIRECTIONS:
        next_row, next_col = row + row_change, col + col_change
        if 0 <= next_row < rows and 0 <= next_col < cols and is_open_cell(maze[next_row][next_col]):
            yield next_row, next_col
