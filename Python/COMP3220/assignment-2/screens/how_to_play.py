"""help screen with one card per solver and the controls"""

from __future__ import annotations

from pixel_ui import PixelCanvas
from ui_theme import ALGORITHM_DETAILS, SOLVERS, Theme, palette

from .widgets import draw_header


def draw_help(screen: PixelCanvas, theme: Theme) -> None:
    colors = palette(theme)
    screen.fill(colors["background"])
    draw_header(screen, colors, "HOW TO PLAY", "THREE SEARCH IDEAS, ONE MAZE, ONE ROUTE")
    for index, name in enumerate(SOLVERS):
        details = ALGORITHM_DETAILS[name]
        left = 12 + index * 101
        screen.panel((left, 52, left + 94, 163), colors["surface"], colors["border"])
        screen.text((left + 8, 60), f"0{index + 1}", 3, colors["muted"])
        screen.text((left + 8, 72), details["short_label"], 8, colors["text"])
        screen.text((left + 8, 88), details["label"].upper(), 3, colors["text"])
        screen.text((left + 8, 101), details["summary"], 4, colors["muted"], max_width=78)

    screen.panel((12, 171, 308, 199), colors["surface"], colors["border"])
    screen.text((20, 178), "CONTROLS", 4, colors["text"])
    screen.text((20, 188), "SPACE PAUSE / RESUME    ESC GO BACK    ENTER CONFIRM", 3, colors["muted"])
    screen.text((303, 181), "RUN THE SAME MAZE WITH A DIFFERENT SEARCH IDEA", 3, colors["accent"], "right", max_width=112)
