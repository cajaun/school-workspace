"""window and navigation for maze lab with the run logic kept in run_session"""

from __future__ import annotations

import tkinter as tk
from tkinter import messagebox
from typing import Callable

from maze_generator import create_maze, generate_maze
from pixel_ui import PixelCanvas
from run_session import RunSession
from screens.how_to_play import draw_help
from screens.menu import MENU_ITEMS, draw_menu
from screens.results import draw_compare_results
from screens.run import draw_run
from screens.settings import draw_settings
from screens.solver_select import draw_solver_select
from ui_theme import PACE_OPTIONS, SOLVERS, THEMES, Theme, palette


# the solver waits one short beat so the empty run screen shows first
_SOLVE_DELAY_MS = 100


class MazeApp:
    """own the window and route clicks and keys to the right screen"""

    def __init__(self) -> None:
        self.root = tk.Tk()
        self.root.title("Maze Lab | COMP3220")
        self.root.geometry(f"{PixelCanvas.WIDTH}x{PixelCanvas.HEIGHT}")
        self.root.minsize(PixelCanvas.WIDTH, PixelCanvas.HEIGHT)
        self.root.resizable(False, False)
        self.root.protocol("WM_DELETE_WINDOW", self.root.destroy)
        for sequence, handler in (
            ("<Escape>", self._on_escape),
            ("<space>", self._on_space),
            ("<Up>", lambda _event: self._move_selection(-1)),
            ("<Down>", lambda _event: self._move_selection(1)),
            ("<Return>", self._on_enter),
        ):
            self.root.bind(sequence, handler)

        self.theme_key = "canopy"
        self.theme: Theme = THEMES[self.theme_key]
        self.preset_name = "benchmark"
        self.pace_name = "steady"
        self.show_trace = True
        self.view = "menu"
        self.pixel_view: PixelCanvas | None = None
        self.menu_index = 0
        self.selected_solver = SOLVERS[0]
        self.session = RunSession()
        self.animation_id: str | None = None
        self.solve_id: str | None = None
        # a fixed seed draws the same menu backdrop on each launch
        self.backdrop_maze = generate_maze(25, 39, seed=3220)[0]

        self._actions: dict[str, Callable[[], None]] = {
            "menu:start": self.show_solver_select,
            "menu:compare": self._start_comparison,
            "menu:options": self.show_settings,
            "menu:help": self.show_help,
            "menu:exit": self.root.destroy,
            "select:start": lambda: self._start_single(self.selected_solver),
            "select:compare": self._start_comparison,
            "select:settings": self.show_settings,
            "settings:trace": self._toggle_trace,
            "run:menu": self.show_menu,
            "run:select": self.show_solver_select,
            "run:results": self.show_results,
            "run:pause": self._toggle_pause,
            "run:next": self._next_solver,
            "run:restart": self._show_run,
            "run:new": self._new_maze,
            "results:again": self._start_comparison,
        }
        # these keys end in the chosen value so one handler covers each group
        self._choice_actions: tuple[tuple[str, Callable[[str], None]], ...] = (
            ("select:solver:", self._choose_solver),
            ("settings:preset:", self._choose_preset),
            ("settings:pace:", self._choose_pace),
            ("settings:theme:", self._choose_theme),
        )

        self.show_menu()

    def run(self) -> None:
        self.root.mainloop()

    def show_menu(self) -> None:
        self.menu_index = 0
        self._show_view("menu", lambda screen: draw_menu(screen, self.theme, self.menu_index, self.backdrop_maze))

    def show_solver_select(self) -> None:
        self._show_view(
            "solver_select",
            lambda screen: draw_solver_select(
                screen, self.theme, self.selected_solver, self.session.maze, self.session.start, self.session.goal
            ),
        )

    def show_settings(self) -> None:
        self._show_view(
            "settings",
            lambda screen: draw_settings(screen, self.theme, self.preset_name, self.pace_name, self.theme_key, self.show_trace),
        )

    def show_help(self) -> None:
        self._show_view("help", lambda screen: draw_help(screen, self.theme))

    def show_results(self) -> None:
        session = self.session
        self._show_view(
            "results",
            lambda screen: draw_compare_results(
                screen, self.theme, self.preset_name, session.maze, session.start, session.goal, session.compare_results
            ),
        )

    def _show_view(self, view: str, drawer: Callable[[PixelCanvas], None]) -> None:
        """swap in a fresh canvas for the new screen and stop any running animation"""
        self._cancel_animation()
        if self.pixel_view is not None:
            self.pixel_view.destroy()
        self.view = view
        self.root.configure(bg=self.theme.background)
        self.pixel_view = PixelCanvas(self.root, self.theme.background, self._handle_action, palette(self.theme))
        self.pixel_view.pack(fill="both", expand=True)
        self.pixel_view.render(drawer)

    def _render(self) -> None:
        if self.pixel_view is not None:
            self.pixel_view.render()

    def _handle_action(self, key: str) -> None:
        """look up the clicked key and fall back to the prefix groups"""
        if key == "back" or key.endswith(":back"):
            self.show_menu()
            return
        if key in self._actions:
            self._actions[key]()
            return
        for prefix, handler in self._choice_actions:
            if key.startswith(prefix):
                handler(key.rsplit(":", 1)[-1])
                return

    def _choose_solver(self, name: str) -> None:
        self.selected_solver = name
        self._render()

    def _choose_preset(self, name: str) -> None:
        self.preset_name = name
        self._render()

    def _choose_pace(self, name: str) -> None:
        self.pace_name = name
        self._render()

    def _choose_theme(self, name: str) -> None:
        # a new palette needs a fresh canvas so the window background matches
        self.theme_key = name
        self.theme = THEMES[name]
        self.show_settings()

    def _toggle_trace(self) -> None:
        self.show_trace = not self.show_trace
        self._render()

    def _start_single(self, name: str) -> None:
        self._begin_run([name], name)

    def _start_comparison(self) -> None:
        self._begin_run(list(SOLVERS), "all")

    def _begin_run(self, queue: list[str], mode: str) -> None:
        self.session.begin(queue, mode, create_maze(self.preset_name))
        self._show_run()

    def _new_maze(self) -> None:
        self.session.load_maze(create_maze(self.preset_name))
        self._show_run()

    def _next_solver(self) -> None:
        if not self.session.has_next:
            return
        self.session.index += 1
        self._show_run()

    def _show_run(self) -> None:
        """draw the empty run screen and then solve after a short beat"""
        self.session.reset_trace()
        session = self.session
        self._show_view(
            "run", lambda screen: draw_run(screen, self.theme, session.screen_state(self.selected_solver, self.preset_name, self.pace_name))
        )
        self.solve_id = self.root.after(_SOLVE_DELAY_MS, self._solve_current)

    def _solve_current(self) -> None:
        self.solve_id = None
        if self.view != "run":
            return
        self.session.solve(self.show_trace)
        self._render()
        self._animate_next()

    def _animate_next(self) -> None:
        """reveal one frame then schedule the next until the route reaches the goal"""
        if self.view != "run" or self.session.paused:
            return
        if self.session.step_visit():
            self._render()
            self._schedule_frame()
            return
        if self.session.enter_path_phase():
            self._render()
        if self.session.step_path():
            self._render()
            self._schedule_frame()
            return
        self.session.finish()
        self._render()

    def _schedule_frame(self) -> None:
        self.animation_id = self.root.after(PACE_OPTIONS[self.pace_name]["delay"], self._animate_next)

    def _toggle_pause(self) -> None:
        if self.session.is_complete:
            return
        self.session.paused = not self.session.paused
        self._render()
        if not self.session.paused:
            self._animate_next()

    def _cancel_animation(self) -> None:
        """drop pending frames and any queued solve so two runs cannot overlap"""
        for pending in (self.animation_id, self.solve_id):
            if pending is not None:
                self.root.after_cancel(pending)
        self.animation_id = self.solve_id = None
        self.session.paused = False

    def _on_escape(self, _event: tk.Event) -> None:
        # a single run steps back to the strategy list and other screens go home
        if self.view == "run" and not self.session.is_compare:
            self.show_solver_select()
        elif self.view != "menu":
            self.show_menu()

    def _on_space(self, _event: tk.Event) -> None:
        if self.view == "run":
            self._toggle_pause()

    def _move_selection(self, step: int) -> None:
        """wrap the highlight around the menu or the solver list"""
        if self.view == "menu":
            self.menu_index = (self.menu_index + step) % len(MENU_ITEMS)
        elif self.view == "solver_select":
            self.selected_solver = SOLVERS[(SOLVERS.index(self.selected_solver) + step) % len(SOLVERS)]
        else:
            return
        self._render()

    def _on_enter(self, _event: tk.Event) -> None:
        if self.view == "menu":
            self._handle_action(MENU_ITEMS[self.menu_index][0])
        elif self.view == "solver_select":
            self._start_single(self.selected_solver)
        elif self.view == "run" and self.session.is_compare and self.session.is_complete:
            # enter walks compare mode forward to the next solver and then the results
            if self.session.has_next:
                self._next_solver()
            else:
                self.show_results()


def launch() -> None:
    try:
        MazeApp().run()
    except tk.TclError as error:
        messagebox.showerror("Maze Lab", f"the desktop window could not open:\n{error}")
