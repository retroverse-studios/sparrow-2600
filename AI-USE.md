# How AI was used to make Sparrow 2600

Some people in the Atari 2600 scene would rather not play or support games made with AI. This page is here so they can decide with the facts in front of them. It will be updated as the game is built.

## Where the project is

The project has a specification, the rules in Python, a mock-up of three screens, a web page, and three small test cartridges. One checks the cartridge format, one draws the tiles and text, and one is a quiz about the tiles. There is no game to play yet.

## What generative AI models did

- **Specification.** Wrote [`SPEC.md`](SPEC.md) through three drafts, including the display method, the memory plan, the cartridge format, the Beginner rules and the milestones.
- **Code.** Wrote the rules, scoring, computer players and solitaire dealer in [`tools/sparrow_reference.py`](tools/sparrow_reference.py), and the 6502 assembly of the three test cartridges, [`src/m0_e7check.asm`](src/m0_e7check.asm), [`src/m1_display.asm`](src/m1_display.asm) and [`src/m2_tiles.asm`](src/m2_tiles.asm). The last two share the display code the game will use, [`src/kernel.inc`](src/kernel.inc). There is no game code yet.
- **Tests.** Wrote the checks described below.
- **Art.** Designed the tiles in the spec, drew them and the letters in [`tools/glyphs.py`](tools/glyphs.py), and made the mock-up.
- **Text and site.** Wrote the README, the journal, this page and the [landing page](https://sparrow-2600.retroverse.studio/).
- **Research.** Looked up the Hong Kong rules, earlier games, controllers and cartridge formats. The sources are linked in the spec.
- **Sound.** None yet.

More than one model may be used as the work goes on.

## What I did

I asked whether mahjong could work on a 2600, and for one cartridge with a choice of solitaire or a game for several people passing a joystick. I suggested the high-resolution picture over about 60% of the screen. I asked for computer players, for more than one set of rules, and for recorded speech like the *Berzerk* hack for people without an AtariVox. I also asked for the QuadTari, two joysticks and paddles. I chose Hong Kong rules and the name Sparrow 2600, and I set the aim: to see how much the 6507 and the TIA can do.

I tried the tile test and had the marks for dots and bamboo changed over, because each looked like the other. For accessibility, I also asked for a high-contrast choice, and for tiles that work in black and white.

I approve each milestone before the next one starts.

I am a long-time watcher of the 2600 scene who makes things with AI. I am not an expert on this machine, and I am a beginner at mahjong.

## The song

*Pull Up a Chair*, the song on the game's page, is not in the cartridge. Generative AI models wrote its words, from the game's README and specification, and made its music and singing. Michael Borck picked it by ear from three takes. [How the song was made](https://third-voice.retroverse.studio/making-of.html) is told in the Third Voice project, which keeps a song for each game.

## What AI did not make

- Mahjong, and the Hong Kong rules and scoring, which players worked out over many years.
- [*Solo Mah Jong*](https://forums.atariage.com/topic/328102-solo-mah-jong-atari-2600/) by Domeshtan, an earlier 2600 game. No code from it is used.
- The ways of drawing on this machine that the 2600 scene's programmers worked out, and the reports from AtariAge members that the cartridge choice rests on.
- The [DASM](https://dasm-assembler.github.io/) assembler and the [Stella](https://stella-emu.github.io/) emulator, which the game will be built and run with.

## How the work is checked

- There is no game to play yet. I run the test cartridges on real consoles. The first one passed. [`HARDWARE.md`](HARDWARE.md) has the results as they come in. When there is a game, I will play it in Stella, in the browser, and from a Harmony cartridge on a real Atari 2600, early in the build and again when it is finished. I also have an UnoCart and a Wi-Fi cartridge and plan to test on those.
- I check the work by playing it. I do not review the code line by line; the automated checks below do that job.
- `make test` runs the first test cartridge in a cycle-exact model of the 6507, from random power-on states, for both TV formats. It also runs it on 17 cartridges broken on purpose, each with one fault, and expects it to report that fault. Every frame must be 262 TV lines.
- It runs the display test in the same model, and checks every byte sent to the picture against the drawings in `tools/glyphs.py`, and the cycle it arrives on. It also turns a pretend paddle.
- It plays the tile quiz from start to finish four times, with different answers, and checks each screen the same way. That shows the quiz works. Whether people can read the tiles is for people to say.
- `make test` also checks the Python rules. It tries all 118,800 one-suit hands and expects 13,259 wins, scores 17 example hands, checks payments and claims, and replays 60 solitaire deals to an empty board. It also plays 40 simulated rounds, in which no tile may go missing and the scores must total zero.
- The display timing, memory and speed figures in the spec are worked out on paper. Milestone 1 has tested the display timing in emulation. Real consoles come next.

Mistakes may remain. If you find one, please [open an issue](https://github.com/retroverse-studios/sparrow-2600/issues) or send a pull request.

## The project history

Commits made with a model's help carry a co-author line that names it, starting with the first. The planning before that commit was also done with AI. Treat the whole of *Sparrow 2600* as made with AI help.
