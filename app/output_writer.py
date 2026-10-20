"""Escrita do labirinto no formato hexadeximal do subject."""

Grid = list[list[int]]


class OutputError(Exception):
    """Falha ao gravar o arquivo de saída."""


def write_output(
    path: str,
    grid: Grid,
    entry: tuple[int, int],
    exit_: tuple[int, int],
    solution: str,
) -> None:
    """Grava grid (um dígito hex por célula), linha vazia, entry,
    exit, caminho."""
    lines = ["".join(format(cell, "X") for cell in row) for row in grid]
    lines.append("")
    lines.append(f"{entry[0]},{entry[1]}")
    lines.append(f"{exit_[0]},{exit_[1]}")
    lines.append(solution)
    try:
        with open(path, "w", encoding="utf-8") as file:
            file.write("\n".join(lines) + "\n")
    except OSError as error:
        raise OutputError(f"cannot write '{path}': "
                          f"{error.strerror}") from error
