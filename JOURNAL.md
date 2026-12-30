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

**Next.** Michael's review, then the public repo, the web address and an issue for each milestone. After that, milestone 0.
