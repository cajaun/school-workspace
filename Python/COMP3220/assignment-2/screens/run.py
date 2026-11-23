"""run screen with the live route map and the run status panel"""

from __future__ import annotations

from maze_data import BENCHMARK_MAZE
from pixel_ui import PixelCanvas
from run_session import RunScreenState
from ui_theme import ALGORITHM_DETAILS, MAZE_PRESETS, PACE_OPTIONS, Theme, palette

from .widgets import draw_maze, draw_stat, draw_top_bar


def draw_run(screen: PixelCanvas, theme: Theme, state: RunScreenState) -> None:
    colors = palette(theme)
    screen.fill(colors["background"])
    current_name = state.algorithm_queue[state.algorithm_index] if state.algorithm_queue else state.selected_solver
    title = "COMPARE" if state.active_mode == "all" else ALGORITHM_DETAILS[current_name]["short_label"].upper()
    draw_top_bar(screen, colors, title, MAZE_PRESETS[state.preset_name]["label"].upper())
    screen.text((310, 11), f"RUN {state.algorithm_index + 1}/{len(state.algorithm_queue)}", 3, colors["muted"], "right")

    screen.panel((8, 32, 220, 202), colors["surface"], colors["border"])
    screen.panel((225, 32, 312, 202), colors["surface"], colors["border"])
    screen.text((15, 39), "ROUTE MAP", 4, colors["text"])
    screen.text((211, 39), "S START  G GOAL", 3, colors["muted"], "right")
    # the indexes reveal the trace one cell per animation frame
    draw_maze(
        screen,
        colors,
        state.maze or BENCHMARK_MAZE,
        state.start,
        state.goal,
        (14, 50, 214, 193),
        state.visited_order[: state.visit_index],
        state.path[: state.path_index],
    )
    _draw_status_panel(screen, colors, state, current_name)
    _draw_controls(screen, colors, state)


def _draw_status_panel(screen: PixelCanvas, colors: dict[str, str], state: RunScreenState, current_name: str) -> None:
    """show the solver summary and progress bar and live counts"""
    details = ALGORITHM_DETAILS[current_name]
    screen.text((232, 41), details["label"].upper(), 4, colors["text"])
    screen.text((232, 50), details["summary"], 3, colors["muted"], max_width=72)
    screen.panel((231, 72, 306, 119), colors["surface_alt"], colors["border"])
    screen.text((236, 78), "RUN STATUS", 3, colors["muted"])
    screen.text((236, 88), state.status_text.upper(), 4, colors["text"], max_width=62)
    screen.rect((236, 105, 301, 109), colors["wall"], colors["grid"])
    screen.rect((237, 106, 237 + int(63 * state.progress / 100), 108), colors["accent"])

    draw_stat(screen, colors, "EXPANDED", state.expanded_text, (232, 124))
    draw_stat(screen, colors, "ROUTE", state.route_text, (271, 124))
    draw_stat(screen, colors, "MOVES", state.cost_text, (232, 143))
    draw_stat(screen, colors, "PACE", PACE_OPTIONS[state.pace_name]["label"], (271, 143))


def _draw_controls(screen: PixelCanvas, colors: dict[str, str], state: RunScreenState) -> None:
    """pick the follow-up button from the run mode and queue position"""
    screen.button("run:pause", (231, 163, 306, 173), "RESUME" if state.paused else "PAUSE", colors["accent"], colors["accent_text"], font_size=3)
    follow_up = (231, 176, 306, 186)
    if state.algorithm_index + 1 < len(state.algorithm_queue):
        screen.button("run:next", follow_up, "NEXT SOLVER", colors["surface_alt"], colors["text"], font_size=3)
    elif state.active_mode == "all":
        screen.button("run:results", follow_up, "VIEW RESULTS", colors["accent_soft"], colors["text"], font_size=3)
    else:
        # a single run returns to the strategy list for the next pick
        screen.button("run:select", follow_up, "CHANGE SOLVER", colors["surface_alt"], colors["text"], font_size=3)
    screen.button("run:restart", (231, 189, 268, 199), "RESTART", colors["surface_alt"], colors["muted"], font_size=3)
    screen.button("run:new", (270, 189, 306, 199), "NEW", colors["surface_alt"], colors["muted"], font_size=3)
