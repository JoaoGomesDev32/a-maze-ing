"""Programa principal do A-Maze-ing"""


from mazegen import MazeGenerator
import random
import sys
from typing import Protocol

from app.config_parser import Config, ConfigError, load_config
from app.display import WALL_COLORS, build_canvas, render
from app.output_writer import OutputError, write_output


MENU = (
    "\n=== A-Maze-ing ===\n"
    "1. Re-generate a new maze\n"
    "2. Show / Hide the shortest path\n"
    "3. Rotate the wall colours\n"
    "4. Quit"
)


class Maze(Protocol):
    """O que a app precisa de um gerador."""

    @property
    def grid(self) -> list[list[int]]: ...

    @property
    def pattern(self) -> set[tuple[int, int]]: ...

    def solve(self) -> str: ...


class _Engine:
    """Adapta o MazeGenerator ao Protocol Maze."""

    def __init__(self, config: Config, seed: int | None) -> None:
        self._gen = MazeGenerator(config.width, config.height,
                                  perfect=config.perfect, seed=seed)
        self._entry = config.entry
        self._exit = config.exit_
        self._gen.generate()

    @property
    def grid(self) -> list[list[int]]:
        return self._gen.grid

    @property
    def pattern(self) -> set[tuple[int, int]]:
        return self._gen.pattern

    def solve(self) -> str:
        return self._gen.solve(self._entry, self._exit)


def make_maze(config: Config, seed: int | None) -> Maze:
    """ÚNICO ponto que conhece a classe do engine."""
    return _Engine(config, seed)


def build_maze(config: Config, seed: int | None) -> tuple[Maze, str]:
    """Gera o labirinto, resolve e grava o arquivo de saída."""
    maze = make_maze(config, seed)
    solution = maze.solve()
    write_output(config.output_file, maze.grid, config.entry,
                 config.exit_, solution)
    return maze, solution


def run(config: Config) -> None:
    """Gera, grava o arquivo, desenha e roda o menu"""
    maze, solution = build_maze(config, config.seed)
    if not maze.pattern:
        print("Warning: maze too small, '42' pattern omitted.",
              file=sys.stderr)
    color, show_path = 0, False
    while True:
        canvas = build_canvas(maze.grid, config.entry, config.exit_,
                              solution, show_path, maze.pattern)
        print(render(canvas, WALL_COLORS[color]))
        print(MENU)
        try:
            choice = input("Choice? (1-4): ").strip()
        except EOFError:
            break
        if choice == "1":
            try:
                maze, solution = build_maze(config, random.randrange(2**32))
            except ValueError as error:
                print(f"Error: {error}", file=sys.stderr)
        elif choice == "2":
            show_path = not show_path
        elif choice == "3":
            color = (color + 1) % len(WALL_COLORS)
        elif choice == "4":
            break
        else:
            print("Invalid choice, enter 1, 2, 3 or 4.")


def main(argv: list[str]) -> int:
    """Valida os argumentos e converte erros em mensagens claras"""
    if len(argv) != 2:
        print("Usage: python3 a_maze_ing.py config.txt", file=sys.stderr)
        return 1
    try:
        run(load_config(argv[1]))
    except (ConfigError, OutputError, ValueError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print()
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
