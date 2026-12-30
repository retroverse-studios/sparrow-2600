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

**Reported by Michael, 30 December 2026:** "All passed." The report did not go machine by machine, so the rows above stay empty until Michael fills them in.

**Decision:** E7 is confirmed, on that report.

## Milestone 1: the display test

This is the picture the game will use: 12 tiles across, 8 down, two colours in a row, no flicker. The trick it rests on, moving the sprites back at the very end of a line (a late `HMOVE`), is the part most likely to differ between consoles.

**Build:** `make`. Start with the paddle build, because it has every screen:

- `build/sparrow-m1-paddle-pal60.bin` for PAL consoles
- `build/sparrow-m1-paddle-ntsc.bin` for NTSC consoles and emulators

`build/sparrow-m1-pal60.bin` and `build/sparrow-m1-ntsc.bin` are the same without the paddle. Try one only if the paddle build goes wrong, to see whether the paddle is the cause.

| Control | Does |
| --- | --- |
| Joystick left and right, or the two paddle buttons | The screen before, or after |
| SELECT, or fire | STEADY or BLEND |
| RESET | Back to the first screen |

Without a joystick the first paddle's button goes forward. The screens, in order:

| Screen | Look for |
| --- | --- |
| 1. SPARROW 2600 | Every tile. White above, blue below |
| 2. RAISED TILES | The same with a line under each |
| 3. Letters | Every letter and digit |
| 4. Menu | Is text this size readable from the couch? |
| 5. Solitaire | A full board. The busiest screen |
| 6. Table game | A hand, discards and a call |
| 7. Blocks | **The one that shows a fault.** Full rows of blocks, rows with every second block, and rows with every fourth. Most have a colour for each row of dots. Blocks should be the same width, evenly spaced, with nothing between them but one thin dark gap. Stray dots or a ragged edge mean the timing is out |
| 8. PADDLE | Only in the paddle build. See below |

**What is right in emulation:** columns 2, 4, 6 and so on sit one line lower than their neighbours. There are thin dark lines across everything. In BLEND the dark lines fill in and the picture shimmers.

**Wrong:** every second column missing or on top of its neighbour, tiles that slide sideways from row to row, a picture that rolls or jumps, or one that breaks up when the console is warm.

**Paddle:** plug a pair into the left port and use the first one. `NOW` is the position, 0 to 80, with an arrow under one of 12 tiles. `LOWEST` and `HIGHEST` are the extremes over the last second. Hold the paddle still in a few places and note how far apart those two are: that is the jitter. Then note how much of the full turn it takes to go from 0 to 80. The count stops at the bottom of the picture, so expect about half the turn to do nothing. With a joystick plugged in it reads 80.

| Console | Cartridge | Steady picture | Screen 7 clean | STEADY or BLEND looks better | Paddle: jitter, share of the turn | Date and notes |
| --- | --- | --- | --- | --- | --- | --- |
| Modded 7800 (PAL) | Harmony Encore | | | | | |
| 2600 Jr (PAL) | PlusCart | | | | | |
| Four switch or six switch | UnoCart | | | | | |
| RetroN 77 | SD card or flash cart | | | | | |
| 2600+ | Whichever cart it accepts | | | | | |

The 7800 and the 2600 Jr are the two that milestone 1 needs. The others can come later.

**Decision:** open. Section 4 of [`SPEC.md`](SPEC.md) has the fallbacks if the late `HMOVE` fails.

## Milestone 2: the tile test

Can someone new to the tiles tell them apart, how should a raised tile be marked, and which colours are best? The tile shapes can be tried in Stella on a laptop. The colours, and reading from the couch, need a television.

**Build:** `make`. `make run` opens it in Stella.

- `build/sparrow-m2-pal60.bin` for PAL consoles
- `build/sparrow-m2-ntsc.bin` for NTSC consoles and emulators

**The quiz.** The first screen shows what each group of tiles looks like. Let the person read it for as long as they like, then press fire. All 42 tiles come up in a shuffled order:

1. They say the name out loud.
2. Press fire to see it.
3. Push right if they had it, or left if not.

The last screen has the score and every tile they missed. Write both down before pressing fire. 38 or more is a pass.

**The board.** SELECT goes from the first screen to a full solitaire board. Left and right change how raised tiles are marked: LINE, CORNERS, SHADOW and SOLID. Up and down change the colours, SET1 to SET5. SET5 is high contrast, all white on black. The tiles never depend on colour, so a black and white television should do as well. The quiz uses the colours that were left showing. RESET goes back to the first screen.

| Who (new to the tiles?) | Screen and distance | Colours | Score of 42 | Missed | Date and notes |
| --- | --- | --- | --- | --- | --- |
| | | | | | |

**Best marker:** not chosen. **Best colours:** NTSC not chosen, PAL60 not chosen.
