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

Tests: `pytest -q`

### Interactive menu

| Choice | Action |
|---|---|
| 1 | Generate a new maze (new random seed) and write the output file again |
| 2 | Show / hide the shortest path |
| 3 | Rotate the wall colours |
| 4 | Quit |

Errors (bad arguments, invalid config, unwritable output) are printed to stderr as `Error: ...` and the program exits with code 1.

## Configuration file

One `KEY=VALUE` pair per line. Blank lines and lines starting with `#` are ignored. Spaces around keys and values are ignored. The line is split at the first `=`, so values may contain `=`. Unknown keys are ignored.

| Key | Required | Description | Example |
|---|---|---|---|
| `WIDTH` | yes | Number of columns, 1 to 500 | `WIDTH=20` |
| `HEIGHT` | yes | Number of rows, 1 to 500 | `HEIGHT=15` |
| `ENTRY` | yes | Entry cell `x,y` (inside the maze) | `ENTRY=0,0` |
| `EXIT` | yes | Exit cell `x,y` (inside the maze, different from entry) | `EXIT=19,14` |
| `OUTPUT_FILE` | yes | Output file path, not empty | `OUTPUT_FILE=maze.txt` |
| `PERFECT` | yes | `True` or `False` (any capitalisation) | `PERFECT=True` |
| `SEED` | no | Integer seed; without it the maze is random | `SEED=42` |

Errors reported with a clear message: file missing, a directory, not valid text; line without `=`; empty or duplicated key; missing required key; non-integer or out-of-range values; malformed coordinates; entry equal to exit; invalid `PERFECT`.

The default file is `config.txt` at the root of the repository.

### Output file

One hexadecimal digit per cell, one row per line. Each bit is a closed wall:
bit 0 = North, bit 1 = East, bit 2 = South, bit 3 = West (`1` = closed).
Then an empty line, the entry, the exit and the shortest path (`N`, `E`,
`S`, `W`), each on its own line. Example: `D` = `1101` = only the East wall
is open.

## Maze generation algorithm

TODO (aimalasi): algorithm used for the perfect maze, how the "42" pattern
is carved, and how the non-perfect (Pac-Man) mode is built from it.

### Why this algorithm

TODO (aimalasi): reasons for the choice and the alternatives considered.

The shortest path is computed with a breadth-first search (BFS), which
explores the maze level by level and therefore finds the shortest path first.

## Reusable code

The `mazegen` package (`mazegen/generator.py`) contains the whole generation
logic in a single class, `MazeGenerator`, with no dependencies outside the
standard library. The program (`a_maze_ing.py`) only talks to it through one
function, `make_maze`.

Build and install:

```bash
python -m build                              # creates dist/
pip install mazegen-1.0.0-py3-none-any.whl   # the wheel is also at the repo root
```

Basic example (TODO: update when the final constructor is merged):

```python
from mazegen import MazeGenerator

maze = MazeGenerator(20, 15, seed=42)   # custom size and seed
maze.generate()
maze.grid                                # list of rows, bits as described above
path = maze.solve((0, 0), (19, 14))      # e.g. "ESSEN..."
```

TODO: document `entry`, `exit_`, `perfect` and `pattern_cells` once the API
is final, and what happens when `generate()` is called twice.

The configuration parser, the writer and the renderer are reusable too but
are not part of the package.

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
  writer, terminal renderer, interactive menu, Makefile, packaging, license.
- aimalasi: maze engine (`MazeGenerator`): generation, BFS solver, "42"
  pattern, non-perfect mode.

**Planning and how it evolved**
- Initial plan: parser/writer/renderer and engine in parallel, integration
  and validation with `maze_analyzer.py`, submission around 21 October.
- TODO: how it actually evolved until the end.

**What worked well**
- Tests written alongside each module.
- Agreeing early on a contract (coordinates `(x, y)`, `grid[y][x]`, bit
  layout) so the parts could be built in parallel.
- Pull Requests with review for part of the work.

**What could be improved**
- Some commits went directly to `main` without review.
- Lint was not run before every commit, so errors accumulated.
- TODO: final retrospective.

**Tools**: Python 3.12, flake8, mypy, pytest, setuptools/build, Git and
GitHub, GNU Make, VS Code (WSL), the provided `maze_analyzer.py`.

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

TODO: review this list and keep only what is true.

- Claude was used to plan the work split, the Git workflow and the schedule.
- It explained concepts (bit masks, BFS/DFS, context managers, pytest
  fixtures and parametrize, packaging).
- It proposed code skeletons with gaps that I filled, for the config parser,
  the renderer and the main program; some helper functions and files
  (`build_config` helpers, `write_output`, `Makefile`, `pyproject.toml`,
  `LICENSE.md`) were drafted by it, then typed, adapted and tested by me.
- It helped read failing tests, `flake8` and `mypy` output.
- It drafted Pull Request descriptions and this README structure.
- TODO (aimalasi): how AI was used for the engine.

Everything generated was reviewed, run, and is explained by the team member
who owns that part.