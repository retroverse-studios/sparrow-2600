#!/usr/bin/env python3
"""Sparrow 2600: reference rules in Python.

The 6502 code must agree with this file. Run it to test the rules:

    python3 tools/sparrow_reference.py            quick checks
    python3 tools/sparrow_reference.py --sim 500  checks, then simulated rounds

Tiles: 0-8 dots, 9-17 bamboo, 18-26 characters, 27-30 E S W N,
31 red, 32 green, 33 white, 34-37 flowers, 38-41 seasons.
A hand is a list of 34 counts. A meld is (kind, tile), where tile is the
lowest tile of a chow.
"""
import argparse
import itertools
import random
from functools import lru_cache

CHOW, PUNG, KONG, CKONG = "chow", "pung", "kong", "concealed kong"
LIMIT = 10
POINTS = [1, 2, 4, 8, 16, 24, 32, 48, 64, 96, 128]
TERMINALS = [0, 8, 9, 17, 18, 26]
ORPHANS = TERMINALS + list(range(27, 34))


# ---------------------------------------------------------------- winning
def all_sets(counts, chows_only=False):
    """True if nine rank counts split fully into sets."""
    c = list(counts) + [0, 0]
    for i in range(9):
        r = c[i] if chows_only else c[i] % 3
        if c[i + 1] < r or c[i + 2] < r:
            return False
        c[i + 1] -= r
        c[i + 2] -= r
    return c[9] == 0 and c[10] == 0


def check_suit(counts, chows_only=False):
    """Pairs used (0 or 1), or None if the suit cannot win."""
    remainder = sum(counts) % 3
    if remainder == 0:
        return 0 if all_sets(counts, chows_only) else None
    if remainder == 1:
        return None
    for i in range(9):
        if counts[i] >= 2:
            trial = list(counts)
            trial[i] -= 2
            if all_sets(trial, chows_only):
                return 1
    return None


def standard_win(hand, chows_only=False):
    """Concealed tiles split into sets and exactly one pair."""
    pairs = 0
    for s in range(3):
        result = check_suit(hand[s * 9:s * 9 + 9], chows_only)
        if result is None:
            return False
        pairs += result
    for c in hand[27:]:
        if c in (1, 4) or (chows_only and c == 3):
            return False
        pairs += c == 2
    return pairs == 1


def seven_pairs(hand, melds):
    return not melds and sorted(c for c in hand if c) == [2] * 7


def thirteen_orphans(hand, melds):
    return (not melds and all(hand[t] for t in ORPHANS)
            and sum(hand[t] for t in ORPHANS) == 14)


def is_win(hand, melds=()):
    return (standard_win(hand) or seven_pairs(hand, melds)
            or thirteen_orphans(hand, melds))


