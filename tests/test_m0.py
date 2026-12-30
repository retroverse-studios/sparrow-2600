"""Milestone 0: the E7 cartridge check, run on good cartridges and broken ones.

The console is tests/vcs.py, a cycle-exact 6507 with an E7 cartridge. Each
broken cartridge has one fault, and the screen must name that part and no other.
"""
import os
import sys
import unittest
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
BUILD = HERE.parent / "build"
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "tools"))
import m0_rom
import vcs

NAMES = ["RAM0", "RAM1", "RAM2", "RAM3", "ROM0", "ROM1", "ROM2", "ROM3",
         "ROM4", "ROM5", "ROM6", "FIX", "1K"]
RAMS = NAMES[:4]
RESULT = {14: "TEST", 15: "PASS", 16: "FAIL"}
OK, BAD = 2, 3
# How long to run. A round is 359 frames, after a second of picture. "real" keeps
# the pauses that let a person read each row; the others shorten them.
ONE_ROUND, TWO_ROUNDS, REAL = 460, 820, 1180


def rom_and_symbols(tv="ntsc"):
    return ((BUILD / f"sparrow-m0-{tv}.bin").read_bytes(),
            vcs.symbols(BUILD / f"m0-{tv}.sym"))


# ---- faults: each changes one thing about a machine that is already on ------
def rom_byte(at):
    def fault(m):
        rom = bytearray(m.rom)
        rom[at] ^= 0x10
        m.rom = bytes(rom)
    return fault


def on_hot(ignore):
    """The cartridge does not hear these hotspots."""
    def fault(m):
        real = m._e7_hot
        m._e7_hot = lambda off: None if off in ignore else real(off)
    return fault


def on_write(change):
    """change(machine, offset, value) gives the value stored, or None."""
    def fault(m):
        real = m._e7_write

        def write(off, v):
            v = change(m, off, v)
            if v is not None:
                real(off, v)
        m._e7_write = write
    return fault


def stuck_low(m):
    """Once the 1K is mapped it never goes away. Javatari is reported to do this."""
    real = m._e7_hot
    m._e7_hot = lambda off: None if m.bank == 7 and off <= 0xFE6 else real(off)


def as_f6(m):
    """The file loaded as a plain 16K cartridge, showing its last 4K."""
    m._e7_read = lambda off: m.rom[0x3000 + off]
    m._e7_write = lambda off, v: None


def page_write(off):
    return 0x800 <= off < 0x900


CASES = {   # name: (fault, the rows that must say NO, the result)
    "good": (None, [], "PASS"),
    # one bank answers for all four, so the last one filled reads back correctly
    "RAM banks do not switch": (on_hot({0xFE8, 0xFE9, 0xFEA, 0xFEB}), RAMS[:3], "FAIL"),
    "RAM bank 3 is bank 2": (on_hot({0xFEB}), None, "FAIL"),
    "RAM is missing": (on_write(lambda m, o, v: None if page_write(o) else v), RAMS, "FAIL"),
    "last byte of a RAM bank is dead": (
        on_write(lambda m, o, v: None if o == 0x8FF else v), RAMS, "FAIL"),
    "a bit of RAM bank 2 is stuck": (
        on_write(lambda m, o, v: v | 8 if o == 0x877 and m.e7page == 2 else v), ["RAM2"], "FAIL"),
    "ROM bank 3 does not switch": (on_hot({0xFE3}), ["ROM3"], "FAIL"),
    "fixed ROM has a bad byte": (rom_byte(0x3F20), ["FIX"], "FAIL"),
    "the 1K is dead": (on_write(lambda m, o, v: None if o < 0x400 else v), ["1K"], "PASS"),
    "the 1K never switches out": (stuck_low, NAMES[4:11], "FAIL"),
    "loaded as F6": (as_f6, None, "FAIL"),
}
for _n in range(7):
    CASES[f"ROM bank {_n} has a bad byte"] = (rom_byte(_n * 2048 + 1999 - _n), [f"ROM{_n}"], "FAIL")


