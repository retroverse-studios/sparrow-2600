; The frame round the kernel, as macros: 262 lines, in this order.
;
;   START_UP      once, at reset
;   TOP_BLANK     sync, then about 2,600 cycles for work
;   PICTURE       waits, draws the 192 lines, then about 2,200 cycles for work
;   BOTTOM_WAIT   waits, and is followed by TOP_BLANK again
;
; The two waits end near the middle of a line. If one ended close to the end,
; a few cycles more or less would make a frame a line longer.

        MAC START_UP
        sei
        cld
        ldx #0
        txa
.clr    sta $00,x
        inx
        bne .clr
        dex
        txs
        lda $FFE5               ; AD E5 FF: what emulators and carts know E7 by
        RAM_BANK 0
        lda #6                  ; three copies, 32 dots apart
        sta NUSIZ0
        sta NUSIZ1
        sta WSYNC
        ldx #5                  ; 2
.pos    dex
        bne .pos                ; 26
        lda #$10                ; 28
        nop                     ; 30
        sta RESP0               ; 33: dot 36
        nop                     ; 35
        sta RESP1               ; 38: dot 51
        sta WSYNC
        lda #$40                ; 4 to the left: 32
        sta HMP0
        lda #$30                ; 3 to the left: 48
        sta HMP1
        sta WSYNC
        sta HMOVE
        sta WSYNC
        sta HMCLR
        lda #2
        sta VBLANK
        ENDM

        MAC TOP_BLANK
        lda #2
        sta WSYNC
        sta VSYNC
        sta WSYNC
        sta WSYNC
        lda #0
        sta WSYNC
        sta VSYNC
        lda #41                 ; 34 lines and a half
        sta TIM64T
        ENDM

        MAC PICTURE             ; the kernel's ROM bank must be in by now
.vb     bit TIMINT
        bpl .vb
        lda #0
        sta WSYNC
        sta VBLANK
        jsr Kernel
        sta WSYNC
        lda #2
        sta WSYNC
        sta VBLANK
        lda #35                 ; 29 lines and a half
        sta TIM64T
        ENDM

        MAC BOTTOM_WAIT
.os     bit TIMINT
        bpl .os
        ENDM
