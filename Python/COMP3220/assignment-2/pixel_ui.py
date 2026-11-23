"""pixel canvas that draws in design units and turns clicks into action keys"""

from __future__ import annotations

import tkinter as tk
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Sequence

try:
    from PIL import Image, ImageDraw, ImageFont, ImageTk
except ImportError:
    Image = ImageDraw = ImageFont = ImageTk = None


FONT_PATH = Path(__file__).resolve().parent / "assets" / "PressStart2P.ttf"

Bounds = tuple[int, int, int, int]


@dataclass
class PixelTarget:
    """a clickable area in surface pixels and the action it sends"""

    key: str
    bounds: Bounds


class PixelCanvas(tk.Frame):
    """draw each screen onto one image and show it scaled in the window"""

    WIDTH = 1280
    HEIGHT = 840
    # screens lay out in a 320 by 210 grid that scales up by four
    DESIGN_SCALE = 4
    DESIGN_WIDTH = WIDTH // DESIGN_SCALE
    DESIGN_HEIGHT = HEIGHT // DESIGN_SCALE

    def __init__(
        self,
        parent: tk.Widget,
        background: str,
        on_action: Callable[[str], None],
        palette: dict[str, str] | None = None,
    ) -> None:
        if Image is None:
            raise RuntimeError("Pillow is required for the pixel interface")
        super().__init__(parent, bg=background)
        self.canvas = tk.Canvas(self, width=self.WIDTH, height=self.HEIGHT, bg=background, bd=0, highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)
        self.on_action = on_action
        self.palette = palette or {}
        self.drawer: Callable[[PixelCanvas], None] | None = None
        self.surface = None
        self.draw = None
        self.image = None
        self.targets: list[PixelTarget] = []
        self.hovered_key: str | None = None
        self._display_scale = 1.0
        self._display_origin = (0.0, 0.0)
        self._font_cache: dict[int, object] = {}
        self.canvas.bind("<Configure>", self._on_resize)
        self.canvas.bind("<Motion>", self._on_motion)
        self.canvas.bind("<Leave>", self._on_leave)
        self.canvas.bind("<Button-1>", self._on_click)

    def render(self, drawer: Callable[["PixelCanvas"], None] | None = None) -> None:
        """redraw the whole surface so targets and hover state stay in sync"""
        if drawer is not None:
            self.drawer = drawer
        if self.drawer is None:
            return
        self.surface = Image.new("RGB", (self.WIDTH, self.HEIGHT), "#000000")
        self.draw = ImageDraw.Draw(self.surface)
        self.targets = []
        self.drawer(self)
        self._present()

    def fill(self, color: str) -> None:
        self.draw.rectangle((0, 0, self.WIDTH, self.HEIGHT), fill=color)

    def rect(self, bounds: Bounds, fill: str, outline: str | None = None, width: int = 1) -> None:
        self.draw.rectangle(self._scale_bounds(bounds), fill=fill, outline=outline, width=max(1, width * self.DESIGN_SCALE))

    def line(self, points: Sequence[tuple[int, int]], fill: str, width: int = 1) -> None:
        self.draw.line(self._scale_points(points), fill=fill, width=max(1, width * self.DESIGN_SCALE))

    def panel(self, bounds: Bounds, fill: str, border: str, selected: bool = False, shadow: str | None = None) -> None:
        """draw a box with an optional drop shadow and a thicker frame for the selection"""
        x1, y1, x2, y2 = bounds
        if shadow is not None:
            self.rect((x1 + 2, y1 + 2, x2 + 2, y2 + 2), shadow)
        self.rect(bounds, fill, border, 1)
        if selected:
            self.rect((x1 - 1, y1 - 1, x2 + 1, y2 + 1), fill, border, 2)

    def button(
        self,
        key: str,
        bounds: Bounds,
        label: str,
        normal: str,
        foreground: str,
        selected: bool = False,
        compact: bool = False,
        font_size: int | None = None,
    ) -> None:
        """draw a labelled panel and register it as a click target"""
        # hover and keyboard selection share one highlighted style
        active = selected or self.hovered_key == key
        fill = self._color("button_active", normal) if active else normal
        border = self._color("gold", foreground) if active else self._color("border", foreground)
        self.panel(bounds, fill, border, active, self._color("shadow", "#000000"))
        size = font_size or (4 if compact else 5)
        label_color = self._color("dark_text", foreground) if active else foreground
        self.text_center(bounds, label, size, label_color, shadow=None)
        self.target(key, bounds)

    def target(self, key: str, bounds: Bounds) -> None:
        self.targets.append(PixelTarget(key, self._scale_bounds(bounds)))

    def text(
        self,
        position: tuple[int, int],
        value: str,
        size: int,
        color: str,
        align: str = "left",
        max_width: int | None = None,
        shadow: str | None = None,
        spacing: int = 1,
    ) -> None:
        """draw wrapped text anchored left or centre or right of the position"""
        scaled_max_width = max_width * self.DESIGN_SCALE if max_width is not None else None
        lines = self._wrap(value, size, scaled_max_width)
        line_height = max(1, self._line_height(size))
        x = position[0] * self.DESIGN_SCALE
        y = position[1] * self.DESIGN_SCALE
        for index, line in enumerate(lines):
            bbox = self.draw.textbbox((0, 0), line, font=self._font(size))
            line_width = bbox[2] - bbox[0]
            draw_x = x if align == "left" else x - line_width / 2 if align == "center" else x - line_width
            draw_y = y + index * (line_height + spacing * self.DESIGN_SCALE)
            if shadow is not None:
                self.draw.text((draw_x + 1, draw_y + 1), line, font=self._font(size), fill=shadow)
            self.draw.text((draw_x, draw_y), line, font=self._font(size), fill=color)

    def text_center(self, bounds: Bounds, value: str, size: int, color: str, shadow: str | None = None) -> None:
        """centre one line of text inside a box"""
        x1, y1, x2, y2 = bounds
        line_height = self._line_height(size) / self.DESIGN_SCALE
        self.text(((x1 + x2) // 2, int((y1 + y2 - line_height) / 2)), value, size, color, "center", shadow=shadow)

    def _color(self, role: str, fallback: str) -> str:
        return self.palette.get(role, fallback)

    def _font(self, size: int):
        if size not in self._font_cache:
            self._font_cache[size] = ImageFont.truetype(str(FONT_PATH), max(1, size * self.DESIGN_SCALE))
        return self._font_cache[size]

    def _line_height(self, size: int) -> int:
        top, bottom = self._font(size).getbbox("Ag")[1], self._font(size).getbbox("Ag")[3]
        return bottom - top

    def _wrap(self, value: str, size: int, max_width: int | None) -> list[str]:
        """break text into lines that fit the width word by word"""
        if max_width is None:
            return value.splitlines() or [""]
        lines: list[str] = []
        for paragraph in value.splitlines() or [""]:
            current = ""
            for word in paragraph.split():
                candidate = word if not current else f"{current} {word}"
                if current and self.draw.textlength(candidate, font=self._font(size)) > max_width:
                    lines.append(current)
                    current = word
                else:
                    current = candidate
            lines.append(current)
        return lines or [""]

    def _scale_bounds(self, bounds: Bounds) -> Bounds:
        return tuple(value * self.DESIGN_SCALE for value in bounds)

    def _scale_points(self, points: Sequence[tuple[int, int]]) -> list[tuple[int, int]]:
        return [(x * self.DESIGN_SCALE, y * self.DESIGN_SCALE) for x, y in points]

    def _on_resize(self, _event: tk.Event) -> None:
        if self.surface is not None:
            self._present()

    def _on_motion(self, event: tk.Event) -> None:
        # skip the redraw unless the pointer reaches a new target
        point = self._to_surface(event.x, event.y)
        hovered = next((target.key for target in self.targets if self._contains(target.bounds, point)), None)
        if hovered != self.hovered_key:
            self.hovered_key = hovered
            self.render()

    def _on_leave(self, _event: tk.Event) -> None:
        if self.hovered_key is not None:
            self.hovered_key = None
            self.render()

    def _on_click(self, event: tk.Event) -> None:
        point = self._to_surface(event.x, event.y)
        for target in self.targets:
            if self._contains(target.bounds, point):
                self.on_action(target.key)
                return

    def _to_surface(self, x: int, y: int) -> tuple[int, int]:
        """undo the window scaling so clicks land on surface pixels"""
        origin_x, origin_y = self._display_origin
        if self._display_scale <= 0:
            return 0, 0
        return int((x - origin_x) / self._display_scale), int((y - origin_y) / self._display_scale)

    @staticmethod
    def _contains(bounds: Bounds, point: tuple[int, int]) -> bool:
        x1, y1, x2, y2 = bounds
        return x1 <= point[0] <= x2 and y1 <= point[1] <= y2

    def _present(self) -> None:
        """fit the surface inside the window and keep its aspect ratio"""
        if self.surface is None:
            return
        width = max(1, self.canvas.winfo_width())
        height = max(1, self.canvas.winfo_height())
        # tk reports a 1 by 1 canvas before the window first appears
        if width <= 1 or height <= 1:
            width, height = self.WIDTH, self.HEIGHT
        scale = min(width / self.WIDTH, height / self.HEIGHT)
        scaled_size = (max(1, int(self.WIDTH * scale)), max(1, int(self.HEIGHT * scale)))
        scaled = self.surface if scaled_size == self.surface.size else self.surface.resize(scaled_size, Image.Resampling.LANCZOS)
        self.image = ImageTk.PhotoImage(scaled)
        self.canvas.delete("all")
        origin_x = (width - scaled_size[0]) // 2
        origin_y = (height - scaled_size[1]) // 2
        self._display_scale = scale
        self._display_origin = (origin_x, origin_y)
        self.canvas.create_image(origin_x, origin_y, image=self.image, anchor="nw")