# ---------------------------------------------------------------- scoring
def faan(hand, melds, seat, rnd, flowers=(), self_draw=False, win_tile=None,
         last_tile=False, kong_draw=False, robbed=False):
    """Return (faan capped at LIMIT, list of names). seat, rnd: 0-3 = E S W N."""
    if not is_win(hand, melds):
        raise ValueError("not a winning hand")
    names = []

    def add(name, value):
        names.append((name, value))

    total = list(hand)
    for kind, t in melds:
        if kind == CHOW:
            for k in range(3):
                total[t + k] += 1
        else:
            total[t] += 3
    exposed = [m for m in melds if m[0] != CKONG]
    standard = standard_win(hand)
    suits = {t // 9 for t in range(27) if total[t]}
    honours = any(total[27:])

    if thirteen_orphans(hand, melds):
        add("Thirteen Orphans", LIMIT)
    elif not suits:
        add("All Honours", LIMIT)
    elif len(suits) == 1:
        add("Mixed One Suit", 3) if honours else add("All One Suit", 7)

    if standard:
        triplets = (all(m[0] != CHOW for m in melds)
                    and all(c in (0, 2, 3) for c in hand)
                    and sum(c == 2 for c in hand) == 1)
        chows = (all(m[0] == CHOW for m in melds)
                 and standard_win(hand, chows_only=True))
        if chows:
            add("Common Hand", 1)
        if triplets:
            add("All Triplets", 3)
            used = {t for t in range(34) if total[t]}
            if used <= set(TERMINALS):
                add("Orphans", LIMIT)
            elif used <= set(ORPHANS) and suits:
                add("Mixed Orphans", 1)
            if not exposed and (self_draw or hand[win_tile] == 2):
                add("Self Triplets", LIMIT)
        if sum(m[0] in (KONG, CKONG) for m in melds) == 4:
            add("All Kongs", LIMIT)
        dragons = sum(total[t] >= 3 for t in (31, 32, 33))
        if dragons:
            add("Dragons", dragons)
        if dragons == 3:
            add("Great Dragons", 5)
        elif dragons == 2 and any(total[t] == 2 for t in (31, 32, 33)):
            add("Small Dragons", 3)
        winds = sum(total[t] >= 3 for t in range(27, 31))
        if winds == 4:
            add("Great Winds", LIMIT)
        elif winds == 3 and any(total[t] == 2 for t in range(27, 31)):
            add("Small Winds", 6)
        if total[27 + seat] >= 3:
            add("Seat Wind", 1)
        if total[27 + rnd] >= 3:
            add("Round Wind", 1)
        if not melds and len(suits) == 1 and not honours:
            s = min(suits) * 9
            need = [3, 1, 1, 1, 1, 1, 1, 1, 3]
            if all(hand[s + i] >= need[i] for i in range(9)):
                add("Nine Gates", LIMIT)
        if not exposed:
            add("Concealed", 1)
    elif seven_pairs(hand, melds):
        add("Seven Pairs", 4)

    if self_draw:
        add("Self Draw", 1)
    if not flowers:
        add("No Flowers", 1)
    for base, name in ((34, "Flowers"), (38, "Seasons")):
        have = [f for f in flowers if base <= f < base + 4]
        if len(have) == 4:
            add("All " + name, 2)
        elif base + seat in have:
            add("Own " + name[:-1], 1)
    if last_tile:
        add("Last Tile", 1)
    if kong_draw:
        add("Kong Draw", 1)
    if robbed:
        add("Robbed Kong", 1)
    return min(LIMIT, sum(v for _, v in names)), names


def payments(winner, value, discarder=None):
    """Score changes for four seats. discarder None means self-drawn."""
    base = POINTS[value]
    change = [0] * 4
    for p in range(4):
        if p != winner:
            due = 2 * base if discarder is None or p == discarder else base
            change[p] -= due
            change[winner] += due
    return change


# ---------------------------------------------------------------- claims
def chow_starts(hand, t):
    """Lowest tiles of the chows that discard t would complete."""
    if t >= 27:
        return []
    rank, out = t % 9, []
    for start in (rank - 2, rank - 1, rank):
        if 0 <= start <= 6:
            need = [t - rank + start + k for k in range(3)]
            if all(hand[n] for n in need if n != t):
                out.append(need[0])
    return out


def take_meld(hand, kind, t, low=None):
    """Remove the claimant's own tiles for a claim on discard t."""
    if kind == CHOW:
        for n in (low, low + 1, low + 2):
            if n != t:
                hand[n] -= 1
        return (CHOW, low)
    hand[t] -= 2 if kind == PUNG else 3
    return (kind, t)


# ---------------------------------------------------------------- computer players
def tile_worth(hand, t):
    """Usefulness of keeping t. EASY and NORMAL discard the lowest."""
    score = 12 if hand[t] >= 3 else 4 * (hand[t] - 1)
    if t < 27:
        rank = t % 9

        def has(step):
            return 0 <= rank + step <= 8 and hand[t + step] > 0

        score += 2 * (has(-1) + has(1)) + has(-2) + has(2)
        if (has(-1) and has(1)) or (has(-2) and has(-1)) or (has(1) and has(2)):
            score += 6
    return score


@lru_cache(maxsize=None)
def suit_blocks(c, honours=False):
    """All useful (sets, partial sets, pair) combinations in one suit."""
    i = next((k for k, v in enumerate(c) if v), None)
    if i is None:
        return frozenset([(0, 0, 0)])
    out = set()

    def use(steps, m, p, pair):
        d = list(c)
        for k in steps:
            if i + k >= len(d) or d[i + k] == 0:
                return
            d[i + k] -= 1
        for a, b, e in suit_blocks(tuple(d), honours):
            if e + pair <= 1 and a + b + m + p <= 4:
                out.add((a + m, b + p, e + pair))

    use((0,), 0, 0, 0)
    use((0, 0), 0, 0, 1)
    use((0, 0), 0, 1, 0)
    use((0, 0, 0), 1, 0, 0)
    if not honours:
        use((0, 1), 0, 1, 0)
        use((0, 2), 0, 1, 0)
        use((0, 1, 2), 1, 0, 0)
    return frozenset(x for x in out if not any(
        y != x and all(q >= p for p, q in zip(x, y)) for y in out))


def distance(hand, melds=()):
    """Tiles still needed to be one away from winning. -1 is a win."""
    combos = {(len(melds), 0, 0)}
    parts = [(tuple(hand[s * 9:s * 9 + 9]), False) for s in range(3)]
    parts.append((tuple(hand[27:]), True))
    for part, is_honour in parts:
        combos = {(a + d, min(b + e, 4 - a - d), c + f)
                  for a, b, c in combos
                  for d, e, f in suit_blocks(part, is_honour)
                  if a + d <= 4 and c + f <= 1}
    return min(8 - 2 * a - b - c for a, b, c in combos)


def choose_discard(hand, melds, level, seen, ban=None):
    choices = [t for t in range(34) if hand[t] and t != ban]
    if level != "HARD":
        return min(choices, key=lambda t: (tile_worth(hand, t), random.random()))

    def rank(t):
        hand[t] -= 1
        d = distance(hand, melds)
        hand[t] += 1
        near = [t] + ([n for n in (t - 2, t - 1, t + 1, t + 2)
                       if t < 27 and 0 <= n < 27 and n // 9 == t // 9])
        live = sum(4 - seen[n] for n in near) / len(near)
        return d, tile_worth(hand, t) + live, random.random()

    return min(choices, key=rank)


def wants_claim(hand, melds, level, kind, t, low, seat, rnd):
    if level == "EASY":
        return False
    if level == "NORMAL":
        if kind != CHOW:
            return True
        return any(m[0] != CKONG for m in melds)
    before = distance(hand, melds)
    trial = list(hand)
    new = list(melds) + [take_meld(trial, kind, t, low)]
    if kind == KONG:
        return distance(trial, new) <= before
    after = min((distance([c - (i == n) for i, c in enumerate(trial)], new)
                 for n in range(34) if trial[n]))
    return after < before


# ---------------------------------------------------------------- beginner rules
def completes_set(hand, t):
    """BEGIN: NORMAL and HARD take the last discard only if this is true."""
    return hand[t] >= 2 or bool(chow_starts(hand, t))


def beginner_points(hand, self_draw):
    """BEGIN scoring. All 14 tiles are in hand. No special hands."""
    if not standard_win(hand):
        raise ValueError("not a winning hand")
    suits = {t // 9 for t in range(27) if hand[t]}
    honours = any(hand[27:])
    points = 1 + bool(self_draw)
    points += all(c in (0, 2, 3) for c in hand) and sum(c == 2 for c in hand) == 1
    if len(suits) == 1:
        points += 1 if honours else 3
    return points


# ---------------------------------------------------------------- one round
def play_round(levels, dealer=0, rnd=0, minimum=0):
    """Hong Kong rules. Returns a dict describing the result."""
    wall = [t for t in range(34) for _ in range(4)] + list(range(34, 42))
    random.shuffle(wall)
    hands = [[0] * 34 for _ in range(4)]
    melds = [[] for _ in range(4)]
    flowers = [[] for _ in range(4)]
    seen = [0] * 34          # discards and exposed tiles
    front, back = 0, len(wall)
    turns = 0

    def draw(p, replacement=False):
        """Return a tile, or None if the wall is empty. Sets aside flowers."""
        nonlocal front, back
        used_back = replacement
        while front < back:
            if used_back:
                back -= 1
                t = wall[back]
            else:
                t = wall[front]
                front += 1
            if t < 34:
                hands[p][t] += 1
                return t
            flowers[p].append(t)
            used_back = True
        return None

    def check():
        held = sum(sum(h) for h in hands) + sum(len(f) for f in flowers)
        held += sum(4 if m[0] in (KONG, CKONG) else 3 for ms in melds for m in ms)
        assert held + (back - front) + len(river) == 144

    def value(p, **flags):
        if not is_win(hands[p], melds[p]):
            return None
        v, names = faan(hands[p], melds[p], (p - dealer) % 4, rnd,
                        flowers[p], **flags)
        return (v, names) if v >= minimum else None

    def finish(p, result, discarder):
        return dict(winner=p, faan=result[0], names=result[1], turns=turns,
                    discarder=discarder, melds=melds[p],
                    change=payments(p, result[0], discarder))

    river = []
    for p in range(4):
        for _ in range(13):
            draw(p)
    p, need_draw, kong_draw = dealer, True, False
    while True:
        turns += 1
        ban = None
        if need_draw:
            t = draw(p, kong_draw)
            if t is None:
                return dict(winner=None, turns=turns, change=[0] * 4)
            won = value(p, self_draw=True, win_tile=t, last_tile=front == back,
                        kong_draw=kong_draw)
            if won:
                return finish(p, won, None)
            kong_draw = False
            if levels[p] != "EASY" and front < back:
                own = next((k for k in range(34) if hands[p][k] == 4), None)
                add = next((m for m in melds[p] if m[0] == PUNG
                            and hands[p][m[1]]), None)
                if own is not None:
                    hands[p][own] = 0
                    melds[p].append((CKONG, own))
                    seen[own] = 4
                    kong_draw = True
                    continue
                if add:
                    t = add[1]
                    hands[p][t] -= 1
                    for k in (1, 2, 3):
                        q = (p + k) % 4
                        hands[q][t] += 1
                        won = value(q, win_tile=t, robbed=True)
                        if won:
                            return finish(q, won, p)
                        hands[q][t] -= 1
                    melds[p][melds[p].index(add)] = (KONG, t)
                    seen[t] = 4
                    kong_draw = True
                    continue
        view = [min(4, s + h) for s, h in zip(seen, hands[p])]
        d = choose_discard(hands[p], melds[p], levels[p], view, ban)
        hands[p][d] -= 1
        # 1: a win, nearest player first
        for k in (1, 2, 3):
            q = (p + k) % 4
            hands[q][d] += 1
            won = value(q, win_tile=d, last_tile=front == back)
            if won:
                return finish(q, won, p)
            hands[q][d] -= 1
        # 2: pung or kong by anyone. 3: chow by the next player only
        claim = None
        for k in (1, 2, 3):
            q = (p + k) % 4
            for kind, count in ((KONG, 3), (PUNG, 2)):
                if (claim is None and hands[q][d] >= count
                        and not (kind == KONG and front == back)
                        and wants_claim(hands[q], melds[q], levels[q], kind, d,
                                        None, (q - dealer) % 4, rnd)):
                    claim = (q, kind, None)
        if claim is None:
            q = (p + 1) % 4
            for low in chow_starts(hands[q], d):
                if claim is None and wants_claim(hands[q], melds[q], levels[q],
                                                 CHOW, d, low, 0, rnd):
                    claim = (q, CHOW, low)
        if claim:
            q, kind, low = claim
            melds[q].append(take_meld(hands[q], kind, d, low))
            for n in ((low, low + 1, low + 2) if kind == CHOW else (d,) * 3):
                seen[n] = min(4, seen[n] + 1)
            if kind == KONG:
                seen[d] = 4
            p, need_draw, kong_draw = q, kind == KONG, kind == KONG
        else:
            river.append(d)
            seen[d] += 1
            p, need_draw = (p + 1) % 4, True
        check()


# ---------------------------------------------------------------- solitaire
def layer(z, x0, x1, y0, y1):
    return [(z, x, y) for y in range(y0, y1 + 1) for x in range(x0, x1 + 1)]


LAYOUTS = {
    "SHORT": layer(0, 0, 11, 0, 5) + layer(1, 2, 9, 1, 4),
    "FULL": (layer(0, 0, 11, 0, 5) + layer(1, 1, 10, 1, 4)
             + layer(2, 3, 8, 1, 4) + layer(3, 4, 7, 2, 3)),
}


def is_free(cell, board):
    z, x, y = cell
    if (z + 1, x, y) in board:
        return False
    return (z, x - 1, y) not in board or (z, x + 1, y) not in board


def group(tile):
    """Tiles match if their groups match. Any flower matches any flower."""
    return 34 if 34 <= tile <= 37 else 35 if tile >= 38 else tile


def make_deal(layout="FULL", level="NORMAL"):
    """Return (deal, solution). Always solvable."""
    cells = LAYOUTS[layout]
    while True:
        board, solution = set(cells), []
        while board:
            free = [c for c in cells if c in board and is_free(c, board)]
            if len(free) < 2:
                break
            a, b = random.sample(free, 2)
            board -= {a, b}
            solution.append((a, b))
        if not board:
            break
    n = len(solution)
    kinds = list(range(36 if layout == "FULL" else 34))
    random.shuffle(kinds)
    if level == "EASY":            # both pairs of a type sit close together
        order = [k for k in kinds for _ in range(2)][:n]
    elif level == "HARD":          # the two pairs of a type sit far apart
        order = (kinds + kinds)[:n]
    else:
        order = [k for k in kinds for _ in range(2)]
        random.shuffle(order)
        order = order[:n]
    spare = {34: [34, 35, 36, 37], 35: [38, 39, 40, 41]}
    deal = {}
    for (a, b), k in zip(solution, order):
        deal[a] = spare[k].pop() if k in spare else k
        deal[b] = spare[k].pop() if k in spare else k
    return deal, solution


def random_play(deal):
    """Clear the board with random legal moves. Returns True if it clears."""
    board = set(deal)
    while board:
        free = [c for c in board if is_free(c, board)]
        moves = [(a, b) for a, b in itertools.combinations(free, 2)
                 if group(deal[a]) == group(deal[b])]
        if not moves:
            return False
        board -= set(random.choice(moves))
    return True


# ---------------------------------------------------------------- tests
def tiles(text):
    """'123d 111b EE RRR' style shorthand to counts."""
    hand = [0] * 34
    for word in text.split():
        if word[-1] in "dbc":
            for ch in word[:-1]:
                hand["dbc".index(word[-1]) * 9 + int(ch) - 1] += 1
        else:
            for ch in word:
                hand[27 + "ESWNRGw".index(ch)] += 1
    return hand


def self_test():
    wins = sum(is_win(list(c) + [0] * 25) and standard_win(list(c) + [0] * 25)
               for c in itertools.product(range(5), repeat=9) if sum(c) == 14)
    assert wins == 13259, wins

    def score(text, melds=(), flowers=(34 + 3,), **kw):
        kw.setdefault("win_tile", next(i for i, c in enumerate(tiles(text)) if c))
        return faan(tiles(text), list(melds), 1, 0, flowers, **kw)[0]

    chow = [(CHOW, 0)]
    pung = [(PUNG, 4)]
    cases = [
        ("mixed hand, one meld", score("234b 555c 678c 99d", chow), 0),
        ("common hand", score("234b 345c 678c 99d", chow), 1),
        ("concealed common hand", score("123d 234b 345c 678c 99d"), 2),
        ("all triplets", score("222b 555c 888c 99d", pung), 3),
        ("mixed one suit", score("234d 678d 999d SS", chow), 3),
        ("all one suit", score("234d 678d 777d 99d", chow), 7),
        ("red dragon", score("234b 678c RRR 99d", chow), 1),
        ("small dragons", score("234b RRR GGG ww", chow), 5),
        ("great dragons", score("99b RRR GGG www", chow), 8),
        ("seat wind (south)", score("234b 678c SSS 99d", chow), 1),
        ("round wind (east)", score("234b 678c EEE 99d", chow), 1),
        ("seven pairs", score("11d 33d 55b 77b 22c 99c EE"), 4),
        ("thirteen orphans", score("19d 19b 19c ESWNRGw E"), 10),
        ("nine gates", score("11123455678999d"), 10),
        ("all honours", score("EEE SSS RRR ww", [(PUNG, 32)]), 10),
        ("no flowers, self drawn", score("234b 555c 678c 99d", chow, (),
                                         self_draw=True), 2),
        ("own flower", score("234b 555c 678c 99d", chow, (35,)), 1),
    ]
    for name, got, want in cases:
        assert got == want, (name, got, want)
    assert payments(0, 5, 2) == [96, -24, -48, -24]
    assert payments(1, 4) == [-32, 96, -32, -32]
    assert chow_starts(tiles("1245d"), 2) == [0, 1, 2]
    assert chow_starts(tiles("89d 1b"), 6) == [6]
    assert distance(tiles("123d 234b 345c 678c 99d")) == -1
    assert distance(tiles("123d 234b 345c 678c 9d")) == 0
    assert beginner_points(tiles("123d 234b 345c 678c 99d"), False) == 1
    assert beginner_points(tiles("111d 222d 555d 888d 99d"), True) == 6
    assert beginner_points(tiles("123d 456d 789d EEE RR"), False) == 2
    assert completes_set(tiles("13d"), 1) and not completes_set(tiles("14d"), 1)
    for name in LAYOUTS:
        for level in ("EASY", "NORMAL", "HARD"):
            for _ in range(10):
                deal, solution = make_deal(name, level)
                board = set(deal)
                for a, b in solution:
                    assert group(deal[a]) == group(deal[b])
                    assert is_free(a, board) and is_free(b, board)
                    board -= {a, b}
                assert not board
    assert sorted(make_deal("FULL")[0].values()) == sorted(
        [t for t in range(34) for _ in range(4)] + list(range(34, 42)))
    print("rules, scoring, claims and solitaire: all checks passed")


def simulate(n):
    tables = [["NORMAL"] * 4, ["EASY"] * 4, ["HARD"] * 4,
              ["NORMAL"] + ["EASY"] * 3, ["HARD"] + ["NORMAL"] * 3]
    for minimum in (0, 1, 3):
        print("minimum faan", minimum)
        for levels in tables:
            wins, drawn, turns, values = [0] * 4, 0, [], []
            for i in range(n):
                r = play_round(levels, dealer=i % 4, rnd=0, minimum=minimum)
                assert sum(r["change"]) == 0
                turns.append(r["turns"])
                if r["winner"] is None:
                    drawn += 1
                else:
                    wins[r["winner"]] += 1
                    values.append(r["faan"])
            print("  %-28s wins %s  drawn %d%%  turns %d  faan %.1f" % (
                levels[0] + " v " + levels[1],
                " ".join("%d%%" % round(100 * w / n) for w in wins),
                round(100 * drawn / n), sorted(turns)[n // 2],
                sum(values) / max(1, len(values))))
    for name in LAYOUTS:
        for level in ("EASY", "NORMAL", "HARD"):
            won = sum(random_play(make_deal(name, level)[0]) for _ in range(n))
            print("solitaire %-5s %-6s random play clears %d%%" % (
                name, level, round(100 * won / n)))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--sim", type=int, default=0, metavar="ROUNDS")
    ap.add_argument("--seed", type=int, default=2600)
    args = ap.parse_args()
    random.seed(args.seed)
    self_test()
    if args.sim:
        simulate(args.sim)
