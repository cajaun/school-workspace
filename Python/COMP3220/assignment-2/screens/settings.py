"""options screen for the maze preset and pace and palette and trail"""

from __future__ import annotations

from pixel_ui import PixelCanvas
from ui_theme import MAZE_PRESETS, PACE_OPTIONS, THEMES, Theme, palette

from .widgets import draw_choice_list, draw_header, selectable_panel


_PALETTE_LABELS = {"canopy": "CAN", "moon": "MOON", "ember": "EMB"}


def draw_settings(screen: PixelCanvas, theme: Theme, preset_name: str, pace_name: str, theme_key: str, show_trace: bool) -> None:
    colors = palette(theme)
    screen.fill(colors["background"])
    draw_header(screen, colors, "OPTIONS", "CHOOSE THE MAZE, PACE, PALETTE, AND SEARCH DETAIL")

    screen.text((13, 52), "MAZE LAYOUT", 4, colors["muted"])
    for index, (key, details) in enumerate(MAZE_PRESETS.items()):
        top = 60 + index * 40
        row = (13, top, 216, top + 34)
        selectable_panel(screen, colors, row, key == preset_name)
        screen.target(f"settings:preset:{key}", row)
        screen.text((19, top + 6), f"0{index + 1}", 3, colors["muted"])
        screen.text((53, top + 7), details["label"].upper(), 4, colors["text"])
        screen.text((53, top + 18), details["description"], 3, colors["muted"], max_width=116)

    screen.panel((224, 60, 308, 174), colors["surface"], colors["border"])
    screen.text((230, 65), "RUN STYLE", 4, colors["text"])
    screen.text((230, 75), "TUNE THE SEARCH", 3, colors["muted"])
    paces = tuple((key, value["label"]) for key, value in PACE_OPTIONS.items())
    draw_choice_list(screen, colors, "settings:pace:", paces, pace_name, (230, 84, 302, 130), 15)
    _draw_palette_chips(screen, colors, theme_key)
    trail_label = f"TRAIL {'ON' if show_trace else 'OFF'}"
    screen.button("settings:trace", (230, 160, 302, 171), trail_label, colors["surface_alt"], colors["text"], font_size=3)


def _draw_palette_chips(screen: PixelCanvas, colors: dict[str, str], theme_key: str) -> None:
    """draw one small chip per palette in a row"""
    screen.text((230, 137), "PALETTE", 3, colors["muted"])
    for index, key in enumerate(THEMES):
        left = 230 + index * 24
        chip = (left, 143, left + 22, 155)
        selected = key == theme_key
        screen.panel(
            chip,
            colors["accent"] if selected else colors["surface_alt"],
            colors["path"] if selected else colors["border"],
            selected,
        )
        screen.target(f"settings:theme:{key}", chip)
        screen.text_center(chip, _PALETTE_LABELS[key], 2, colors["wall"] if selected else colors["text"])
