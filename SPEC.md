# Sparrow 2600: Specification

Mahjong for the Atari 2600. Status: draft 3, 30 December 2026. Replaces `mahjong-2600-spec.md`.
Studio: Retroverse Studios.

Companion files:

- `tools/sparrow_reference.py`: the rules in working Python. The 6502 code must agree with it.
- `docs/sparrow-2600-mockup.png`: menu, solitaire and claim screens.

## 1. Summary

One cartridge, chosen from a menu:

1. **Solitaire:** clear a layered board by matching free pairs.
2. **Table game:** four seats. One to four people play, and the console fills the rest. Two rule sets: Beginner and Hong Kong.

The aim is to see how much the 6507 and TIA can do. No ARM, DPC+ or other coprocessor. The cartridge supplies only ROM and plain RAM.

### What is new in draft 3

- Named Sparrow 2600
- Full Hong Kong rules as well as Beginner
- Claiming discards: chow, pung, kong and win
- EASY, NORMAL and HARD computer players, and a hint for people
- 144-tile solitaire board, dealt by the console instead of stored in ROM
- Shared joystick, two joysticks, QuadTari and paddles
- On-screen calls, AtariVox speech, and an optional edition with recorded speech
- Two colours per tile row
- New cartridge format with 2K of RAM

### What is tested and what is not

| Item | Status |
|---|---|
| Hong Kong win check, scoring, claims, payments | Working in Python with tests |
| Computer players | Simulated in Python, 2,500 rounds per line-up |
| Solitaire deals | Generated and solved in Python |
| Tile readability | Mock-up only, not seen on a TV |
| Display kernel, paddle reading | Built in milestone 1. Correct in emulation. **The hardware tests come next** |
| RAM, ROM and 6507 speed figures | Estimates |
| Cartridge format on your hardware | Tested with the milestone 0 cartridge. Michael's report, 30 December 2026: "All passed." |

### Not in version 1

- Riichi, American, Taiwanese or tournament rules
- Betting, online play
- Four-way split hands on separate screens (everyone shares one TV)

### Prior art

*Solo Mah Jong* by Domeshtan (AtariAge, December 2021) is an existing 2600 homebrew that uses a keyboard controller and includes commented source: https://forums.atariage.com/topic/328102-solo-mah-jong-atari-2600/. Check its licence before reusing any code.

## 2. Mahjong in one page

For anyone new to the game, including whoever is writing the code.

- **Goal:** be first to hold four sets and a pair.
- **Chow** (also called chi): a run of three in one suit, such as 4-5-6 of dots.
- **Pung** (also called pon): three of the same tile.
- **Kong:** four of the same tile. It counts as one set, and you draw an extra tile.
- **Turn:** draw a tile, then discard one.
- **Direction:** play runs counter-clockwise, so the next player is the one on your **right**.

**Claiming a discard**

| Claim | Who may claim |
|---|---|
| Win | Anyone |
| Pung or kong | Anyone |
| Chow | Only the next player, meaning you can chow only from the player on your **left** |

- If several people claim, a win beats a pung or kong, which beats a chow. If two people can win, the one whose turn would come first gets it.
- The claimed set is laid face up and cannot be changed.
- The claimant then discards, and play continues **from the claimant's right**. Anyone passed over loses that turn.
- A kong claimant draws a replacement tile before discarding.
- A discard that completes a winning hand may be claimed by anyone, even if it completes a run.

## 3. Platform

| Item | Decision |
|---|---|
| Language | 6502 assembly, DASM |
| Cartridge | **E7 (M-Network): 16K ROM and 2K RAM** |
| TV formats | NTSC and PAL60. True PAL 50 Hz is optional |
| Emulator | Stella |

### 3.1 Why E7

The Superchip in draft 2 had 3 spare bytes, which cannot hold Hong Kong mode.

| Format | ROM | RAM | Notes |
|---|---|---|---|
| F6SC, F4SC | 16K, 32K | 128 bytes | Too little RAM |
| **E7** | 16K | 2K | Reported to work on Harmony, Harmony Encore, UnoCart and PlusCart |
| 3E | Up to 512K | Up to 32K | Reported problems on Harmony Encore |
| 3E+ | Up to 64K | Up to 32K | Reported on UnoCart and PlusCart, not on Harmony |

Source for the E7 and 3E+ reports: https://forums.atariage.com/topic/353882-which-bankswitching-should-i-use/

E7 is the most compatible choice with enough RAM. It costs us ROM, which is why solitaire boards are now generated. One compatibility list mentions an M-Network cartridge problem, and 2600+ support is unconfirmed, so milestone 0 tests the format before anything else is built. Results go in `HARDWARE.md`.

