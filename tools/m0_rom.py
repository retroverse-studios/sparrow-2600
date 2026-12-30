#!/usr/bin/env python3
"""The two jobs DASM cannot do for the milestone 0 test cartridge.

    python3 tools/m0_rom.py fill gen          write the filler for ROM banks 0-6
    python3 tools/m0_rom.py sums IN OUT       put the sums into a built ROM
"""
import random
import sys
from pathlib import Path

BANK = 2048
SUMS = 0x3FC0           # Sums1, then Sums2: eight bytes each
FIXED = (0x3A00, 0x3FC0)

# Opcodes that emulators and flash cartridges look for when they guess a
# format. Kept out of the filler, so that only the real code speaks.
AVOID = {0x0C, 0x20, 0x2C, 0x4C, 0x85, 0x8D, 0xAD}


def fill(folder):
    """Every bank gets different bytes, the same on every build."""
    rng = random.Random(2600)
    allowed = [b for b in range(256) if b not in AVOID]
    for bank in range(7):
        data = bytes(rng.choice(allowed) for _ in range(BANK - 3))
        Path(folder, f"m0_fill{bank}.bin").write_bytes(data)


def total(data):
    """The sum the cartridge works out. The second byte notices order."""
    a = b = 0
    for byte in data:
        a = (a + byte) & 0xFF
        b = (b + a) & 0xFF
    return a, b


def sums(rom):
    rom = bytearray(rom)
    if len(rom) != 8 * BANK:
        sys.exit(f"ROM is {len(rom)} bytes, not {8 * BANK}")
    parts = [rom[n * BANK:(n + 1) * BANK] for n in range(7)]
    parts.append(rom[FIXED[0]:FIXED[1]])
    for n, part in enumerate(parts):
        rom[SUMS + n], rom[SUMS + 8 + n] = total(part)
    return bytes(rom)


if __name__ == "__main__":
    if sys.argv[1:2] == ["fill"] and len(sys.argv) == 3:
        fill(sys.argv[2])
    elif sys.argv[1:2] == ["sums"] and len(sys.argv) == 4:
        Path(sys.argv[3]).write_bytes(sums(Path(sys.argv[2]).read_bytes()))
    else:
        sys.exit(__doc__)
