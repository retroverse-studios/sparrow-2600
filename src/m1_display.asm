; Sparrow 2600, milestone 1: the display test.
;
; Seven screens of tiles and text, drawn by the kernel the game will use. No
; game is in it.
;
;   stick left and right, or a paddle's button    the screen before, or after
;   SELECT or fire                                STEADY or BLEND
;   RESET                                         back to the first screen
;
; STEADY draws the same picture on every frame. BLEND starts it one line later
; on every second frame, which fills the gaps between the lines and shimmers.
;
; Build with -DPADDLE=1 for the last screen, which shows a paddle being read.
; Build with -DPAL=1 for PAL60: the same 262 lines, with PAL colour numbers.

        processor 6502
        include "vcs.h"
        include "e7.inc"

    IFNCONST PAL
PAL     = 0
    ENDIF
    IFNCONST PADDLE
PADDLE  = 0
    ENDIF

    IF PAL
C_BLUE  = $D8
C_GOLD  = $2A
C_GREEN = $58
C_DIGIT = $0C
C_MARK  = $98
    ELSE
C_BLUE  = $88
C_GOLD  = $1A
C_GREEN = $C8
C_DIGIT = $0C
C_MARK  = $AA
    ENDIF

GLYPH_ROWS = 10
SCREEN  = 0                     ; the screen's place in RAM bank 0: 96 bytes
PAIRS   = 80                    ; pairs of lines on which the paddle is read

        SEG.U vars
        ORG $80
g0      ds 2                    ; the kernel's pointers, one for each column
g1      ds 2
g2      ds 2
g3      ds 2
g4      ds 2
g5      ds 2
g6      ds 2
g7      ds 2
g8      ds 2
g9      ds 2
g10     ds 2
g11     ds 2
colp    ds 2
rowofs  ds 1
cells   ds 1
pcount  ds 1                    ; pairs of lines since the paddle went high
styles  ds 8                    ; a colour style for each row

page    ds 1                    ; which screen
blend   ds 1                    ; 0 STEADY, 1 BLEND
shown   ds 1                    ; screen in RAM, plus 1. 0: none
frame   ds 1
held    ds 1                    ; controls down last frame
paddle  ds 1                    ; 0 to 80
low     ds 1                    ; over this second
high    ds 1
lowS    ds 1                    ; over the last whole second: the ones shown
highS   ds 1
second  ds 1
ptr     ds 2
tmp     ds 1
VarsEnd
        IF VarsEnd > $F0
        ECHO "no room for the stack"
        ERR
        ENDIF

        SEG code
; =======================================================================
; Bank 0: the glyphs, and all that the kernel reads
; =======================================================================
        ORG $0000, $FF
        RORG $F000
        include "glyphs.asm"

; Colours, for rows of dots from the bottom up. The first of each is not used.
; A style must not cross a page.
        MAC HALVES              ; {1}: rows 5-9, {2}: rows 0-4
        .byte 0,{1},{1},{1},{1},{1},{2},{2},{2},{2},{2}
        ENDM
Styles
St0     HALVES C_BLUE,C_BLUE
St1     HALVES C_GOLD,C_GOLD
St2     HALVES C_GREEN,C_GREEN
St3     HALVES C_MARK,C_DIGIT
St4     .byte 0,$0E,C_GOLD,$36,$46,$56,$66,$76,$86,C_GREEN,$0A
StyleLo .byte <St0,<St1,<St2,<St3,<St4
Bank0End
        ECHO "M1: bytes free in bank 0:", [$F800 - Bank0End]d
        IF >Styles != >(StyleLo-1) || Bank0End > $F800
        ECHO "bank 0 is too full, or a style crosses a page"
        ERR
        ENDIF

; =======================================================================
; Bank 1: the screens
; =======================================================================
        ORG $0800, $FF
        RORG $F000
        include "m1_screens.asm"
    IF PADDLE
SHOWN   = SCREENS
    ELSE
SHOWN   = SCREENS-1             ; the paddle's is the last
    ENDIF
Bank1End
        IF Bank1End > $F800
        ECHO "too many screens"
        ERR
        ENDIF

; =======================================================================
; The last 2K. Its first 512 bytes are never seen: the RAM bank sits there.
; =======================================================================
        ORG $3800, $FF
        RORG $F800
        ds 512, $FF

        include "kernel.inc"

        SUBROUTINE
Reset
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

        lda #>Styles
        sta colp+1
        lda #$FF
        sta held                ; what is held at power-on does nothing
        lda #PAIRS
        sta low
        sta lowS

        lda #6                  ; three copies, 32 dots apart
        sta NUSIZ0
        sta NUSIZ1
        sta WSYNC
        ldx #5                  ; 2
.pos    dex
        bne .pos                ; 26
        lda #$10                ; 28
        nop                     ; 30   (the store below ends on 33)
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

; =======================================================================
        lda #$82                ; blank, with the paddles held at ground
        sta VBLANK
; The two waits end near the middle of a line. If one ended close to the end,
; a few cycles more or less would make a frame a line longer.
Frame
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
        inc frame
        jsr Load                ; a new screen, or
        bcs .loaded
        jsr Status              ; what changes on the old one: not time for both
