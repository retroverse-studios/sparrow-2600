# Hardware results

What has been run on real machines, and what happened. Only Michael fills in results.

## Milestone 0: the E7 cartridge check

**Build:** `make`. This gives two files that differ only in their colour numbers:

- `build/sparrow-m0-pal60.bin` for PAL consoles
- `build/sparrow-m0-ntsc.bin` for NTSC consoles and emulators

Both draw 262 lines at 60 Hz, so the wrong one still works, in odd colours.

**Run it:** copy the file to the cartridge and start it. If the screen is black or rolling from the start, the cartridge may not have recognised the format. Rename the file to end in `.e7` and try once more, and note that you had to.

**What you see:** one row for each part of the cartridge.

| Row | Checks |
| --- | --- |
| `RAM0` to `RAM3` | The four 256-byte RAM banks. All are filled before any is checked, with every bit tried both ways |
| `ROM0` to `ROM6` | Every byte of each switchable 2K bank, then code run in it |
| `FIX` | The 1.5K of ROM that is always present |
| `1K` | The spare 1K of RAM. The game does not need it, so it does not count towards PASS |
| Last row | `TEST`, then `PASS` and the number of rounds passed, or `FAIL` |

Grey is waiting, white is being tested now, yellow is started, green `OK` is good and red `NO` is bad. A failure stays on screen.

The first pass takes about 13 seconds and later ones about 6. Leave it for a few minutes: the count stops at 99, after about 10 minutes.

**If it freezes or the picture breaks up,** the last white row is the answer. Nothing is switched in the first second, and each row turns white a quarter of a second before it is touched. A phone video of the first 20 seconds catches it.

**Write down:** the last row, any `NO` rows, whether the picture was steady, and whether it needed the `.e7` name.

| Cartridge | Console | Result | Steady picture | Date and notes |
| --- | --- | --- | --- | --- |
| Harmony Encore | Modded 7800 (PAL) | | | |
| Harmony, original, if available | | | | |
| UnoCart | Four switch or six switch | | | |
| PlusCart | 2600 Jr (PAL) | | | |
| SD card or flash cart | RetroN 77 | | | |
| Whichever cart it accepts | 2600+ | | | |

**Decision:** open. E7 is confirmed, or a new choice is recorded here and in section 3 of [`SPEC.md`](SPEC.md).
