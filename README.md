*This project has been created as part of the 42 curriculum by joagomes, aimalasi.*

# A-Maze-ing

## Description

A-Maze-ing is a maze generator written in Python 3.10+. It reads a configuration file, generates a maze (perfect, or a playable Pac-Man-like board), writes it to a file using a hexadecimal wall encoding, and displays it in the terminal with an interactive menu. The generation logic is a standalone, reusable package called `mazegen`.

Main features:
- Reproducible generation through a seed
- Two modes: perfect maze (`PERFECT=True`) and default playable board
- A visible "42" pattern made of fully closed cells
- Shortest path from entry to exit (BFS)
- Terminal (ASCII/ANSI) rendering with colours and path toggle
- Graceful error handling: invalid input never produces a traceback

## Instructions

Requirements: Python 3.10 or later.

```bash
python3 -m venv .venv
source .venv/bin/activate
make install        # flake8, mypy, pytest, build
make run            # python3 a_maze_ing.py config.txt
```


Or directly: `python3 a_maze_ing.py config.txt`

| Rule | What it does |
|---|---|
| `make install` | Installs the development dependencies |
| `make run` | Runs the program with `config.txt` |
| `make debug` | Runs the program under `pdb` |
| `make clean` | Removes `__pycache__`, `.mypy_cache`, `.pytest_cache`, `build`, `dist`, `*.egg-info` |
| `make lint` | `flake8 .` and `mypy .` with the flags required by the subject |
| `make lint-strict` | `flake8 .` and `mypy . --strict` |
| `make build` | Builds the `mazegen` package (sdist and wheel in `dist/`) |

Tests: `pytest -q`

`config.txt` is the default (`PERFECT=False`, a playable board);
`config_perfect.txt` has the same size with `PERFECT=True`. A seed can be set
with the optional `SEED` key. The output file can be checked with the
provided analyzer:

    python3 tools/maze_analyzer.py maze.txt                      # perfect or playable?
    python3 tools/maze_analyzer.py maze.txt --max-dead-ends 0    # no-dead-end bonus

### Interactive menu

| Choice | Action |
|---|---|
| 1 | Generate a new maze (new random seed) and write the output file again |
| 2 | Show / hide the shortest path |
| 3 | Rotate the wall colours |
| 4 | Quit |

Errors (bad arguments, invalid config, unwritable output) are printed to stderr as `Error: ...` and the program exits with code 1.

## Configuration file

One `KEY=VALUE` pair per line. Blank lines and lines starting with `#` are ignored. Spaces around keys and values are ignored. The line is split at the first `=`, so values may contain `=`. Unknown keys are ignored. Keys are case-insensitive (`width=20` works).

| Key | Required | Description | Example |
|---|---|---|---|
| `WIDTH` | yes | Number of columns, 1 to 500 | `WIDTH=20` |
| `HEIGHT` | yes | Number of rows, 1 to 500 | `HEIGHT=15` |
| `ENTRY` | yes | Entry cell `x,y` (inside the maze) | `ENTRY=0,0` |
| `EXIT` | yes | Exit cell `x,y` (inside the maze, different from entry) | `EXIT=19,14` |
| `OUTPUT_FILE` | yes | Output file path, not empty | `OUTPUT_FILE=maze.txt` |
| `PERFECT` | yes | `True` or `False` (any capitalisation) | `PERFECT=True` |
| `SEED` | no | Integer seed; without it the maze is random | `SEED=42` |

With `PERFECT=False`, the maze must be large enough to contain at least two loops; very small sizes (e.g. 2x2, 1xN) are rejected with an error. Furthermore, the entry and exit cannot be inside the "42".

The "42" needs at least 9x7 cells; below that it is omitted and a warning is
printed. In `PERFECT=False` mode the generator tries up to 10 times (always from
the same seed, so the result is reproducible) to get a board with at
least two loops; only sizes that cannot hold them, such as 2x2 or 1xN,
are rejected. If the menu option "re-generate" is ever rejected, it
prints the error and keeps the current maze.

Errors reported with a clear message: file missing, a directory, not valid text; line without `=`; empty or duplicated key; missing required key; non-integer or out-of-range values; malformed coordinates; entry equal to exit; invalid `PERFECT`.

The default file is `config.txt` at the root of the repository.

### Output file

One hexadecimal digit per cell, one row per line. Each bit is a closed wall:
bit 0 = North, bit 1 = East, bit 2 = South, bit 3 = West (`1` = closed).
Then an empty line, the entry, the exit and the shortest path (`N`, `E`,
`S`, `W`), each on its own line. Example: `D` = `1101` = only the East wall
is open.

## Maze generation algorithm

### Perfect maze: randomized depth-first search (recursive backtracker)

