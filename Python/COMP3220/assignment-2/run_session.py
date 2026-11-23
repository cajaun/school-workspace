"""state and frame steps for one run so the animation logic needs no window"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Sequence

from maze_grid import Maze, Position
from maze_solver import ALGORITHMS, SearchResult
from ui_theme import SOLVERS


Stats = dict[str, int | float]


@dataclass(frozen=True)
class RunScreenState:
    """a snapshot of the run that the screen draws without touching the app"""

    active_mode: str
    algorithm_queue: Sequence[str]
    algorithm_index: int
    selected_solver: str
    preset_name: str
    maze: Maze
    start: Position
    goal: Position
    visited_order: Sequence[Position]
    visit_index: int
    path: Sequence[Position]
    path_index: int
    progress: float
    status_text: str
    expanded_text: str
    route_text: str
    cost_text: str
    paused: bool
    pace_name: str


def compare_winners(results: dict[str, Stats]) -> list[str]:
    """return the solvers with the shortest route and the fewest expansions among those"""
    found = {name: stats for name, stats in results.items() if stats.get("path_length", 0) > 0}
    if not found:
        return []
    shortest = min(stats["path_length"] for stats in found.values())
    contenders = {name: stats for name, stats in found.items() if stats["path_length"] == shortest}
    least_work = min(stats["nodes_expanded"] for stats in contenders.values())
    return [name for name in SOLVERS if name in contenders and contenders[name]["nodes_expanded"] == least_work]


# exploring fills the first 70 percent of the progress bar and tracing fills the rest
_VISIT_SHARE = 70


class RunSession:
    """track the solver queue and how much of the current trace is on screen"""

    def __init__(self) -> None:
        self.mode = "bfs"
        self.queue: list[str] = []
        self.index = 0
        self.maze: list[list[str]] = []
        self.start: Position = (0, 0)
        self.goal: Position = (0, 0)
        self.compare_results: dict[str, SearchResult] = {}
        self.paused = False
        self.reset_trace()

    @property
    def is_compare(self) -> bool:
        return self.mode == "all"

    @property
    def current_name(self) -> str:
        return self.queue[self.index]

    @property
    def has_next(self) -> bool:
        return self.index + 1 < len(self.queue)

    @property
    def is_complete(self) -> bool:
        return self.phase == "complete"

    def begin(self, queue: list[str], mode: str, maze_bundle: tuple[list[list[str]], Position, Position]) -> None:
        """load a fresh maze and queue and forget any earlier compare results"""
        self.mode = mode
        self.queue = queue
        self.index = 0
        self.compare_results = {}
        self.load_maze(maze_bundle)

    def load_maze(self, maze_bundle: tuple[list[list[str]], Position, Position]) -> None:
        self.maze, self.start, self.goal = maze_bundle

    def reset_trace(self) -> None:
        """blank the trace so a new run starts without the previous result"""
        self.path: list[Position] = []
        self.visited_order: list[Position] = []
        self.stats: dict[str, int | float] = {}
        self.visit_index = 0
        self.path_index = 0
        self.progress = 0.0
        self.phase = "idle"
        self.status_text = "mapping the maze"
        self.expanded_text = self.route_text = self.cost_text = "0"

    def solve(self, show_trace: bool) -> None:
        """run the current solver and start the animation from the first frame"""
        self.path, self.visited_order, self.stats = ALGORITHMS[self.current_name](self.maze, self.start, self.goal)
        self.visit_index = 0
        self.path_index = 0
        self.progress = 0
        # with the trail off the animation skips straight to the route
        self.phase = "visited" if show_trace else "path"
        self.paused = False
        self.status_text = "exploring the maze"
        self.expanded_text = self.route_text = self.cost_text = "0"

    def step_visit(self) -> bool:
        """reveal one more expanded cell and report whether any remained"""
        if self.phase != "visited" or self.visit_index >= len(self.visited_order):
            return False
        self.visit_index += 1
        self.expanded_text = str(self.visit_index)
        self.progress = self.visit_index / max(1, len(self.visited_order)) * _VISIT_SHARE
        return True

    def enter_path_phase(self) -> bool:
        """switch from exploring to tracing once the visited cells run out"""
        if self.phase != "visited":
            return False
        self.phase = "path"
        self.status_text = "tracing the route"
        return True

    def step_path(self) -> bool:
        """reveal one more route cell and report whether any remained"""
        if self.phase != "path" or self.path_index >= len(self.path):
            return False
        self.path_index += 1
        self.route_text = str(self.path_index)
        # a route of n cells takes n minus 1 moves
        self.cost_text = str(max(0, self.path_index - 1))
        self.progress = _VISIT_SHARE + self.path_index / max(1, len(self.path)) * (100 - _VISIT_SHARE)
        return True

    def finish(self) -> None:
        """show the final stats and keep compare results for the results screen"""
        self.phase = "complete"
        self.progress = 100
        self.expanded_text = str(self.stats.get("nodes_expanded", 0))
        self.route_text = str(self.stats.get("path_length", 0))
        self.cost_text = str(self.stats.get("path_cost", 0))
        self.status_text = "route found" if self.path else "no route found"
        if self.is_compare:
            self.compare_results[self.current_name] = (list(self.path), list(self.visited_order), dict(self.stats))

    def screen_state(self, selected_solver: str, preset_name: str, pace_name: str) -> RunScreenState:
        return RunScreenState(
            active_mode=self.mode,
            algorithm_queue=self.queue,
            algorithm_index=self.index,
            selected_solver=selected_solver,
            preset_name=preset_name,
            maze=self.maze,
            start=self.start,
            goal=self.goal,
            visited_order=self.visited_order,
            visit_index=self.visit_index,
            path=self.path,
            path_index=self.path_index,
            progress=self.progress,
            status_text=self.status_text,
            expanded_text=self.expanded_text,
            route_text=self.route_text,
            cost_text=self.cost_text,
            paused=self.paused,
            pace_name=pace_name,
        )
