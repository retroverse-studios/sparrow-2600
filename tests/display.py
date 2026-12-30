"""A console running one of the project's ROMs, and a check of the picture it draws.

tests/vcs.py is a cycle-exact 6507 but does not draw, so the picture is checked
by what the kernel writes and when: each value against the text art in
tools/glyphs.py, each cycle against the windows in SPEC.md 4.3.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
BUILD = HERE.parent / "build"
sys.path[:0] = [str(HERE), str(HERE.parent / "tools")]
import glyphs
import vcs

R = vcs.TIA_REG
GRP0, GRP1, COL0, COL1, HMOVE, HMP0, HMP1, HMCLR, VBLANK = (
    R[n] for n in ("GRP0", "GRP1", "COLUP0", "COLUP1", "HMOVE", "HMP0", "HMP1", "HMCLR", "VBLANK"))


# The last cycle a write may land on, and the first, worked out from where the
# sprites are: a player's byte may change only while it is not being drawn.
# Copies start at 32, 64, 96 (P0) and 48, 80, 112 (P1), and 8 further on odd lines.
def windows(shift):
    out = []
    for n in range(6):
        start = 32 + 16 * n + shift             # where this byte is drawn
        after = 0 if n < 2 else (start - 32 + 8 + 68 + 2) // 3      # the copy before has ended
        out.append((after, (start + 68) // 3))
    return out


class Console:
    def __init__(self, name, seed=1, charge=None):          # name: such as m1-ntsc
        self.rom = (BUILD / f"sparrow-{name}.bin").read_bytes()
        self.sym = vcs.symbols(BUILD / f"{name}.sym")
        self.run = vcs.Run(self.rom, self.sym, "random", seed)
        self.m = m = self.run.m
        self.charge, self.let_go = charge, None
        self.waits = set()                      # where in a line the frame's WSYNCs land
        read = m.read

        def with_paddle(addr):
            a = addr & 0x1FFF
            if a & 0x1080 == 0 and a & 0x0F == 8:       # INPT0
                up = charge is not None and self.let_go is not None \
                    and m.clk - self.let_go >= charge * 76
                return (0x80 if up else 0) | 0x08       # the bus leaves its last byte below
            return read(addr)
        m.read = with_paddle
        m.on_tia = self.tia

    def tia(self, line, landing, r, v, pc):
        if r == R["WSYNC"] and self.sym["Frame"] <= pc <= self.sym["Frame"] + 0x80:
            self.waits.add(landing)
        if r == VBLANK:
            self.let_go = None if v & 0x80 else self.m.clk

    def frames(self, n, **inputs):
        return [self.run.frame(**inputs) for _ in range(n)]

    def press(self, down=3, up=3, **inputs):
        return self.frames(down, **inputs) + self.frames(up)

    def look(self):
        """One frame's TIA writes, as {line of the picture: [(landing, reg, value)]}, and its start."""
        self.m.writes, self.m.logging = [], True
        length = self.run.frame()
        self.m.logging = False
        first = self.m.vsync_lines[-2]
        lines, on = {}, None
        for line, landing, r, v, _ in self.m.writes:
            if r == VBLANK and v == 0:
                on = line
        for line, landing, r, v, _ in self.m.writes:
            lines.setdefault(line - on, []).append((landing, r, v))
        return lines, on - first, length


def check_picture(c, want, shades, art, name=""):
    """want: 8 rows of 12 screen codes. shades: 8 rows of 10 colours. art: the glyphs.
    -> a list of what is wrong with this frame, and the line its picture starts on"""
    wrong = []
    lines, top, length = c.look()
    if length != 262:
        wrong.append(f"{length} lines")
    data = [glyphs.to_bytes(g) for g in art]
    if callable(want):                          # it depends on what this frame worked out
        want = want()
    for row in range(8):
        for dots in range(10):                  # from the top
            for odd in (0, 1):
                at = row * 24 + 4 + dots * 2 + odd
                got = lines.get(at, [])
                where = f"{name} row {row} dots {dots} {'odd' if odd else 'even'}"
                grp = [(l, r, v) for l, r, v in got if r in (GRP0, GRP1)]
                if [r for _, r, _ in grp] != [GRP0, GRP1] * 3:
                    wrong.append(where + ": not six writes in turn")
                    continue
                if [v for _, _, v in grp] != [data[want[row][k * 2 + odd]][9 - dots] for k in range(6)]:
                    wrong.append(where + ": wrong dots")
                for (l, _, _), (first, last) in zip(grp, windows(8 * odd)):
                    if not first <= l <= last:
                        wrong.append(f"{where}: a write on {l}, not {first} to {last}")
                other = [(l, r, v) for l, r, v in got if r not in (GRP0, GRP1)]
                if odd:
                    if len(other) != 3 or other != [(3, HMOVE, other[0][2]), (29, HMCLR, other[1][2]),
                                 (73, HMOVE, other[2][2])]:
                        wrong.append(f"{where}: {other}")
                else:
                    shade = shades[row][dots]
                    if other != [(3, COL0, shade), (6, COL1, shade), (61, HMP0, 0x80), (65, HMP1, 0x80)]:
                        wrong.append(f"{where}: {other}")
    return wrong, top
