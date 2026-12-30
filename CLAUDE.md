# Sparrow 2600

Mahjong for the Atari 2600, in 6502 assembly for DASM. `SPEC.md` is the plan. The rules in the parent folder's `CLAUDE.md` apply here too.

## Commands

- `make`: build the NTSC and PAL60 ROMs into `build/`. For now these are the test cartridges of milestones 0 to 2.
- `make test`: build, then run every test in `tests/`.
- `make run`: open the newest NTSC ROM in Stella. `make run-m1` and `make run-m0` open the older ones.
- `make sim`: run the rule checks, then simulated rounds.
- `make preview`: serve the landing page at http://localhost:8000.

## Rules

- Work on one milestone at a time, in the order in `SPEC.md` section 12. Stop at the end of each one for Michael's review.
- `tools/sparrow_reference.py` is the source of truth for the rules. If the 6502 code disagrees with it, the 6502 code is wrong. Ask before changing the reference.
- Never claim that something works on real hardware until Michael confirms it. Say "runs in Stella" or "passes the tests" if that is what was checked.
- Results from real machines go in `HARDWARE.md`, and only Michael reports them.
- Do not reuse other people's code without checking its licence. Record the source and licence of anything used.
- No em dashes in any writing: documents, comments, commit messages, issues or the web page.
- Add to `JOURNAL.md` in each session: what was asked, what came back, what was decided and what went wrong. Quote only Michael's own words.
- Keep `AI-USE.md`, `README.md` and `docs/index.html` in step with what exists.
- `journal-raw/` is private. Never commit it.