Found while building milestone 0:

- The studio's own *B3/S23* is an E7 cartridge that uses the RAM. Its manual records it running from a Harmony on a real 2600. It does not check every bank.
- Someone on AtariAge reported an E7 game that ran in Stella and locked up on a Harmony at the first bank switch (https://forums.atariage.com/topic/340351-issues-with-e7-style-bank-switching/). We have seen only a search extract, not the cause.
- The UnoCart firmware uses the same addresses as section 3.2.
- Michael ran the test cartridge and reported "All passed." E7 is confirmed.

### 3.2 E7 memory map

From the Stella source (`CartE7.hxx`):

| Address | Contents |
|---|---|
| `$1000-$17FF` | One of seven 2K ROM banks, or 1K RAM (write `$1000-$13FF`, read `$1400-$17FF`) |
| `$1800-$18FF` | Write port for the current 256-byte RAM bank |
| `$1900-$19FF` | Read port for the same bank |
| `$1A00-$1FFF` | Fixed ROM, always present (1.5K) |

| Access | Effect |
|---|---|
| `$1FE0` to `$1FE6` | Select 2K ROM bank 0 to 6 |
| `$1FE7` | Select the 1K RAM instead |
| `$1FE8` to `$1FEB` | Select 256-byte RAM bank 0 to 3 |

Rules:

- The read and write ports differ, so never use `INC`, `DEC`, `ASL` or similar on cartridge RAM.
- Reading a write address corrupts that byte.
- Only use the four 256-byte banks. Keep the 1K block free for later. This also makes a port to 3E+ easier.
- Switch banks by reading a hotspot, never by writing to it. The cartridge drives the data bus at those addresses, so a write would fight it.
- Keep one `LDA $FFE5` in the ROM. Stella and the UnoCart recognise E7 by a few byte patterns, and that is one of them.
- Leave the last byte of each 256-byte bank unused. 6502.ts, the emulator in the studio's web pages, cannot write it.
- Reach cartridge RAM only through macros, so that the ports can move in another edition.

## 4. Display

### 4.1 Grid

- 12 columns x 8 rows, pixel columns 32 to 127. That is 96 pixels, or 60% of the screen width.
- Each cell is 8 x 12 pixels: 7 x 10 for the glyph, the rest is gap.
- Each pixel row takes 2 scanlines. A cell row is 20 drawn scanlines plus 4 setup scanlines. Eight rows make 192.
- Game code writes glyph numbers into a 96-byte **screen buffer** in cartridge RAM. The kernel only draws that buffer.
- Black background, which also hides the HMOVE bars at the left edge.

### 4.2 Steady and Blend

| Mode | How it works | Result |
|---|---|---|
| **Steady** (default) | Even columns always on even scanlines, odd columns on odd scanlines | No flicker. Fine horizontal gaps |
| **Blend** | The same picture starts one scanline later on alternate frames | Gaps fill in, but the image shimmers |

### 4.3 Kernel design

- Player 0 and Player 1 each use three copies, medium spacing (`NUSIZ` = `%110`), so copies sit 32 pixels apart.
- Even scanlines: P0 draws columns 0, 4, 8 and P1 draws columns 2, 6, 10.
- Odd scanlines: both players move right 8 pixels and draw columns 1, 5, 9 and 3, 7, 11.
- Twelve zero-page pointers (24 bytes), read with `LDA (ptr),Y`.

**Safe windows for each graphics write** (cycle on which the store finishes):

| Write | Even line | Odd line | Suggested, even | Suggested, odd |
|---|---|---|---|---|
| 1: P0 first copy | before 33 | before 36 | early | early |
| 2: P1 first copy | before 38 | before 41 | early | early |
| 3: P0 second copy | 36 to 44 | 39 to 46 | 38 | 41 |
| 4: P1 second copy | 42 to 49 | 44 to 52 | 46 | 49 |
| 5: P0 third copy | 47 to 54 | 50 to 57 | 54 | 57 |
| 6: P1 third copy | 52 to 60 | 55 to 62 | 57 | 60 |

`LDA (ptr),Y` plus `STA` takes 8 cycles. Load write 6 into X beforehand so that it only needs a 3-cycle `STX`. The six graphics writes then use about 50 of the 76 cycles in a line.

**As built in milestone 1** (`src/kernel.inc`), the writes finish on cycles 14, 22, 37, 45, 53 and 56 of the even line, and 11, 19, 40, 48, 56 and 59 of the odd line.

**Moving 8 pixels each way.** A normal HMOVE can move 8 right but only 7 left, so use two kinds:

1. At the start of the odd line, strobe HMOVE normally with `HMP0` and `HMP1` set to `$80` (8 right).
2. At the end of the odd line, strobe HMOVE so that it finishes on cycle 73 or 74 with `HMP0` and `HMP1` set to `$00`. A late HMOVE shifts motion by 8 pixels left, which returns both players to the start.
3. Do not change the HM registers within about 24 cycles of either strobe.

As built, the strobes finish on cycles 3 and 73. The even line sets the HM registers on 61 and 65, and the odd line clears them on 29. The studio's Atari Lab Kit moves its sprites the same way.

**Risk:** late HMOVE is the part most likely to vary between console revisions, clones and emulators. Test it on real hardware first.

**Fallbacks, in order:**

1. Draw only even columns on one frame and odd columns on the next. This needs no HMOVE inside the kernel, but flickers heavily.
2. Drop to a steady 48-pixel display of six tiles per row, and scroll or page the board.

**Row setup (4 scanlines, 304 cycles):** loading 12 pointers takes about 216 cycles unrolled (`LDY buffer,X`, then low and high bytes from tables). The rest covers colours, the row offset and clearing the graphics registers.

**Page crossing:** every glyph must sit entirely within one page, or `LDA (ptr),Y` takes an extra cycle and breaks the timing. That allows 25 ten-byte glyphs per page. Have DASM fail the build if a glyph crosses a page.

### 4.4 Two colours per row

Each cell row has an upper colour (pixel rows 0 to 4) and a lower colour (rows 5 to 9). On number tiles the digit and the suit mark then differ. Winds and dragons use all the rows, so their letters change colour halfway down.

**Changed in milestone 1.** The plan was to split the row loop in two and change colour once between them, because a colour for every row of dots might leave no time for the paddle. Both fit. Each row of dots takes its colour from an 11-byte table, called a style, and each cell row has a pointer to its style. Two colours is one kind of style. There can be others, such as a different split for letters.

Milestone 2 has five sets of colours to choose from, in `tools/m2_screens.py`. In 6502.ts's palettes the blue text of milestone 1 has a contrast of about 4 to 1 with black, against 14 to 1 for the white, so the others use lighter text. The last is high contrast: everything in the brightest white.

**Budget per pair of scanlines (152 cycles):** graphics about 100, HMOVE and its registers about 22, loop and sync about 8. That leaves about 22 cycles.

As built: graphics 100, colours 13, HMOVE and its registers 18, paddle 11, loop 5. That is 147, so 5 cycles are left. Anything new inside the loop has to replace something.

### 4.5 Tiles

34 types with four of each, plus four flowers and four seasons: 144 tiles.

| Tile number | Tiles | Drawn as |
|---|---|---|
| 0 to 8 | Dots 1 to 9 | Digit above three small marks |
| 9 to 17 | Bamboo 1 to 9 | Digit above two wide marks |
| 18 to 26 | Characters 1 to 9 | Digit above a solid bar |
| 27 to 30 | East, South, West, North | Tall letter |
| 31, 32 | Red, Green dragon | Tall letter |
| 33 | White dragon | Empty frame |
| 34 to 37 | Flowers 1 to 4 | Digit above a chequer pattern |
| 38 to 41 | Seasons 1 to 4 | Digit above a small hill |

Examples (5 of dots, 5 of bamboo, 5 of characters, East, flower 2, season 2):

```
.#####.   .#####.   .#####.   .#####.   .####..   .####..
.#.....   .#.....   .#.....   .#.....   .....#.   .....#.
.####..   .####..   .####..   .#.....   ..###..   ..###..
.....#.   .....#.   .....#.   .####..   .#.....   .#.....
.####..   .####..   .####..   .####..   .#####.   .#####.
.......   .......   .......   .#.....   .......   .......
#..#..#   .##.##.   #######   .#.....   #.#.#.#   ..###..
#..#..#   .##.##.   .......   .#####.   .#.#.#.   .#####.
.......   .......   .......   .......   .......   .......
.......   .......   .......   .......   .......   .......
```

- **Dots and bamboo changed places** on 31 December 2026. Michael saw that the wide marks looked more like bamboo and the small ones more like dots. The mock-up still shows them the old way round.
- **Accessibility.** Nothing depends on colour. Any two tiles must differ in shape, and a test checks it, so the game works in black and white. The COLOUR option in the menu (section 5) has a high-contrast choice.
- **No frames around tiles.** They were unreadable in the first mock-up.
- **Name the selected tile in words** on the bottom row. Every name fits 12 characters.
- **Raised tiles** (solitaire) use a second glyph set. Milestone 2 has four to choose from: a line in row 9, corners in row 9, a shadow down the right side and along the bottom, and a lit block with the figure cut out.
- **Cursor:** blink the tile by swapping its glyph with a blank about every 16 frames.

Glyphs: 42 tiles, 42 raised tiles, 36 letters and digits, and a few symbols. About 126 glyphs at 25 per page is six pages, or 1.5K, plus 252 bytes of pointer tables.

## 5. Menu

```
SPARROW 2600
GAME   TABLE     SOLO, TABLE
RULES HONG K     BEGIN, HONG K
PEOPLE     1     1 to 4
INPUT SHARED     SHARED, STICKS, QUAD, PADDLE
LEVEL NORMAL     EASY, NORMAL, HARD
MORE
START
```

MORE opens a second page:

| Option | Values | Default |
|---|---|---|
| MINIMUM | 0, 1 or 3 faan to win (Hong Kong only) | 0 |
| LENGTH | 1 or 4 rounds (Hong Kong only) | 1 |
| BOARD | SHORT, FULL (solitaire only) | FULL |
| SOUND | OFF, ON, VOX (AtariVox) | ON |
| VIEW | STEADY, BLEND | STEADY |
| COLOUR | NORMAL, HIGH (all white on black) | NORMAL |

- Hide options that do not apply. STICKS allows at most two people.
- Do not use the TV Type switch for options, because it is a momentary Pause button on the 7800.
- RESET returns to the menu.

## 6. Solitaire

### 6.1 Boards

| Board | Layers | Tiles |
|---|---|---|
| SHORT | 12 x 6, then 8 x 4 | 104 |
| FULL | 12 x 6, 10 x 4, 6 x 4, 4 x 2 | 144 |

Upper layers are centred. Exact positions are in `LAYOUTS` in `tools/sparrow_reference.py`. Only the top tile in each position is drawn.

### 6.2 Rules

- A tile is **free** if nothing is on top and its left or right neighbour in the same layer is missing.
- Remove two free tiles of the same type. Any flower matches any flower, and any season matches any season.
- **Win:** the board is empty. **Stuck:** no free pairs remain, so offer UNDO, RETRY or MENU.

### 6.3 Dealing on the 6507

With 2K of RAM, the console can deal its own boards, so there is no fixed list and no ROM cost.

1. Start with the full layout. Repeatedly remove two random free positions and note them as a pair.
2. If fewer than two positions are free before the board is empty, start again. This is rare.
3. Give each noted pair a tile type. The result can always be cleared.

LEVEL sets how the types are assigned. "Random play" means the share of boards cleared by random legal moves, over 2,500 boards each:

| LEVEL (FULL board) | Assignment | Random play clears |
|---|---|---|
| EASY | Both pairs of a type come off close together | 45% |
| NORMAL | Random | 31% |
| HARD | The two pairs of a type come off far apart | 18% |

On the SHORT board these methods made no clear difference (49% to 56%), so hide LEVEL there.

**Speed:** about 72 scans of 144 positions, which I estimate at two to three seconds spread over frames. Show `SHUFFLING` with an animation.

### 6.4 Controls and screen

| Input | Action |
|---|---|
| Joystick | Move to the next remaining position |
| Fire | Select, match or cancel |
| Hold fire about 1 second | Undo, back to the start of the game |

Row 0 shows tiles left and available matches. Rows 1 to 6 show the board. Row 7 names the tile under the cursor. Solitaire needs a joystick, because paddles move in only one direction.

## 7. Table game

There are always four seats. Seats run counter-clockwise: East, South, West, North.

### 7.1 The two rule sets

| | BEGIN | HONG K |
|---|---|---|
| Tiles | 136, no flowers | 144 |
| Your turn | Draw, or take the last discard freely | Draw |
| Claims out of turn | Winning only | Win, pung, kong, and chow by the next player |
| Claimed sets | Stay hidden in your hand | Laid face up |
| Kongs | No | Yes |
| Winning | Always declared by the console | The console offers it, and you may pass |
| Scoring | Simple points | Faan |
| Match | Four hands | One or four rounds |

BEGIN is our own simplification for learning. Its scoring and the take-a-discard rule are in the reference file, but BEGIN rounds were last simulated in draft 2, without HARD. HONG K follows Hong Kong Old Style, with the house choices in section 7.6.

### 7.2 BEGIN scoring

| Condition | Points |
|---|---|
| Any win | 1 |
| Drew the winning tile from the wall | +1 |
| All sets are three of a kind | +1 |
| One suit plus winds or dragons | +1 |
| One suit only | +3 (replaces the +1 above) |

You may not discard a tile of the type you just took on the same turn.

### 7.3 HONG K play

- Each player gets 13 tiles. The dealer (East) starts by drawing.
- **Flowers and seasons** are set aside at once and replaced from the back of the wall.
- **Concealed kong:** four matching tiles in your hand, declared on your turn.
- **Added kong:** add the fourth tile, drawn yourself, to a pung you laid down. Another player may win on that tile (robbing the kong).
- Every kong draws a replacement from the back of the wall.
- The hand ends with no winner when the wall is empty.
- **Dealer:** stays if the dealer wins or nobody wins. Otherwise it passes to the right.
- When the deal returns to the first dealer, the round wind moves on: East, South, West, North.

### 7.4 HONG K scoring

A hand is worth the total of every line that applies, capped at 10 faan.

| Pattern | Faan |
|---|---|
| Common Hand: all four sets are chows | 1 |
| All Triplets: all four sets are pungs or kongs | 3 |
| Mixed One Suit: one suit plus winds or dragons | 3 |
| All One Suit | 7 |
| Pung or kong of a dragon | 1 each |
| Small Dragons: two dragon pungs and a pair of the third | +3 |
| Great Dragons: three dragon pungs | +5 |
| Pung or kong of your seat wind | 1 |
| Pung or kong of the round wind | 1 |
| Small Winds: three wind pungs and a pair of the fourth | 6 |
| Mixed Orphans: triplets of only 1s, 9s, winds and dragons | +1 |
| Seven Pairs | 4 |
| Concealed: no sets claimed from others | 1 |
| Self Draw | 1 |
| No flowers or seasons | 1 |
| Own flower, own season | 1 each |
| All four flowers, or all four seasons | 2 each |
| Last tile, kong replacement, robbed kong | 1 each |

Limit hands, 10 faan each: Thirteen Orphans, Nine Gates, All Honours, Orphans (only 1s and 9s), Self Triplets, Great Winds, All Kongs.

| Faan | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Points | 1 | 2 | 4 | 8 | 16 | 24 | 32 | 48 | 64 | 96 | 128 |

**Payment**

- **Won on a discard:** the discarder pays double the points, and the other two pay the points.
- **Self-drawn:** all three pay double.
- Scores are signed 16-bit and always total zero.

After a win, list each scoring line on screen. It is the best way for people to learn the hands.

Scoring source: https://en.wikipedia.org/wiki/Hong_Kong_mahjong_scoring_rules

### 7.5 Win check

Keep a count of each tile type and check one suit at a time, using nine bytes of scratch RAM.

- **Suit total divided by 3, remainder 0:** the suit must be all sets.
- **Remainder 2:** the suit must hold the pair. Try each type that has at least two.
- **Remainder 1:** not a win.
- **All sets?** Go from 1 to 9. For each rank, `r = count mod 3`. Subtract `r` from each of the next two ranks. If either goes below zero, or this runs past 9, fail.
- **Winds and dragons:** each count must be 0, 2 or 3.
- Exactly one pair is allowed in the whole hand.
- **Special hands:** test Seven Pairs and Thirteen Orphans separately, only when no sets are laid down.
- Laid-down sets are already complete, so check only the hidden tiles.

**Common Hand** needs one more pass: the same method, but treating every tile as part of a run. A hand such as 111-222-333 can be read as pungs or as runs, so test All Triplets and Common Hand separately.

**Test results:** the basic check finds 13,259 winning hands among all 118,800 one-suit hands, matching a separate brute-force check. Seventeen scoring examples are in `self_test()`.

### 7.6 House choices

Hong Kong rules vary between tables. These are our settings, and all are easy to change:

- Limit of 10 faan, with the half-step points table above
- Minimum of 0 faan by default. Many tables use 3
- No reserved dead wall. Replacements come from the back, and play continues to the last tile
- Seven Pairs must be seven different pairs, and does not also count as Concealed
- One winner per discard

### 7.7 Asking for claims

**One person playing.** After a computer discard, the console asks only when you can legally claim. For example: `CHOW PUNG NO`. There is nobody to give information away to.

**Two or more people.** Prompting only the people who can claim would reveal their hands. Instead:

1. After **every** discard, show it in the discard row and open a claim window of about 3 seconds.
2. Anyone may press fire. With a shared joystick, whoever claims picks their seat number.
3. The screen blanks, then shows only that person their legal claims, with NO as an option.
4. Settle competing claims by the priority order in section 2.
5. If nobody presses, play moves on. Pressing without a legal claim costs nothing.

To help people remember, end each turn with a short private **WATCH** line showing tiles they could pung or win with.

### 7.8 Turn flow

```
DRAW       set aside flowers, take replacements
  |        win? -> offer it
KONG?      if one is possible, offer it, then draw again
  |
DISCARD    choose a tile
  |
CLAIMS     win, then pung or kong, then chow
  |          win          -> END OF HAND
  |          kong         -> claimant draws a replacement -> DISCARD
  |          pung or chow -> claimant -> DISCARD
  |
           wall empty? -> END OF HAND, no winner
  |
           player on the right -> DRAW
```

When two or more people play, put a HANDOVER before showing any hand: blank screen, `PLAYER 2`, `PRESS FIRE`. Clear the hand from the screen buffer first.

### 7.9 Screen

```
E1 SOUTH  63     round and hand, your seat, tiles left
C1 DISCARDS      last action, C for computer, P for person
............     last 12 discards, newest on the right
............     your laid-down sets
CHOW PUNG NO     prompt
  .......  T     hand, then T for table view
  ...... . ?     hand, the new tile, then ? for a hint
1 DOTS           name of the tile under the cursor
```

- **T, table view:** two rows per seat, showing wind, score and laid-down sets.
- **? , hint:** see section 7.11.
- Show a kong as three tiles with the raised underline.

### 7.10 Computer players

They never look at hidden hands or the wall.

| Level | Discards | Claims |
|---|---|---|
| EASY | Lowest tile score | Wins only, and no kongs |
| NORMAL | Lowest tile score | Every pung and kong. Chows only after another set is laid down |
| HARD | Keeps closest to winning. Ties go to the tile score and how many useful tiles are still unseen | Only if it brings the hand closer to winning |

**Tile score:**

| For the tile being scored | Points |
|---|---|
| Hand holds two of this type | 4 |
| Hand holds three or four of this type | 12 |
| Each side with the next rank present (same suit) | +2 |
| Each side with the rank two away present (same suit) | +1 |
| The tile is part of a complete run | +6 |

**HARD** works out how many tiles each possible discard leaves the hand from winning (`distance()` in the reference file).

In BEGIN, NORMAL and HARD take the last discard if it completes a set. EASY always draws.

**Results in HONG K,** 2,500 rounds each, minimum 0 faan:

| Seats | Wins | No winner |
|---|---|---|
| Four NORMAL | About 25% each | 0% |
| One NORMAL against three EASY | NORMAL 47%, others about 13% | 13% |
| One HARD against three NORMAL | HARD 40%, others about 20% | 0% |
| Four EASY | About 17% each | 31% |

**A 3 faan minimum does not suit them yet.** They race to finish rather than build valuable hands, so 37% of four-HARD rounds had no winner and HARD had no advantage over NORMAL. Teaching HARD to aim for All Triplets or Mixed One Suit is a good later project.

**Cost for HARD:** a typical discard needs about 150 search steps, and the worst seen was about 1,260. At roughly 150 cycles a step and 4,000 free cycles a frame, that is about 6 frames typically and under a second at worst. Store the search on a list in cartridge RAM, not the 6507 stack. Spread it over frames so that the picture never drops.

### 7.11 Hint

Run the HARD choice on the person's own hand and blink the suggested discard. During a claim prompt, suggest whether to claim. It uses the same code as the computer player, so it costs very little ROM.

## 8. Controllers

| INPUT | People | Notes |
|---|---|---|
| SHARED | 1 to 4 | One joystick, passed around |
| STICKS | 1 or 2 | Two joysticks. The console plays the other two seats |
| QUAD | 1 to 4 | QuadTari with four joysticks |
| PADDLE | 1 to 4 | Two pairs of paddles |

Everyone still shares one TV, so hands are shown privately whatever the controllers. Separate buttons mainly make **claiming** better, because anyone can press their own.

### 8.1 Two joysticks

Seat the two people opposite each other. Read them with `SWCHA`, `INPT4` and `INPT5`.

### 8.2 QuadTari

- With `VBLANK` bit 7 clear, read players 1 and 2. With it set, read players 3 and 4.
- Wait at least one full scanline after changing the bit before reading.
- Players 1 and 3 share the left port. Players 2 and 4 share the right.
- Read one pair during overscan and the other during vertical blank.
- It is reported to work on the 7800 in 2600 mode but **not on the RetroN 77**.
- Three joysticks and an AtariVox are possible, but the AtariVox needs its own handling. Leave it until the basics work.

Developer guide: https://www.bitethechili.com/quadtari/

### 8.3 Paddles

Paddles suit this game, because choosing from a hand is a left and right movement. Two pairs give four players without a QuadTari.

- **Buttons:** `SWCHA` bits 7, 6, 3 and 2. These are cheap to read, so all four people can claim at any time.
- **Position:** `INPT0` to `INPT3`. Read only the active player's paddle.
- **How a position is read:** hold the ports at ground with `VBLANK` bit 7, release them, then count scanlines until the input goes high. The count is the position.
- That means checking the input inside the kernel, at about 9 cycles per pair of lines. The budget in section 4.4 has about 22 spare.
- **As built in milestone 1:** the check takes 11 cycles, on the even line of each pair, 80 times down the picture. It counts the pairs after the input goes high, so a position is 0 to 80. It uses `ADC`, not a branch, so it takes the same time whatever it reads.
- **Expect half a turn.** 6502.ts takes a full turn to be 380 lines, and the picture is 192, so the count reaches 80 with the paddle about centred and the rest of the turn does nothing. That is still more than 6 steps for each of 12 columns. A real paddle has to confirm it, and show how much it jitters.
- **Fallback:** check only in the gaps between cell rows and treat the paddle as left, centre or right to scroll the cursor.
- Smooth the reading so that the cursor does not jitter.
- In menus, turn to choose a line and press to change it.
- The QuadTari carries paddle buttons but not their positions, so PADDLE and QUAD cannot be combined.

## 9. Sound and speech

### 9.1 Calls on screen (always)

Every call appears in large text, such as `C2 PUNG`, with its own short sound. The game must be fully playable without any speech. Use a sparrow chirp for the title and for claims.

### 9.2 AtariVox

- Plug into the right port. That leaves the left port for one joystick or one pair of paddles.
- Phrases: Chow, Pung, Kong, Mahjong, player names (East, South, West, North).
- Each phrase should take only a few dozen bytes.
- It can also save high scores. The menu setting is VOX.

### 9.3 Speech without an AtariVox

Berzerk: Voice Enhanced (2002) showed that recorded speech works on a plain 2600. The volume register is changed thousands of times a second to play a 4-bit recording.

| | Recorded clips | Software voice |
|---|---|---|
| Sounds like | A real voice | A 1980s robot |
| ROM | About 4K per second at 7.8 kHz | About 1.2K, plus 25 to 30 bytes per second |
| Screen | Blank while it plays | Blank, or a simple picture |
| Fits in the 16K cartridge | No, only a clip or two | Yes, probably |
| Rights | Your own recordings, so clear | Needs permission, see below |

- **Recorded clips are the choice,** in a separate larger **Voice Edition** (section 9.4).
- **Software voice:** SAM2600 (https://github.com/rossumur/SAM2600) needs 33 bytes of RAM. I found no licence in its repository, and it is based on S.A.M. from 1982, whose C port is described there as abandonware. Ask the author before using it, or write our own.
- **Keep sync running** during clips. Send normal vertical sync every 262 lines so that the TV holds its picture. Players of the 2023 Berzerk release reported picture jumps on some 7800s, no voices on one modded 7800, and missing voices through a RetroTINK (https://forums.atariage.com/topic/358762-berzerk-enhanced-edition-issues/). Test this on the modded 7800 early.

### 9.4 Voice Edition (optional, last)

- Same game, with six to eight recorded clips: Chow, Pung, Kong, Mahjong, Your Turn, Sparrow.
- About 4 seconds in total is 16K of samples, so it needs at least 32K of ROM.
- First candidate format: 3E+ with 64K. It is reported on UnoCart and PlusCart but not Harmony, so the 16K game stays the main release.
- Record at 7.8 kHz mono, then convert to 4 bits, two samples per byte, with a Python tool. Play one sample every two scanlines.

## 10. Memory

### 10.1 Cartridge RAM (four 256-byte banks)

| Bank | Contents | Bytes |
|---|---|---|
| 0 | Screen buffer 96, hands 56, laid-down sets 16, flowers 4, scores 8, seen tiles 34, game state 32 | 246 |
| 1 | Shuffled wall 144, discards 92 | 236 |
| 2 | Computer player work area, or solitaire undo list | up to 232 |
| 3 | Solitaire board | 144 |

- The kernel needs bank 0, so always select it before drawing.
- The wall is now a real shuffled list. Draw from the front, and take replacements from the back.
- Solitaire marks removed tiles with a flag bit so that undo can restore them.

### 10.2 RIOT RAM (128 bytes)

| Use | Bytes |
|---|---|
| Kernel pointers | 24 |
| Kernel temporaries | 6 |
| Input, cursor, random numbers, sound, game variables | 40 |
| Speech | 8 |
| Stack | 16 |
| **Used** | **94** |
| **Spare** | **34** |

### 10.3 ROM

| Bank | Contents |
|---|---|
| Fixed 1.5K | Startup, bank switching, kernel loop, input, sound, frame timing |
| 0 | Glyphs and pointer tables |
| 1 | Title, menus, text |
| 2 | Solitaire, including the dealer |
| 3 | Table game flow and claims |
| 4 | Win check and faan scoring |
| 5 | Computer players and hint |
| 6 | AtariVox, music, spare |

Kernel code, bank 0 glyphs and RAM bank 0 are all visible at once, which is what the kernel needs. Keep the reset vector in the fixed area.

## 11. Project layout

```
sparrow-2600/
  README.md, AI-USE.md, JOURNAL.md, HARDWARE.md, CLAUDE.md, LICENSE
  SPEC.md
  Makefile
  src/        main, kernel, menu, solitaire, table, claims, wincheck, score, players, input, sound
  gen/        generated files: glyphs.asm, strings.asm
  tools/      glyphs.py, sparrow_reference.py
  tests/      Python tests
  docs/       landing page and mock-up, published by GitHub Pages
```

- `make` builds NTSC and PAL60 ROMs. `make test` runs all tests.
- Run 6502 routines in a simulator such as `py65` and compare them with `tools/sparrow_reference.py`.
- Draw glyphs as text art, as in section 4.5.
- Fail the build if a glyph crosses a page.

## 12. Milestones

Do not build game logic until M0 and M1 have been checked on real hardware.

### M0: Cartridge check

- [x] Small E7 ROM that fills and checks all four 256-byte RAM banks and all ROM banks, and shows pass or fail
- [x] Run on Harmony Encore, original Harmony if available, UnoCart, PlusCart, RetroN 77 and 2600+ (reported as "All passed", not machine by machine)
- [x] Format confirmed, or a new choice recorded

### M1: Display

- [x] 12 x 8 grid showing all tiles and text, in Steady and Blend
- [x] Two colours per row
- [x] Second build that also reads one paddle
- [ ] Stable 262 scanlines, checked on a real 7800 and a 2600 Jr
- [ ] Decisions recorded: kernel, colours, paddle method

### M2: Tiles

- [ ] Someone new to the tiles names at least 38 of 42 correctly from normal viewing distance
- [ ] Marker for raised tiles chosen, and colours chosen for NTSC and PAL60

### M3: Solitaire

- [ ] Console deals both boards, and every deal replays to an empty board in an automated test
- [ ] Matching, undo, win and stuck logic
- [ ] First playable release

### M4: Beginner table, one person

- [ ] Win check agrees with the reference on at least 10,000 hands
- [ ] EASY and NORMAL make the same choices as the reference
- [ ] 1,000 computer-only rounds run without errors, with all tiles accounted for

### M5: Hong Kong table, one person

- [ ] Claims, kongs, flowers, dealer and rounds
- [ ] Faan totals agree with the reference on at least 10,000 winning hands
- [ ] HARD and the hint
- [ ] Winning hands list every scoring line

### M6: More people

- [ ] SHARED, STICKS, QUAD and PADDLE
- [ ] Claim window and WATCH line
- [ ] No hidden hand appears during a handover, claim window or computer turn, checked frame by frame

### M7: Finish

- [ ] Sounds, title, AtariVox, high scores
- [ ] Hardware tests and a short markdown manual

### M8: Voice Edition (optional)

- [ ] One clip playing with a stable picture on the modded 7800 and a 2600
- [ ] Larger cartridge format chosen and tested

## 13. Hardware tests

| Console | Cart | Why |
|---|---|---|
| Modded 7800 (PAL) | Harmony Encore | Main machine, and the speech risk |
| 2600 Jr (PAL) | PlusCart | Late TIA, late HMOVE check |
| Four switch or six switch | UnoCart | Older TIA |
| RetroN 77 | SD card or flash cart | Emulation based. Paddles, not QuadTari |
| 2600+ | Whichever cart it accepts | E7 support to be confirmed |

On each: steady picture, tile alignment in both views, cartridge RAM, every controller that console supports, and one full game.

## 14. Open questions

1. Does E7 run on every flash cart and console here? **Yes, 30 December 2026: "All passed."** (M0)
2. Can the kernel do two colours and paddles together? **Yes in emulation.** Real consoles next. (M1)
3. Is 16K enough for everything in section 10.3?
4. Is a 3-second claim window right, and is the WATCH line helpful or too much?
5. Should HARD learn to build valuable hands for the 3 faan game?
6. Should the claim be called CHOW or CHI on screen?
7. Licence for the project. **Answered 30 December 2026: MIT.**
