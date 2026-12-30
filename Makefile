# Sparrow 2600. See SPEC.md, section 11.

PYTHON ?= python3
DASM_INC := $(shell dirname $$(dirname $$(readlink -f $$(which dasm))))/machines/atari2600
M0       := build/sparrow-m0-ntsc.bin build/sparrow-m0-pal60.bin

.PHONY: all test sim preview run
.DELETE_ON_ERROR:

# The NTSC and PAL60 ROMs. For now they are milestone 0's cartridge check.
all: $(M0)

gen/m0_fill0.bin: tools/m0_rom.py
	$(PYTHON) tools/m0_rom.py fill gen

build/sparrow-m0-ntsc.bin: TV = 0
build/sparrow-m0-pal60.bin: TV = 1
$(M0): build/sparrow-m0-%.bin: src/m0_e7check.asm tools/m0_rom.py gen/m0_fill0.bin
	@mkdir -p build
	dasm src/m0_e7check.asm -DPAL=$(TV) -Isrc -Igen -I$(DASM_INC) -f3 -v0 -obuild/m0-$*.raw -lbuild/m0-$*.lst -sbuild/m0-$*.sym
	$(PYTHON) tools/m0_rom.py sums build/m0-$*.raw $@

# Every test in tests/
test: all
	$(PYTHON) -W ignore::ResourceWarning -m unittest discover -s tests -v

# The cartridge check in Stella
run: all
	stella build/sparrow-m0-ntsc.bin

# The rule checks, then 500 simulated rounds for each line-up. Slow.
sim:
	$(PYTHON) tools/sparrow_reference.py --sim 500

# The landing page, at http://localhost:8000
preview:
	$(PYTHON) -m http.server 8000 --bind 127.0.0.1 --directory docs