.loaded
        ROM_BANK 0
        lda #0
        sta pcount
        lda blend               ; BLEND: a line later on every second frame
        and frame
        and #1
        sta tmp
.vb     bit TIMINT
        bpl .vb
        lda tmp
        beq .on
        sta WSYNC
.on     lda #0
        sta WSYNC
        sta VBLANK              ; the picture on, and the paddles let go
        jsr Kernel              ; 192 lines
        lda tmp
        bne .off
        sta WSYNC
.off    lda #$82
        sta WSYNC
        sta VBLANK
        lda #35                 ; 29 lines and a half
        sta TIM64T
        jsr Paddle
        jsr Controls
.os     bit TIMINT
        bpl .os
        jmp Frame

; ---- put a new screen in cartridge RAM. Carry set: it did ----------------------
        SUBROUTINE
Load    ldx page
        inx
        cpx shown
        beq .same
        stx shown
        dex
        ROM_BANK 1
        lda ScreenLo,x
        sta ptr
        lda ScreenHi,x
        sta ptr+1
        ldx #0
        ldy #0
.l      lda (ptr),y
        CART_STA_X SCREEN
        iny
        inx
        cpx #96
        bne .l
        ldx #0
.s      lda (ptr),y
        sta styles,x
        iny
        inx
        cpx #8
        bne .s
        rts                     ; carry set, by the cpx
.same   clc
        rts

; ---- the parts of a screen that change -----------------------------------------
        SUBROUTINE
Status  ROM_BANK 1
        ldx page
        lda ShowView,x
        beq .pad
        ldy blend
        beq .go
        ldy #6
.go     ldx #0
.v      lda Steady,y            ; Blend comes straight after it
        CART_STA_X SCREEN+7*12+6
        iny
        inx
        cpx #6
        bne .v
.pad    lda page
        cmp #S_PADDLE
        bne .out
        lda paddle
        ldx #1*12+10
        jsr Number
        lda lowS
        ldx #2*12+10
        jsr Number
        lda highS
        ldx #3*12+10
        jsr Number
        ldx #0                  ; an arrow under one of the 12 tiles
        lda #7                  ; 81 places in 12 parts, near enough 7 each
        sta tmp
.a      ldy #CH_SP
        lda paddle
        cmp tmp
        bcs .put                ; further along
        ldy #CH_UP
        lda #$FF                ; and nothing after it
        sta tmp
        bne .st
.put    lda tmp
        cmp #$FF
        beq .st
        clc
        adc #7
        cpx #10                 ; the last part takes what is left
        bne .keep
        lda #PAIRS+1
.keep   sta tmp
.st     tya
        CART_STA_X SCREEN+5*12
        lda tmp
        cmp #$FF
        bne .nx
.rest   inx
        cpx #12
        beq .out
        lda #CH_SP
        CART_STA_X SCREEN+5*12
        jmp .rest
.nx     inx
        cpx #12
        bne .a
.out    rts

; A, 0 to 99, in two places from SCREEN+X
Number  ldy #CH_0
        sec
.ten    sbc #10
        bcc .one
        iny
        bne .ten
.one    adc #10+CH_0            ; carry is clear
        sta tmp
        tya
        CART_STA_X SCREEN
        lda tmp
        CART_STA_X SCREEN+1
        rts

; ---- the paddle: how far it got, and its extremes over a second --------------------
        SUBROUTINE
Paddle  lda #PAIRS
        sec
        sbc pcount
        sta paddle
        cmp low
        bcs .a
        sta low
.a      cmp high
        bcc .b
        sta high
.b      inc second
        lda second
        cmp #60
        bcc .out
        lda low
        sta lowS
        lda high
        sta highS
        lda paddle
        sta low
        sta high
        lda #0
        sta second
.out    rts

; ---- the controls, on the frame they go down ----------------------------------------
        SUBROUTINE
Controls
        lda SWCHB               ; bit 0 RESET, bit 1 SELECT, 0 when down
        eor #$FF
        and #3
        sta tmp
        lda SWCHA               ; bit 7 right, bit 6 left; also the two paddle buttons
        eor #$FF
        and #$C0
        ora tmp
        bit INPT4               ; fire is bit 7, 0 when down
        bmi .nf
        ora #2                  ; the same as SELECT
.nf     tax
        eor held
        stx held
        and held                ; only what has just gone down
        tay
        lsr
        bcc .n0
        ldx #0
        stx page
.n0     lsr
        bcc .n1
        lda blend
        eor #1
        sta blend
.n1     tya
        bpl .n2
        inc page
        lda page
        cmp #SHOWN
        bne .out
        lda #0
        sta page
        rts
.n2     and #$40
        beq .out
        dec page
        bpl .out
        lda #SHOWN-1
        sta page
.out    rts
CodeEnd
        ECHO "M1: bytes free in the fixed ROM:", [$FFE0 - CodeEnd]d
        IF CodeEnd > $FFD0
        ECHO "too much code"
        ERR
        ENDIF

; $FFE0-$FFEB are the hotspots. Nothing may be there, or run up to there.
        ORG $3FFA, $FF
        RORG $FFFA
        .word Reset
        .word Reset
        .word Reset
