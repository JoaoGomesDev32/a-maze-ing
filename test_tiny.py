from mazegen import MazeGenerator

for w, h in [(1, 1), (1, 10), (10, 1), (2, 2), (3, 3), (5, 4)]:
    for perfect in (True, False):
        try:
            m = MazeGenerator(w, h, perfect=perfect, seed=42)
            m.generate()
            path = m.solve((0, 0), (w - 1, h - 1))
            print(f"{w}x{h} perfect={perfect}: ok, path={path!r}")
        except Exception as error:
            print(f"{w}x{h} perfect={perfect}: CRASH {type(error).__name__}: {error}")