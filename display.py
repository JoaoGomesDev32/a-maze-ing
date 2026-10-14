"""Renderizacao ASCII do labirinto."""


Grid = list[list[int]]
Point = tuple[int, int]

E, S = 2, 4
STEP: dict[str, Point] = {"N": (0, -1), "E": (1, 0), "S": (0, 1), "W": (-1, 0)}
RESET = "\033[0m"
WALL_COLORS = ("\033[97m", "\033[93m", "\033[92m", "\033[96m", "\033[95m")


def build_canvas(
    grid: Grid,
    entry: Point,
    exit_: Point,
    solution: str,
    show_path: bool,
    pattern: set[Point],
) -> list[str]:
    """Desenha o labirinto em caracteres: # parede, espaço vazio,
    . caminho, S entrada, X saída, 4 célula do padrão 42."""
    height, width = len(grid), len(grid[0])
    canvas = [["#"] * (2 * width + 1) for _ in range(2 * height + 1)]
    for y in range(height):
        for x in range(width):
            cx, cy = 2 * x + 1, 2 * y + 1
            if (x, y) in pattern:
                canvas[cy][cx] = "4"
                if (x + 1, y) in pattern:
                    canvas[cy][cx + 1] = "4"
                if (x, y + 1) in pattern:
                    canvas[cy + 1][cx] = "4"
                continue
            canvas[cy][cx] = " "
            if not (grid[y][x] & E):
                canvas[cy][cx + 1] = " "
            if not (grid[y][x] & S):
                canvas[cy + 1][cx] = " "
    if show_path:
        x, y = entry
        canvas[2 * y + 1][2 * x + 1] = "."
        for letter in solution:
            dx, dy = STEP[letter]
            canvas[2 * y + 1 + dy][2 * x + 1 + dx] = "."
            x, y = x + dx, y + dy
            canvas[2 * y + 1][2 * x + 1] = "."
    canvas[2 * entry[1] + 1][2 * entry[0] + 1] = "S"
    canvas[2 * exit_[1] + 1][2 * exit_[0] + 1] = "X"
    return ["".join(row) for row in canvas]


def render(canvas: list[str], wall_color: str) -> str:
    """Converte o canvas em texto colorido (2 colunas por caractere)."""
    glyphs = {
        "#": f"{wall_color}██{RESET}",
        " ": "  ",
        ".": f"\033[94m██{RESET}",
        "S": f"\033[92m██{RESET}",
        "X": f"\033[91m██{RESET}",
        "4": f"\033[90m██{RESET}",
    }
    return "\n".join("".join(glyphs[c] for c in row) for row in canvas)
