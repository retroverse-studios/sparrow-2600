; The E7 cartridge. Everything that switches banks or touches cartridge RAM
; goes through here, so that another edition can move it.
;
; Only ever read a hotspot: the cartridge drives the bus there, so a write
; would fight it. The write half of the RAM must never be read.

ROMSEL  = $FFE0                 ; +n: 2K ROM bank n (0-6) at $F000
RAMSEL  = $FFE8                 ; +n: 256-byte RAM bank n (0-3)
RAM_W   = $F800                 ; the RAM bank is written here
RAM_R   = $F900                 ; and read here

        MAC ROM_BANK            ; {1}: which. Changes only the flags
        bit ROMSEL+{1}
        ENDM

        MAC RAM_BANK            ; {1}: which. Changes only the flags
        bit RAMSEL+{1}
        ENDM

        MAC CART_STA_X          ; store A at {1}+X in the RAM bank
        sta RAM_W+{1},x
        ENDM
