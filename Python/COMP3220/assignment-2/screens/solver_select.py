"""strategy list where the player picks a solver before a run"""

from __future__ import annotations

from maze_data import BENCHMARK_GOAL, BENCHMARK_MAZE, BENCHMARK_START
from maze_grid import Maze, Position
from maze_solver import bfs
from pixel_ui import PixelCanvas
from ui_theme import ALGORITHM_DETAILS, SOLVERS, Theme, palette

from .widgets import draw_header, draw_maze, selectable_panel


def draw_solver_select(screen: PixelCanvas, theme: Theme, selected_solver: str, maze: Maze, start: Position, goal: Position) -> None:
    colors = palette(theme)
    screen.fill(colors["background"])
    draw_header(screen, colors, "SELECT MODE", "CHOOSE A STRATEGY, THEN START THE RUN")

    screen.text((13, 52), "SEARCH STRATEGIES", 4, colors["muted"])
    for index, name in enumerate(SOLVERS):
        _draw_solver_card(screen, colors, index, name, name == selected_solver)

    preview = (224, 60, 308, 174)
    screen.panel(preview, colors["surface"], colors["border"])
    screen.text((230, 65), "MODE PREVIEW", 4, colors["muted"])
    screen.text((230, 75), ALGORITHM_DETAILS[selected_solver]["summary"], 4, colors["text"], max_width=74)
    # the preview falls back to the handout maze before the first run loads one
    if not maze:
        maze, start, goal = BENCHMARK_MAZE, BENCHMARK_START, BENCHMARK_GOAL
    draw_maze(screen, colors, maze, start, goal, (230, 97, 303, 149), path=bfs(maze, start, goal)[0])
    screen.text((230, 155), "YELLOW ROUTE SHOWS THE RESULT", 3, colors["muted"], max_width=70)
    screen.text((230, 162), "THIS SCREEN WILL REVEAL", 3, colors["muted"], max_width=70)

    screen.button("select:start", (12, 195, 108, 205), "START RUN", colors["accent"], colors["accent_text"], font_size=4)
    screen.button("select:compare", (112, 195, 208, 205), "COMPARE ALL", colors["surface_alt"], colors["text"], font_size=4)
    screen.button("select:settings", (212, 195, 308, 205), "SETTINGS", colors["surface_alt"], colors["text"], font_size=4)


def _draw_solver_card(screen: PixelCanvas, colors: dict[str, str], index: int, name: str, selected: bool) -> None:
    """draw one clickable strategy row with its select badge"""
    details = ALGORITHM_DETAILS[name]
    top = 60 + index * 40
    key = f"select:solver:{name}"
    row = (13, top, 216, top + 34)
    selectable_panel(screen, colors, row, selected)
    screen.target(key, row)
    screen.text((19, top + 6), f"0{index + 1}", 3, colors["muted"])
    screen.text((19, top + 17), details["short_label"], 8, colors["text"])
    screen.text((53, top + 7), details["label"].upper(), 4, colors["text"])
    screen.text((53, top + 17), details["summary"], 3, colors["muted"], max_width=116)
    badge = (177, top + 8, 211, top + 25)
    active = selected or screen.hovered_key == key
    screen.panel(
        badge,
        colors["path"] if selected else colors["surface_alt"],
        colors["path"] if active else colors["border"],
        active,
    )
    screen.text_center(badge, "SELECTED" if selected else "SELECT", 3, colors["wall"] if selected else colors["text"])
