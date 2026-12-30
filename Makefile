# Sparrow 2600. See SPEC.md, section 11.

PYTHON ?= python3
DASM_INC := $(shell dirname $$(dirname $$(readlink -f $$(which dasm))))/machines/atari2600
TVS      := ntsc pal60
M0       := $(TVS:%=build/sparrow-m0-%.bin)
M1       := $(foreach k,m1 m1-paddle,$(TVS:%=build/sparrow-$(k)-%.bin))
M2       := $(TVS:%=build/sparrow-m2-%.bin)
ART      := tools/glyphs.py tools/m1_screens.py tools/sparrow_reference.py
pal      = $(if $(findstring pal60,$*),1,0)
paddle   = $(if $(findstring paddle,$*),1,0)
DASM     = dasm $< -DPAL=$(pal) -Isrc -Igen -I$(DASM_INC) -f3 -v0

.PHONY: all test sim preview run run-m0 run-m1
.DELETE_ON_ERROR:

# The NTSC and PAL60 ROMs: milestone 0's cartridge check, milestone 1's display
# test, plain and with a paddle, and milestone 2's tile test.
all: $(M0) $(M1) $(M2)

gen/m0_fill0.bin: tools/m0_rom.py
	$(PYTHON) tools/m0_rom.py fill gen
gen/glyphs.asm: tools/glyphs.py
	$(PYTHON) tools/glyphs.py gen
gen/m2_screens.asm: $(ART) tools/m2_screens.py
	$(PYTHON) tools/m2_screens.py gen
gen/m1_screens.asm: $(ART)
	$(PYTHON) tools/m1_screens.py gen

$(M0): build/sparrow-m0-%.bin: src/m0_e7check.asm tools/m0_rom.py gen/m0_fill0.bin
	@mkdir -p build
	$(DASM) -obuild/m0-$*.raw -lbuild/m0-$*.lst -sbuild/m0-$*.sym
	$(PYTHON) tools/m0_rom.py sums build/m0-$*.raw $@

$(M1): build/sparrow-m1-%.bin: src/m1_display.asm src/kernel.inc src/e7.inc gen/glyphs.asm gen/m1_screens.asm
	@mkdir -p build
	$(DASM) -DPADDLE=$(paddle) -o$@ -lbuild/m1-$*.lst -sbuild/m1-$*.sym
	@test $$(wc -c < $@) -eq 16384

$(M2): build/sparrow-m2-%.bin: src/m2_tiles.asm src/kernel.inc src/e7.inc src/frame.inc gen/glyphs.asm gen/m2_screens.asm
	@mkdir -p build
	$(DASM) -o$@ -lbuild/m2-$*.lst -sbuild/m2-$*.sym
	@test $$(wc -c < $@) -eq 16384

# Every test in tests/, the files side by side
TESTS    := $(patsubst tests/%.py,check-%,$(wildcard tests/test_*.py))
.PHONY: $(TESTS)
test: all
	@$(MAKE) --no-print-directory -j$(words $(TESTS)) $(TESTS)
$(TESTS): check-%:
	$(PYTHON) -W ignore::ResourceWarning -m unittest discover -s tests -p '$*.py' -v

# In Stella: the tile test, the display test and the cartridge check
run: all
	stella build/sparrow-m2-ntsc.bin
run-m1: all
	stella build/sparrow-m1-paddle-ntsc.bin
run-m0: all
	stella build/sparrow-m0-ntsc.bin

# The rule checks, then 500 simulated rounds for each line-up. Slow.
sim:
	$(PYTHON) tools/sparrow_reference.py --sim 500

# The landing page, at http://localhost:8000
preview:
	$(PYTHON) -m http.server 8000 --bind 127.0.0.1 --directory docs
