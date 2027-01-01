# Journal

What was asked, what came back, what was turned down and why, in the order it happened. Newest at the bottom. Where Michael's words are in quotation marks, only spelling and slips are changed. "The model" is the generative AI model in the session. This is the raw material for a `MAKING-OF.md` later. The full record of each session is kept on Michael's machine in `journal-raw/`, which is not in git.

## 2026-12-30, before the repo: planning in a chat

### 1. Is it possible?

**Asked.** Could mahjong work on an Atari 2600, using its 6507?

**Came back.** Yes. The game is turn-based, so slow thinking is fine. The tight spots are 128 bytes of RAM and the display. It has also been done: *Solo Mah Jong* by Domeshtan, in 2021, for a keyboard controller.

### 2. One cartridge, two games

Michael wanted one cartridge where you choose solitaire, or two to four players who "can hand the joystick" round. He suggested the high-resolution picture, 96 dots wide, over about 60% of the screen.

The model found that 96 dots is exactly 12 tiles of 8. It first said that a picture this wide had to flicker, then corrected itself: alternate columns can sit on alternate scanlines, which is steady with fine gaps. The flickering version became a menu option. Its first mock-up put frames round the tiles, and they could not be read, so the frames went.

This was draft 1 of the spec.

### 3. Computer players

Michael asked whether a bigger cartridge would allow a virtual player, "even simple players", and whether two or three players even makes sense. The model said that mahjong is a game for four, so the table now always has four seats and the console fills the empty ones. The first EASY player was so weak that most simulated rounds had no winner, and it was tuned. A shorter set of tiles, there only for two players, was dropped. This was draft 2.

### 4. A name, and whose rules

**Asked.** A good name, whether "mahjong" is protected, and which rules to use, since there are many. "I like to see how far we can push the 6507 chip."

**Came back.** The model's pick was Tile Interface Adaptor, a pun on the TIA. For rules it suggested Hong Kong Old Style. It also said that the rules in draft 2 were not a recognised set: it had simplified them itself and made up the scoring. Those stay as the Beginner game.

**Decided.** Michael liked the pun and chose **Sparrow 2600**. Hong Kong rules, and Beginner as well.

### 5. Speech and controllers

Michael asked for recorded speech like the *Berzerk* hack, as an option for people without an AtariVox, or whether seeing the call on screen is enough. He also asked about a QuadTari, two joysticks with two computer players, and two sets of paddles for four.

All the controllers went in. Calls always show on screen. Recordings take about 4K a second, so they are left for an optional Voice Edition at the end.

Hong Kong rules need more RAM than draft 2's cartridge had, so draft 3 moved to the E7 format, with 16K of ROM and 2K of RAM. It costs ROM, so the console deals its own solitaire boards.

**Known to be weak.** The computer players race to finish, so a 3 faan minimum does not suit them. It is off by default.

## 2026-12-30, session 1: setting up the folder

**Asked.** Set up the folder like the studio's other Atari games, with a journal, an AI statement and the MIT licence. Arrange it as in section 11 of the spec, build a one-page site in `docs/`, make the first commit, then stop for review. No game code.

**Done.**

- The Python checks passed before anything was moved, and again after.
- The spec became `SPEC.md`, the rules went to `tools/`, and the mock-up to `docs/`. References to them were changed to match.
- A `Makefile` runs the tests now and will build the ROMs later. A small test file runs the reference checks and 40 simulated rounds.

**Different from the sibling folders.** The site is in `docs/`, not `site/`, and everything is under MIT, where most siblings put their documents under a Creative Commons licence. Both are what Michael asked for.