The maze starts with every wall closed. From cell (0, 0), the generator repeatedly moves to a random unvisited neighbour, removing the wall between the two cells. When it reaches a cell with no unvisited neighbours, it backtracks along its path until it finds one that has some. When it is back at the start with nothing left to visit, every cell is connected.

Because a wall is only removed towards a cell that has never been visited, no loop can form: the result is a perfect maze, with exactly one path between any two cells. The search uses an explicit stack instead of recursion, so large mazes do not hit Python's recursion limit.

The cells of the "42" pattern are marked as visited before the search starts, so the algorithm routes around them and they stay fully closed. If the maze is too small to fit the pattern with a free border around it, the pattern is omitted and a warning is printed on the console.

### Pac-Man mode (`PERFECT=False`): braiding

The generator first builds a perfect maze, then removes its dead ends: for each dead end, it opens one more wall, preferring a neighbour that is also a dead end (fixing two at once). Each opened wall creates a loop. A wall is never opened into the "42" pattern or through the outer border, and any opening that would create a fully open 3x3 area is undone. If the board still has fewer than two loops, the whole process is repeated (up to 10 attempts, all from the same seeded random generator); if none works, generation raises an error.

With the default settings this produces boards with no real dead ends (only the cells enclosed by the "42" shape remain, which are tolerated). This meets the 'no dead-end' bonus; `tools/maze_analyzer.py` reports these boards as perfectly braided.

### Shortest path: breadth-first search

The solution is found with BFS, which explores the maze in rings of increasing distance from the entry, so the first time it reaches the exit it has used a shortest path. The path is returned as a string of `N`, `E`, `S`, `W` letters.

### Why this algorithm

- **Simple and easy to explain**: the whole idea fits in a few lines.
- **Long, winding corridors**: DFS produces mazes that are interesting to solve, with fewer dead ends than other algorithms.
- **Reproducible**: all random choices come from one `random.Random(seed)` instance, so the same seed always gives the same maze.
- **A good base for Pac-Man mode**: braiding a perfect maze gives full control over loops and dead ends.

## Reusable module: `mazegen`

The `mazegen` package (`mazegen/generator.py`) contains the whole generation logic in a single class, `MazeGenerator`, with no dependencies outside the standard library. It does not read config files, print, or write files. The program (`a_maze_ing.py`) only talks to it through one function, `make_maze`.

Build and install:

```bash
python -m build                              # creates dist/
pip install mazegen-1.0.0-py3-none-any.whl   # the wheel is also at the repo root
```

### Basic example

```python
from mazegen import MazeGenerator

maze = MazeGenerator(20, 15)   # 20x15 maze, random each run
maze.generate()
path = maze.solve((0, 0), (19, 14))      # e.g. "ESSEN..."
```

### Custom parameters

```python
maze = MazeGenerator(
  30, 20,    # width, height (in cells)
  perfect=False,    # True: perfect maze, False: Pac-Man board
  seed=42,    # same seed -> same maze; None -> random
)
maze.generate()
```

Calling `generate()` again builds a new maze from scratch; the sequence of mazes is still reproducible from the seed.

### Accessing the structure and a solution

- `maze.grid`: list of rows, accessed as `maze.grid[y][x]`. Each cell is an integer from 0 to 15 where each bit is a closed wall: North = 1, East = 2, South = 4, West = 8 (`from mazegen.generator import N, E, S, W`).
- `maze.pattern`: set of `(x, y)` cells forming the "42" (empty if the maze is too small for it).
- `maze.has_wall(x, y, d)`: `True` if cell `(x, y)` has a wall in direction `d`.
- `maze.solve(start, end)`: shortest path between two cells as a string of `N`, `E`, `S`, `W` letters (`""` if `start == end`).

### Errors

- `generate()` raises `ValueError` if `perfect=False` and the maze is too small to contain at least two loops.
- `solve()` raises `ValueError` if `start` or `end` is outside the maze or inside the "42" pattern.

The configuration parser, the writer and the renderer are reusable too but
are not part of the package.

## Project structure

    a_maze_ing.py        main program (menu, wiring)
    config.txt           default configuration (PERFECT=False)
    config_perfect.txt   same size, PERFECT=True
    Makefile  README.md  LICENSE.md  pyproject.toml
    mazegen-1.0.0-py3-none-any.whl   the reusable package
    mazegen/             reusable maze generator (MazeGenerator)
    app/                 config parser, terminal renderer, output writer
    tests/               pytest tests
    tools/               maze_analyzer.py (provided by the subject)

## Technical choices

- The configuration is read in two stages: syntax (`read_pairs`) and
  semantics (`build_config`), so each can be tested on its own.
- `Config` is a frozen dataclass: once validated it cannot change.
- `ConfigError` and `OutputError` let the program tell user mistakes from bugs.
- The size limit (500) avoids absurd sizes freezing the machine.
- `SEED` is an optional key because the subject requires reproducibility but
  does not list it as mandatory.
