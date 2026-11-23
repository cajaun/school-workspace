"""drawing pieces that more than one screen reuses"""

from __future__ import annotations

from typing import Iterable, Sequence

from maze_grid import Maze, Position, is_wall
from pixel_ui import Bounds, PixelCanvas


def draw_header(screen: PixelCanvas, colors: dict[str, str], title: str, subtitle: str) -> None:
    """draw the back button and the title block at the top of a menu screen"""
    screen.button("back", (12, 11, 47, 20), "MAIN MENU", colors["background"], colors["accent"], compact=True, font_size=3)
    screen.text((13, 28), title, 11, colors["text"], shadow=colors["wall"])
    screen.text((13, 43), subtitle, 4, colors["muted"], max_width=292)


def draw_top_bar(screen: PixelCanvas, colors: dict[str, str], title: str, subtitle: str) -> None:
    """draw the menu button and the title used by the run and results screens"""
    screen.button("run:menu", (8, 8, 47, 18), "MENU", colors["surface_alt"], colors["text"], compact=True, font_size=3)
    screen.text((59, 9), title, 7, colors["text"], shadow=colors["wall"])
    screen.text((59, 21), subtitle, 3, colors["muted"])


def selectable_panel(screen: PixelCanvas, colors: dict[str, str], bounds: Bounds, selected: bool) -> None:
    """raise the chosen row and frame it in the path colour"""
    screen.panel(
        bounds,
        colors["surface_alt"] if selected else colors["surface"],
        colors["path"] if selected else colors["border"],
        selected,
    )


def draw_choice_list(
    screen: PixelCanvas,
    colors: dict[str, str],
    prefix: str,
    options: Sequence[tuple[str, str]],
    selected: str,
    bounds: Bounds,
    row_height: int,
) -> None:
    """stack one clickable row per option and stop at the bottom of the box"""
    left, top, right, bottom = bounds
    for index, (value, label) in enumerate(options):
        row_top = top + index * row_height
        if row_top + row_height > bottom + 1:
            break
        is_selected = value == selected
        row = (left, row_top, right, row_top + row_height - 2)
        selectable_panel(screen, colors, row, is_selected)
        screen.target(prefix + value, row)
        screen.text((left + 6, row_top + 5), label.upper(), 3, colors["wall"] if is_selected else colors["text"])


def draw_stat(screen: PixelCanvas, colors: dict[str, str], label: str, value: str, position: tuple[int, int]) -> None:
    """draw a small label with its value underneath"""
    screen.text(position, label, 2, colors["muted"])
    screen.text((position[0], position[1] + 7), str(value), 4, colors["text"])


def draw_maze(
    screen: PixelCanvas,
    colors: dict[str, str],
    maze: Maze,
    start: Position,
    goal: Position,
    bounds: Bounds,
    visited: Iterable[Position] = (),
    path: Iterable[Position] = (),
) -> None:
    """fit the grid inside the box and colour each cell by its search state"""
    visited, path = set(visited), set(path)
    x1, y1, x2, y2 = bounds
    rows, cols = len(maze), len(maze[0])
    # square cells sized by the tighter side keep the grid centred in the box
    cell_size = max(1, min((x2 - x1) // cols, (y2 - y1) // rows))
    origin_x = x1 + ((x2 - x1) - cols * cell_size) // 2
    origin_y = y1 + ((y2 - y1) - rows * cell_size) // 2

    def cell_bounds(position: Position) -> Bounds:
        left = origin_x + position[1] * cell_size
        top = origin_y + position[0] * cell_size
        return left, top, left + cell_size, top + cell_size

    for row in range(rows):
        for col in range(cols):
            position = (row, col)
            screen.rect(cell_bounds(position), _cell_color(colors, maze, position, start, goal, visited, path), colors["grid"], 1)

    marker_size = max(3, cell_size // 2)
    screen.text_center(cell_bounds(start), "S", marker_size, colors["background"])
    screen.text_center(cell_bounds(goal), "G", marker_size, colors["background"])


def _cell_color(
    colors: dict[str, str],
    maze: Maze,
    position: Position,
    start: Position,
    goal: Position,
    visited: set[Position],
    path: set[Position],
) -> str:
    """let endpoints beat the path and the path beat visited cells"""
    if position == start:
        return colors["success"]
    if position == goal:
        return colors["danger"]
    if position in path:
        return colors["path"]
    if position in visited:
        return colors["visited"]
    return colors["wall"] if is_wall(maze[position[0]][position[1]]) else colors["open_cell"]
