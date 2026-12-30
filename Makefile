# Sparrow 2600. See SPEC.md, section 11.

PYTHON ?= python3

.PHONY: all test sim preview

# Will build the NTSC and PAL60 ROMs with DASM. Milestone 0 adds the first source.
all:
	@echo "Nothing to build yet: milestone 0 adds the first 6502 source." >&2
	@exit 1

# Every test in tests/
test:
	$(PYTHON) -m unittest discover -s tests -v

# The rule checks, then 500 simulated rounds for each line-up. Slow.
sim:
	$(PYTHON) tools/sparrow_reference.py --sim 500

# The landing page, at http://localhost:8000
preview:
	$(PYTHON) -m http.server 8000 --bind 127.0.0.1 --directory docs