- The seed from the config applies to the first maze; "regenerate" uses a new
  random seed, otherwise it would always return the same maze.
- The output file is rewritten at each regeneration so it always matches the
  maze on screen.
- The program depends on a `Maze` protocol, so the generator can be replaced
  (or faked in tests) without touching the menu.

## Team and project management

**Roles**
- joagomes: repository and Git workflow, configuration parser, output
  writer, terminal renderer, interactive menu, Makefile, packaging, license,
  tests.
- aimalasi: maze engine (`MazeGenerator`): generation, BFS solver, "42"
  pattern, non-perfect mode.

**Planning and how it evolved**
- Initial plan: parser, writer and renderer on one side and the engine on the
  other, built in parallel against an agreed contract (coordinates `(x, y)`,
  `grid[y][x]`, bit layout); a first gate around 14 October with the perfect
  maze validated; submission around 21 October.
- The perfect maze, the BFS solver and the "42" pattern landed between 14 and
  16 October, the non-perfect mode right after. The program was connected to
  the real engine on 18-20 October, which exposed a bug (the `PERFECT` flag
  never reached the generator). Rules for small mazes, packaging and the
  folder restructure followed.
- Submission moved to the week of 26 October, to leave room for review and
  for a retry if an evaluation fails.

**What worked well**
- Agreeing on a contract early, so both parts could be built in parallel.
- Using `tools/maze_analyzer.py` as an independent check: sweeps over many
  seeds and sizes found the small-maze cases.
- Tests next to each module, and Pull Requests with review for most of the
  work.

**What could be improved**
- Some work went straight to `main` without a Pull Request, and a few Pull
  Requests were merged without waiting for the review.
- The program was connected to the real engine late; a thin stub of it
  earlier would have exposed the `PERFECT` bug sooner.
- Lint was left for the end in some modules, and scripts named `test_*.py`
  broke pytest until they were turned into real tests.

**Tools**: Python 3.10+, flake8, mypy, pytest, setuptools/build, Git and
GitHub, GNU Make, VS Code (WSL), `tools/maze_analyzer.py` (provided by the
subject), Claude (see below).

## Resources

- Maze generation algorithms: https://en.wikipedia.org/wiki/Maze_generation_algorithm
- Spanning trees: https://en.wikipedia.org/wiki/Spanning_tree
- Python documentation: https://docs.python.org/3/
- pytest: https://docs.pytest.org/
- mypy: https://mypy.readthedocs.io/
- flake8: https://flake8.pycqa.org/
- Python Packaging User Guide: https://packaging.python.org/
- MIT license: https://choosealicense.com/licenses/mit/

### How AI was used

AI was used as a tutor and reviewer, mainly for the program side
(joagomes):

- Planning: work split, Git workflow, schedule, checklist for the evaluation.
- Explanations: bit masks, DFS and BFS, context managers, pytest fixtures and
  parametrize, packaging.
- Code: it proposed skeletons with gaps that I filled (config parser,
  renderer, main program); some parts were drafted by it and then typed,
  adapted and tested by me (the `build_config` helpers, `write_output`, the
  `Makefile`, `pyproject.toml`, `LICENSE.md`, the `_Engine` adapter).
- Tests: it proposed test cases; I ran them and checked that the important
  ones fail without the fix (for example the `PERFECT` flag bug).
- Debugging: reading failing tests and `flake8` / `mypy` output, and the
  sweeps over seeds and sizes with the analyzer.
- Documentation: drafts of Pull Request descriptions and of this README.

For the engine (aimalasi), AI was used as a tutor and step-by-step guide:

- Planning: the order of work for the engine (grid and walls, then DFS generation, BFS solving, the "42" pattern, braiding, edge cases, lint and tests) and a checklist of what remained before the evaluation. 
- Explanations: packages, the grid as a list of rows and why it is accessed as `grid[y][x]`, wall bitmasks, chained comparisons, DFS with an explicit stack versus recursion, BFS with a queue, braiding, the 3x3 open-area check, and counting loops (passages - (cells - 1)).
- Code: AI provided skeletons and/or code for each step which I filled or typed in, tested and debugged until it worked. I asked for line-by-line explanations of the parts I did not understand.
- Tests: small scripts to check each step by hand (passage count, same seed gives the same maze, known paths etc.), then extra pytest cases for dead ends, `solve()` and the error cases. Every step was also checked with `maze_analyzer.py`.
- Debugging: reading tracebacks and analyzer reports to find my own mistakes and fixing `flake8` / `mypy` warnings.
- Documentation: Drafts of the README sections on the algorithm and the reusable module, which I reviewed and edited.

Everything generated was reviewed, run, and is explained by the team member who owns that part.
