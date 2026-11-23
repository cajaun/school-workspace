# Maze Lab

Name: Cajaun Campbell (620169526)

Maze Lab solves grid mazes with breadth-first search, depth-first search and A* search. You watch each search explore the maze cell by cell, then trace its route in yellow. The side panel counts the nodes it expanded, the route length and the moves.

## Requirements

- Python 3.10 or newer with Tkinter
- Pillow, which you install with `python3 -m pip install -r requirements.txt`

## Run

```bash
python3 main.py
```

## Controls

- `up` and `down` move through the menus and the solver list
- `enter` confirms a choice, and in Compare it moves to the next solver and then the results
- `space` pauses or resumes a run
- `escape` goes back one screen
- the mouse clicks any button

To switch algorithms, pick BFS, DFS or A* on the Select Mode screen. After a run, press `change solver` to pick another one. `compare all` runs the three searches on the same maze and ends on a results screen.

## Creative enhancements

- a maze generator that carves practice mazes with recursive backtracking
- a Compare mode that ends on a side-by-side results screen with a nodes-expanded chart
- pace control (slow, steady, turbo) and three colour palettes
- a pixel-art Tkinter interface with menus and live search statistics

## Benchmark results

| Algorithm | Path length (cells) | Nodes expanded | Path cost (moves) |
|-----------|---------------------|----------------|-------------------|
| BFS       | 15                  | 43             | 14                |
| DFS       | 15                  | 15             | 14                |
| A*        | 15                  | 15             | 14                |

## Tests

```bash
python3 -m unittest -v
```

The 14 tests cover the solvers, the maze generator and the run animation steps. They open no window.

## Solver interface

```python
path, visited_order, stats = bfs(maze, start, goal)
```

`dfs` and `astar` take the same arguments. `stats` holds `nodes_expanded`, `path_length` in cells and `path_cost` in moves. A maze uses `1` for walls, `0` for open cells, and `S` and `G` for the endpoints.

## Files

| File | Job |
|------|-----|
| `maze_solver.py` | BFS, DFS and A* |
| `maze_grid.py` | wall and neighbour rules that the solvers, generator and screens share |
| `maze_data.py` | the assignment maze |
| `maze_generator.py` | practice mazes |
| `run_session.py` | run state and animation steps with no window code |
| `main.py`, `app.py` | Maze Lab window, navigation and input |
| `screens/` | one file per screen |
| `pixel_ui.py` | pixel canvas, text and buttons |
| `ui_theme.py` | palettes, paces and maze presets |
| `test_*.py` | unit tests |
| `demo.mp4`, `report.pdf` | demo recording and report |

If the window fails to open, run `python3 -m tkinter` to check that Python can reach Tkinter.

## AI use

I used Claude, an AI assistant, to record `demo.mp4` and generate the contents of this `README.txt`.
