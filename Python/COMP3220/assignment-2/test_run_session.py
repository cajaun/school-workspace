"""tests for the run animation steps and the compare verdict"""

import unittest

from maze_data import BENCHMARK_GOAL, BENCHMARK_MAZE, BENCHMARK_START, copy_maze
from run_session import RunSession, compare_winners


def _play(session, show_trace=True):
    """step one solver to the end the way the app animation loop does"""
    session.solve(show_trace)
    frames = 0
    while session.step_visit() or session.enter_path_phase() or session.step_path():
        frames += 1
    session.finish()
    return frames


class RunSessionTests(unittest.TestCase):
    def setUp(self):
        self.session = RunSession()
        self.bundle = (copy_maze(BENCHMARK_MAZE), BENCHMARK_START, BENCHMARK_GOAL)

    def test_single_run_reveals_every_cell_then_reports_stats(self):
        self.session.begin(["bfs"], "bfs", self.bundle)
        frames = _play(self.session)
        self.assertEqual(frames, 43 + 1 + 15)
        self.assertEqual((self.session.expanded_text, self.session.route_text, self.session.cost_text), ("43", "15", "14"))
        self.assertEqual(self.session.progress, 100)
        self.assertEqual(self.session.compare_results, {})

    def test_trail_off_skips_the_exploring_frames(self):
        self.session.begin(["astar"], "astar", self.bundle)
        self.assertEqual(_play(self.session, show_trace=False), 15)

    def test_compare_mode_keeps_each_result(self):
        self.session.begin(["bfs", "dfs", "astar"], "all", self.bundle)
        while True:
            _play(self.session)
            if not self.session.has_next:
                break
            self.session.index += 1
            self.session.reset_trace()
        stats = {name: result[2] for name, result in self.session.compare_results.items()}
        self.assertEqual([stats[name]["nodes_expanded"] for name in ("bfs", "dfs", "astar")], [43, 15, 15])
        self.assertEqual(compare_winners(stats), ["dfs", "astar"])

    def test_winner_needs_the_shortest_route_first(self):
        stats = {
            "bfs": {"path_length": 15, "nodes_expanded": 43},
            "dfs": {"path_length": 27, "nodes_expanded": 35},
            "astar": {"path_length": 15, "nodes_expanded": 15},
        }
        self.assertEqual(compare_winners(stats), ["astar"])
        self.assertEqual(compare_winners({"bfs": {"path_length": 0, "nodes_expanded": 4}}), [])


if __name__ == "__main__":
    unittest.main()