def play(job):
    """Run one cartridge. -> what the screen says, and what went wrong with it."""
    name, seed, tv, frames = job
    rom, sym = rom_and_symbols(tv)
    run = vcs.Run(rom, sym, "random", seed)
    m = run.m
    hot_writes, landings = [], set()
    if CASES[name][0]:
        CASES[name][0](m)
    write = m._e7_write

    def watch(off, v):
        if 0xFE0 <= off <= 0xFFF:
            hot_writes.append((m.op_pc, off))
        write(off, v)
    m._e7_write = watch
    glyphs = range(sym["Glyphs"], sym["GlyphsEnd"])
    m.on_tia = lambda line, landing, r, v, pc: (
        landings.add((pc, landing)) if r in (0x1B, 0x1C) and pc in glyphs else None)
    if frames != REAL:
        m.ram[sym["wait"] & 0x7F] = 1
    lengths = {run.frame() for _ in range(frames)}
    st = sym["st"] & 0x7F
    return dict(name=name, seed=seed, tv=tv, lengths=lengths,
                no=[n for i, n in enumerate(NAMES) if m.ram[st + 1 + i] == BAD],
                result=RESULT[run.ram("res")], rounds=run.ram("bcd"),
                bad_reads=m.bad_reads[:3], bad_writes=m.bad_writes[:3],
                hot_writes=hot_writes[:3], late=len(m.timer_overruns),
                landings=sorted(c for _, c in landings))


class CartridgeCheck(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # the longest first, so that no worker is left with one at the end
        jobs = [("good", 1, "ntsc", REAL), ("good", 2, "pal60", TWO_ROUNDS)]
        jobs += [("good", seed, "ntsc", TWO_ROUNDS) for seed in (3, 4, 5)]
        jobs += [(name, 1, "ntsc", ONE_ROUND) for name in CASES if name != "good"]
        with ProcessPoolExecutor(max(1, (os.cpu_count() or 2) - 1)) as pool:
            cls.runs = list(pool.map(play, jobs))

    def test_good_cartridge_passes_from_any_power_on(self):
        good = [r for r in self.runs if r["name"] == "good"]
        self.assertEqual(len(good), 5)
        for r in good:
            with self.subTest(seed=r["seed"], tv=r["tv"]):
                self.assertEqual((r["no"], r["result"]), ([], "PASS"))
                self.assertGreaterEqual(r["rounds"], 2)
                self.assertEqual((r["bad_reads"], r["bad_writes"]), ([], []))

    def test_each_fault_is_named(self):
        for r in self.runs:
            _, rows, result = CASES[r["name"]]
            with self.subTest(r["name"]):
                self.assertEqual(r["result"], result)
                if rows is not None:
                    self.assertEqual(r["no"], rows)

    def test_every_frame_is_262_lines_even_when_it_fails(self):
        for r in self.runs:
            with self.subTest(r["name"]):
                self.assertEqual((r["lengths"], r["late"]), ({262}, 0))

    def test_glyph_writes_land_in_their_windows(self):
        for r in self.runs:
            with self.subTest(r["name"]):
                self.assertEqual(r["landings"][-4:], [47, 50, 53, 56])

    def test_hotspots_are_only_read(self):
        for r in self.runs:
            self.assertEqual(r["hot_writes"], [])

    def test_the_file_can_be_recognised(self):
        ntsc, sym = rom_and_symbols("ntsc")
        pal, _ = rom_and_symbols("pal60")
        for rom in (ntsc, pal):
            self.assertEqual(len(rom), 16384)
            self.assertIn(b"\xAD\xE5\xFF", rom)      # what Stella and the UnoCart look for
            halves = [rom[b:b + 128] == rom[b + 128:b + 256] for b in range(0, 16384, 4096)]
            self.assertFalse(all(halves), "this would be taken for a Superchip cartridge")
            self.assertEqual(rom[0x3FE0:0x3FEC], b"\xFF" * 12, "something is on the hotspots")
            self.assertEqual(m0_rom.sums(rom), rom)
        self.assertLess(sym["CodeEnd"], 0xFFC0)


if __name__ == "__main__":
    unittest.main()
