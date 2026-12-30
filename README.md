# Sparrow 2600

Mahjong for the Atari 2600: a solitaire game and a four-seat table game on one cartridge.

**Status, 30 December 2026: in development. There is no game to play yet.** What exists is a [specification](SPEC.md), the rules in working Python, a mock-up of three screens, and two test cartridges. The first checks the E7 cartridge format and has passed on real consoles. The second draws the tiles and text the way the game will. It works in emulation, and the hardware tests come next. [`HARDWARE.md`](HARDWARE.md) has the results.

![Mock-up of three planned screens: the menu, a solitaire board and the table game](docs/sparrow-2600-mockup.png)

*A mock-up, made to plan the screens. It is not a picture of a running game.*

## The plan

- **Solitaire.** Clear a layered board of 144 tiles, or a shorter one of 104, by matching free pairs. The console deals its own boards, and every deal can be cleared.
- **Table game.** One to four people play and the console fills the empty seats. There are Beginner rules for learning and Hong Kong rules with full scoring.
- **Computer players** at three levels, and a hint that shows what the hardest one would discard.
- **Controllers.** One shared joystick, two joysticks, four through a QuadTari, or two pairs of paddles.
- **Cartridge.** 16K of ROM and 2K of RAM in the E7 format. The 6507 and the TIA do all the work, with no ARM chip or other coprocessor.

[`SPEC.md`](SPEC.md) lists which parts have been tested in Python and which are estimates.

## Milestones

| | Milestone | Status |
| --- | --- | --- |
| M0 | Cartridge check | Done |
| M1 | Display | Built, waiting for hardware results |
| M2 | Tiles | |
| M3 | Solitaire, the first playable release | |
| M4 | Beginner table, one person | |
| M5 | Hong Kong table, one person | |
| M6 | More people | |
| M7 | Finish: sound, AtariVox, manual | |
| M8 | Voice Edition (optional) | |

Section 12 of the spec has the checklist for each.

## Build and test

You need Python 3 and [DASM](https://dasm-assembler.github.io/).

```sh
make           # build the test cartridges, NTSC and PAL60, in build/
make test      # check the cartridges and the rules, about half a minute
make run       # open the display test in Stella
make sim       # simulate rounds between computer players (slow)
make preview   # the landing page, at http://localhost:8000
```

## Read

| File | What |
| --- | --- |
| [`SPEC.md`](SPEC.md) | The game, screen by screen, with memory plans, milestones and open questions |
| [`tools/sparrow_reference.py`](tools/sparrow_reference.py) | The rules in Python. The 6502 code must agree with it |
| [`HARDWARE.md`](HARDWARE.md) | How to run the test cartridges, and what happened on real machines |
| [`JOURNAL.md`](JOURNAL.md) | How the project came about, step by step |
| [`AI-USE.md`](AI-USE.md) | What generative AI models made, what Michael did, and how the work is checked |

## Prior art

[*Solo Mah Jong*](https://forums.atariage.com/topic/328102-solo-mah-jong-atari-2600/) by Domeshtan (2021) brought mahjong to the 2600 first. It uses a keyboard controller and comes with commented source. No code from it is used here.

## Who made this, and how

I have followed the Atari 2600 scene for years, mostly from the edges, and I am not an expert on this machine. I am new to mahjong too.

Generative AI models wrote the specification, the Python rules, the test cartridges, the tiles, the mock-up and the web page, under my direction. [`AI-USE.md`](AI-USE.md) says which parts the models made, what I did, and how the work is checked.

More of what I make this way is at [2600.retroverse.studio](https://2600.retroverse.studio/) and [worlds.retroverse.studio](https://worlds.retroverse.studio/), and I wrote about the method in [*Design the Game, Direct the AI*](https://michael-borck.github.io/design-the-game-direct-ai/).

## Licence

MIT. See [`LICENSE`](LICENSE).
