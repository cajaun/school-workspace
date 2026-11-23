"""results screen that sets the three finished searches side by side"""

from __future__ import annotations

from typing import Sequence

from maze_grid import Maze, Position
from pixel_ui import PixelCanvas
from run_session import Stats, compare_winners
from ui_theme import ALGORITHM_DETAILS, MAZE_PRESETS, SOLVERS, Theme, palette

from .widgets import draw_maze, draw_stat, draw_top_bar


CompareResults = dict[str, tuple[Sequence[Position], Sequence[Position], Stats]]


def draw_compare_results(
    screen: PixelCanvas,
    theme: Theme,
    preset_name: str,
    maze: Maze,
    start: Position,
    goal: Position,
    results: CompareResults,
) -> None:
    colors = palette(theme)
    screen.fill(colors["background"])
    draw_top_bar(screen, colors, "RESULTS", f"{MAZE_PRESETS[preset_name]['label'].upper()}  /  SAME MAZE, THREE STRATEGIES")

    stats_by_name = {name: results[name][2] for name in SOLVERS if name in results}
    winners = compare_winners(stats_by_name)
    for index, name in enumerate(SOLVERS):
        if name in results:
            _draw_solver_card(screen, colors, index, name, results[name], maze, start, goal, name in winners)
    _draw_expansion_chart(screen, colors, stats_by_name, winners)
    _draw_verdict(screen, colors, winners)


def _draw_solver_card(
    screen: PixelCanvas,
    colors: dict[str, str],
    index: int,
    name: str,
    result: tuple[Sequence[Position], Sequence[Position], Stats],
    maze: Maze,
    start: Position,
    goal: Position,
    best: bool,
) -> None:
    """draw one finished trace with its numbers and a badge for the winner"""
    path, visited_order, stats = result
    details = ALGORITHM_DETAILS[name]
    left = 8 + index * 102
    screen.panel((left, 32, left + 98, 148), colors["surface"], colors["path"] if best else colors["border"], best)
    screen.text((left + 6, 37), details["short_label"], 6, colors["text"])
    screen.text((left + 30, 38), details["label"].upper(), 3, colors["muted"])
    if best:
        badge = (left + 68, 36, left + 93, 44)
        screen.panel(badge, colors["path"], colors["path"])
        screen.text_center(badge, "BEST", 3, colors["wall"])
    draw_maze(screen, colors, maze, start, goal, (left + 6, 49, left + 92, 117), visited_order, path)
    draw_stat(screen, colors, "EXPANDED", str(stats.get("nodes_expanded", 0)), (left + 6, 123))
    draw_stat(screen, colors, "ROUTE", str(stats.get("path_length", 0)), (left + 40, 123))
    draw_stat(screen, colors, "MOVES", str(stats.get("path_cost", 0)), (left + 68, 123))


def _draw_expansion_chart(screen: PixelCanvas, colors: dict[str, str], stats_by_name: dict[str, Stats], winners: list[str]) -> None:
    """scale each bar against the solver that expanded the most cells"""
    screen.panel((8, 153, 220, 202), colors["surface"], colors["border"])
    screen.text((14, 158), "NODES EXPANDED", 4, colors["text"])
    screen.text((214, 159), "FEWER IS BETTER", 3, colors["muted"], "right")
    most = max([stats.get("nodes_expanded", 0) for stats in stats_by_name.values()] + [1])
    for index, name in enumerate(SOLVERS):
        if name not in stats_by_name:
            continue
        expanded = stats_by_name[name].get("nodes_expanded", 0)
        top = 169 + index * 11
        screen.text((14, top + 1), ALGORITHM_DETAILS[name]["short_label"].upper(), 3, colors["text"])
        screen.rect((36, top, 186, top + 7), colors["wall"], colors["grid"])
        width = max(1, int(149 * expanded / most))
        screen.rect((37, top + 1, 37 + width, top + 6), colors["path"] if name in winners else colors["accent"])
        screen.text((214, top + 1), str(expanded), 3, colors["text"], "right")


def _draw_verdict(screen: PixelCanvas, colors: dict[str, str], winners: list[str]) -> None:
    """name the winning solvers and offer a rerun or the menu"""
    screen.panel((225, 153, 312, 202), colors["surface"], colors["border"])
    screen.text((231, 158), "LEAST WORK", 3, colors["muted"])
    verdict = " + ".join(ALGORITHM_DETAILS[name]["short_label"].upper() for name in winners) or "NO ROUTE"
    screen.text((231, 166), verdict, 4, colors["text"], max_width=76)
    screen.button("results:again", (231, 177, 306, 187), "RUN AGAIN", colors["accent"], colors["accent_text"], font_size=3)
    screen.button("run:menu", (231, 190, 306, 199), "MAIN MENU", colors["surface_alt"], colors["text"], font_size=3)