**Published.** Michael said yes the same day. The repo went public, the page went up at [sparrow-2600.retroverse.studio](https://sparrow-2600.retroverse.studio/), and milestones M0 to M8 became issues 1 to 9.

## 2026-12-30, session 1 continued: milestone 0, the cartridge check

**Asked.** "Begin."

**Came back.** A 16K E7 cartridge that tests itself, with a row on screen for each RAM bank and each ROM bank, and a sheet for the hardware results. It passes in emulation. It has not been reported on from a real console yet.

**What was known already.** The studio's *B3/S23* is an E7 game, and its manual says it ran from Michael's Harmony on a real 2600. Against that, a search turned up someone whose E7 game ran in Stella and locked up on a Harmony at the first bank switch. The thread itself could not be read by the model. So the test puts its whole program in the ROM that never switches, shows a picture for a second before the first switch, and lights up each row before touching it.

**Added.** The spare 1K of RAM is tested as well, though the spec does not need it, because each trip to the consoles is Michael's time. It does not count towards PASS.

**Mistakes, and what showed them.**

- The first build drew 258 lines, not 262. The emulator's line count showed it.
- All four RAM banks said NO in one emulator and OK in another. The cartridge was right. 6502.ts, which the studio's web pages use, cannot write the last byte of an E7 RAM bank. One changed character in a copy of it made the cartridge pass. The spec now says to leave that byte alone.
- One test on a cartridge broken on purpose failed, because the model expected the wrong answer. If the RAM does not switch, the bank filled last still reads back correctly.

**Next.** Michael runs it on the consoles in `HARDWARE.md`.

## 2026-12-30, session 1 continued: milestone 1, the display test

**Asked.** "All passed. Lets continue."

**Recorded.** E7 is confirmed. The report did not say which consoles, so `HARDWARE.md` quotes it and leaves the table for Michael.

**Came back.** The display code the game will use, 126 tiles and letters drawn as text, and a cartridge of eight screens to look at them on. A second build leaves the paddle out. It all works in emulation. The hardware tests come next.

**Decided, subject to the hardware.**

- **Kernel:** the one in the spec. The studio's own Atari Lab Kit already moves its sprites this way, which made it less of a gamble.
- **Colours:** a colour for every row of dots, not only two for each row of tiles. It fits, and it needs one loop where the plan had two.
- **Paddle:** read on every second line inside the picture. It fits beside the colours, with 5 cycles in 152 to spare.

**Mistakes, and what showed them.**

- Frames were 263 lines, then 262 with a 263 now and then. The wait at the bottom of the screen ended so close to the end of a line that a few cycles tipped it into the next. Both waits now end near the middle of a line, and a test checks that they stay there.
- Changing screen made one frame up to 5 lines too long, because it copied the new screen and wrote the changing text in the same frame. The text now waits a frame.
- The picture test passed a cartridge with a wrong colour in it. It had read the right colours from the cartridge it was testing. It has its own list now. Breaking the cartridge on purpose showed this.

**Next.** Michael runs it, on the 7800 and the 2600 Jr first.

## 2026-12-30, session 1 continued: milestone 2 started, the tile test

**Asked.** Michael is away from the consoles: "What your suggestion. Wait till I get back home?" The model suggested starting on the tiles, which are not game logic and can be tried on a laptop, and leaving solitaire until the display has been tested. Michael said yes. Milestone 1 stays open.

**Came back.** A cartridge with a key to the tiles, a quiz of all 42 that people mark themselves, and a solitaire board on which the joystick changes the raised marker and the colours. There are four of each to choose from.

**Found on the way.**

- The blue text of milestone 1 is dim, at about 4 to 1 against black where the white is 14 to 1. That is in an emulator's palette. A television will have its own view.
- SOLID, the lit block with the figure cut out, is the easiest marker to see and the hardest tile to read.
- The new work shares the display code with milestone 1. Its four cartridges came out the same, byte for byte, so what goes on the consoles is what was tested.

**Next.** People try the quiz. Michael picks a marker and colours, and runs milestones 1 and 2 on the consoles when he is home.

## 2026-12-31: the tiles, looked at

**Asked.** Michael tried the tile test: "bamboo looks mor elike dots, and dots look more like bamboo. Perhaps swap the symbols". The flowers, dragons, winds and seasons "all look good". Michael also suggested "a high contrast version, or one that works in black and white", and asked for both to be presented as accessibility.

**Done.**

- Dots now have the three small marks and bamboo the two wide ones. This changes the tiles in the milestone 1 cartridge too, but none of its code.
- A fifth set of colours, all in the brightest white, and a COLOUR option in the plan for the menu.
- In black and white every tile can still be told apart. A test now fails if two tiles have the same shape. The closest pairs are 6 and 8, and 8 and 9, which differ by two dots.

**Next.** A marker and a set of colours are still to be chosen, and someone new to the tiles has to try the quiz.

## 2026-12-31: a song

**Asked.** Michael asked for songs for the newest games, Sparrow among them, for the studio's radio station.

**Done.** *Pull Up a Chair*, a jazz waltz about the two ways to play: clearing a board of 144 tiles alone, and a table of four where the console takes the empty chairs. The words keep to mahjong and to what the spec plans, and come from the README and SPEC.md. Michael read them, and picked one of three takes by ear. The song is on the landing page and on Third Voice, with its words in LYRICS.md, and AI-USE.md says how it was made.

## 2027-01-01: where things stand

**Asked.** "Please document current state. I want to close this session."

**State.** Every test passes, in emulation and in Python. No game logic has been written for the 2600 yet.

| Milestone | Done | Still open |
| --- | --- | --- |
| M0, cartridge check | Passed on real consoles, issue #1 closed | Which consoles and cartridges, and whether any needed the `.e7` name |
| M1, display | Built, works in emulation | The test on the 7800 and the 2600 Jr |
| M2, tiles | Built, shapes changed after Michael tried them | A quiz by someone new to the tiles, a marker, and the colours |

**Waiting for Michael.**

1. Run `build/sparrow-m1-paddle-pal60.bin` on the 7800 and the 2600 Jr. Use a fresh copy, because the tiles have changed since the first build. Screen 7 is the one that shows a fault.
2. Run `build/sparrow-m2-pal60.bin` on the same television, for the colours.
3. Give the quiz to someone new to the tiles. `make run` opens it on a laptop, and 38 of 42 is a pass.
4. Choose a marker and the normal colours. The model suggests LINE and SET2. Neither is agreed.

`HARDWARE.md` has the steps, and the tables to fill in.

**Next.** Record the results in `HARDWARE.md`, `SPEC.md` and issues #2 and #3. If the display passes, start solitaire (M3). If the late `HMOVE` fails, use a fallback from section 4 of the spec first. One of them shows only six tiles across, which would change the solitaire board, so solitaire waits for this test.
