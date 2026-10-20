from app.display import build_canvas


def test_canvas_two_cells() -> None:
    grid = [[13, 7]]
    expected = ["#####", "#S X#", "#####"]
    assert build_canvas(
        grid, (0, 0), (1, 0), "E", False, set()
    ) == expected


def test_canvas_with_path() -> None:
    grid = [[13, 7]]
    expected = ["#####", "#S.X#", "#####"]
    assert build_canvas(
        grid, (0, 0), (1, 0), "E", True, set()
    ) == expected


def test_canvas_vertical_passage() -> None:
    grid = [[11], [14]]     # (0,0) aberto ao sul; (0,1) aberto ao norte
    expected = ["###", "#S#", "# #", "#X#", "###"]
    assert build_canvas(grid, (0, 0), (0, 1), "S", False, set()) == expected


def test_canvas_vertical_path() -> None:
    grid = [[11], [14]]
    expected = ["###", "#S#", "#.#", "#X#", "###"]
    assert build_canvas(grid, (0, 0), (0, 1), "S", True, set()) == expected
