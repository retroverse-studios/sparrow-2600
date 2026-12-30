"""Milestone 2: the tile test's key, quiz and board."""
import os
import random
import sys
import unittest
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parent.parent / "tools")]
import glyphs
import m2_screens as ms
from display import Console, check_picture

ART = [glyphs.marker_set(name) for name in glyphs.MARKERS]


def look(c, part, changes, marker=0, colours=0, tv="ntsc"):
    """Check one frame. changes: {row: text or codes} over the part's screen."""
    cells = [list(r) for r, _ in ms.SCREENS[part]]
    for r, v in changes.items():
        cells[r] = ms.words(v) if isinstance(v, str) else ms.row(v)
    s = ms.shades(tv, colours)
    return check_picture(c, cells, [s[style] for _, style in ms.SCREENS[part]], ART[marker],
                         f"part {part} marker {marker} colours {colours}")[0]


def health(c, lengths):
    m = c.m
    return dict(lengths=set(lengths), bad=(m.bad_reads[:3], m.bad_writes[:3], m.timer_overruns[:3]),
                spare=min(h for _, h in m.timer_headroom), wait=max(c.waits))


def tap(c, **inputs):
    """Down for a frame, then the two frames that a new screen takes."""
    return c.press(1, 2, **inputs)


def quiz(job):
    """Play all 42, missing some, and check what is shown at every step."""
    tv, seed, misses, pause = job
    c = Console("m2-" + tv, seed)
    lengths, wrong = c.frames(pause), []
    wrong += look(c, ms.P_KEY, {}, tv=tv)
    lengths += tap(c, fire=True)
    missed, order = [], []
    chosen = set(random.Random(seed).sample(range(42), misses))
    for n in range(42):
        tile = c.run.ram("order") if n == 0 else c.m.ram[(c.sym["order"] & 0x7F) + n]
        order.append(tile)
        ask = {0: "%02d OF 42" % (n + 1), 3: [ms.SP] * 5 + [tile]}
        if n % 6 == 0:
            wrong += look(c, ms.P_QUIZ, {**ask, 6: ms.ASK[1], 7: ms.ASK[2]}, tv=tv)
        lengths += tap(c, stick="L")                   # nothing until the name is up
        lengths += tap(c, fire=True)
        wrong += look(c, ms.P_QUIZ, {**ask, 5: ms.NAMES[tile], 6: ms.TOLD[1], 7: ms.TOLD[2]}, tv=tv)
        lengths += tap(c, stick="L" if n in chosen else "R")
        missed += [tile] if n in chosen else []
    rows = {2 + i: missed[12 * i:12 * i + 12] for i in range(4)}
    wrong += look(c, ms.P_END, {0: "%02d OF 42" % (42 - misses), **rows}, tv=tv)
    lengths += tap(c, fire=True)
    wrong += look(c, ms.P_KEY, {}, tv=tv)
    return dict(wrong=wrong[:4], order=order, **health(c, lengths))


def board(tv):
    """Every marker with every set of colours."""
    c = Console("m2-" + tv, 5)
    lengths, wrong = c.frames(5) + tap(c, select=True), []
    names = list(glyphs.MARKERS)
    for colours in range(len(ms.SETS[tv])):
        for marker in range(4):
            wrong += look(c, ms.P_BOARD, {0: names[marker].ljust(8) + "SET%d" % (colours + 1)},
                          marker, colours, tv)
            lengths += tap(c, stick="R")
        lengths += tap(c, stick="U")
    lengths += tap(c, stick="L") + tap(c, stick="D")  # past the first is the last
    wrong += look(c, ms.P_BOARD, {0: "SOLID   SET5"}, 3, 4, tv)
    lengths += tap(c, select=True)
    wrong += look(c, ms.P_KEY, {}, 3, 4, tv)            # the choice is kept
    return dict(wrong=wrong[:4], **health(c, lengths))


class TileTest(unittest.TestCase):
    def test_no_tile_depends_on_colour(self):
        """Any two tiles differ by at least two dots, in black and white."""
        for name, art in zip(glyphs.MARKERS, ART):
            for a in range(84):
                for b in range(a):
                    if name == "CORNERS" and a - b == glyphs.RAISED:
                        continue                # those differ in the four corner dots only
                    dots = sum(x != y for r, q in zip(art[a], art[b])
                               for x, y in zip(r.ljust(8, "."), q.ljust(8, ".")))
                    self.assertGreaterEqual(dots, 2, (name, a, b))

    @classmethod
    def setUpClass(cls):
        with ProcessPoolExecutor(max(1, (os.cpu_count() or 2) // 2)) as pool:
            quizzes = pool.map(quiz, [("ntsc", 1, 0, 60), ("ntsc", 2, 42, 61), ("ntsc", 3, 5, 200),
                                      ("pal60", 4, 13, 90)])
            boards = pool.map(board, ["ntsc", "pal60"])
            cls.quizzes, cls.boards = list(quizzes), list(boards)

    def test_every_screen(self):
        for r in self.quizzes + self.boards:
            self.assertEqual(r["wrong"], [])

    def test_262_lines_always(self):
        for r in self.quizzes + self.boards:
            self.assertEqual(r["lengths"], {262})
            self.assertEqual(r["bad"], ([], [], []))
            self.assertGreater(r["spare"], 100)
            self.assertLessEqual(r["wait"], 70, "a wait ends too near the end of a line")

    def test_the_quiz_asks_every_tile_once_in_a_new_order(self):
        orders = [r["order"] for r in self.quizzes]
        for order in orders:
            self.assertEqual(sorted(order), list(range(42)))
            follow = sum(b == a + 1 for a, b in zip(order, order[1:]))
            self.assertLess(follow, 8, "hardly shuffled")
        self.assertEqual(len(set(map(tuple, orders))), len(orders))

    def test_raised_tiles_differ_from_flat_ones(self):
        for art in ART:
            self.assertEqual(len(set(map(tuple, art))), len(art))


if __name__ == "__main__":
    unittest.main()
