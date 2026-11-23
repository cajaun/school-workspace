"""title screen with the maze backdrop and the main menu buttons"""

from __future__ import annotations

from maze_grid import Maze
from pixel_ui import PixelCanvas
from ui_theme import Theme, palette


# the app reads the action keys and the screen reads the labels
MENU_ITEMS = (
    ("menu:start", "START"),
    ("menu:compare", "COMPARE"),
    ("menu:options", "OPTIONS"),
    ("menu:help", "HOW TO PLAY"),
    ("menu:exit", "EXIT"),
)


def draw_menu(screen: PixelCanvas, theme: Theme, menu_index: int, backdrop_maze: Maze) -> None:
    colors = palette(theme)
    screen.fill(colors["background"])
    _draw_backdrop(screen, colors, backdrop_maze)
    screen.text((160, 13), "MAZE LAB", 13, colors["text"], "center", shadow=colors["wall"])
    screen.text((160, 31), "COMP3220 / SEARCH ARCADE", 4, colors["muted"], "center")

    for index, (key, label) in enumerate(MENU_ITEMS):
        y = 52 + index * 25
        screen.button(key, (96, y, 224, y + 18), label, colors["surface_alt"], colors["text"], selected=index == menu_index, font_size=5)
    screen.text((160, 199), "UP / DOWN MOVE   ENTER SELECT", 3, colors["muted"], "center")


def _draw_backdrop(screen: PixelCanvas, colors: dict[str, str], backdrop_maze: Maze) -> None:
    """centre a large generated maze behind the menu as decoration"""
    cell_size = 8
    origin_x = (screen.DESIGN_WIDTH - len(backdrop_maze[0]) * cell_size) // 2
    origin_y = (screen.DESIGN_HEIGHT - len(backdrop_maze) * cell_size) // 2
    for row, maze_line in enumerate(backdrop_maze):
        for col, maze_value in enumerate(maze_line):
            left = origin_x + col * cell_size
            top = origin_y + row * cell_size
            color = colors["accent_soft"] if maze_value == "1" else colors["background"]
            screen.rect((left, top, left + cell_size, top + cell_size), color)
