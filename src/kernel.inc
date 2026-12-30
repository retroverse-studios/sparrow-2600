; The display: 12 columns by 8 rows of 7 by 10 glyphs, in 192 lines.
;
; Each cell row is 4 lines of setup and 20 of picture. Each row of dots is two
; lines: the first shows the even columns, the second the odd ones, on every
; frame, so nothing flickers. Both players show three copies, 32 dots apart.
; An ordinary HMOVE at the start of the odd line moves them 8 dots right, and
; one at the very end of it, on cycle 73, moves them 8 back: a late HMOVE moves
; everything 8 dots further left than HMxx says. The studio's Atari Lab Kit
; draws its pictures the same way.
;
; The pair of lines is exactly 152 cycles, with no WSYNC. "14" beside a store
; means that it lands on cycle 14 of its line.
;
;   even line: GRP writes on 14, 22, 37, 45, 53, 56
;   odd line:  GRP writes on 11, 19, 40, 48, 56, 59; HMOVE on 3 and 73
;
; It also gives each row of dots its own colour. With PADDLE = 1 it counts the
; pairs of lines after the paddle's input has gone high, in the same time.
;
; Before: ROM bank 0 (glyphs) and RAM bank 0 (the screen) are mapped, NUSIZ0
; and NUSIZ1 are 6, the players are at 32 and 48, the HM registers are clear.
; Enter early in the first of the 192 lines. Returns early in the line after.

ROW_Y   = GLYPH_ROWS            ; one more than the last row of dots

        MAC POINT               ; {1}: pointer, {2}: column. 18 cycles
        ldy RAM_R+SCREEN+{2},x
        lda GlyphLo,y
        sta {1}
        lda GlyphHi,y
        sta {1}+1
        ENDM

        SUBROUTINE
.go     sta WSYNC
.pair                           ; the even line
        stx COLUP0              ; 3
        stx COLUP1              ; 6
        lda (g0),y              ; 11
        sta GRP0                ; 14
        lda (g2),y              ; 19
        sta GRP1                ; 22
        lda (g10),y             ; 27
        tax                     ; 29
        lda (g4),y              ; 34
        sta GRP0                ; 37
        lda (g6),y              ; 42
        sta GRP1                ; 45
        lda (g8),y              ; 50
        sta GRP0                ; 53
        stx GRP1                ; 56
        lda #$80                ; 58: 8 to the right, for the next HMOVE
        sta HMP0                ; 61
        sta.w HMP1              ; 65
    IF PADDLE
        adc INPT0               ; 68: $80 + $80 carries, so carry = the input is high.
        lda pcount              ; 71  It was clear before: pcount never gets to 256
        adc #0                  ; 73
        sta pcount              ; 76
    ELSE
        nop                     ; 67
        nop                     ; 69
        nop                     ; 71
        nop                     ; 73
        bit rowofs              ; 76: only to wait
    ENDIF
        ; the odd line
        sta HMOVE               ; 3
        lda (g1),y              ; 8
        sta GRP0                ; 11
        lda (g3),y              ; 16
        sta GRP1                ; 19
        lda (g11),y             ; 24
        tax                     ; 26
        sta HMCLR               ; 29: 0, for the late HMOVE
        bit rowofs              ; 32: only to wait
        lda (g5),y              ; 37
        sta GRP0                ; 40
        lda (g7),y              ; 45
        sta GRP1                ; 48
        lda (g9),y              ; 53
        sta GRP0                ; 56
        stx GRP1                ; 59
        lda (colp),y            ; 64: the next row's colour
        tax                     ; 66
        nop                     ; 68
        dey                     ; 70
        sta HMOVE               ; 73: late
        bpl .pair               ; 76
KernelLoopEnd                   ; 75 here
        lda #0                  ; 1
        sta GRP0                ; 4
        sta GRP1                ; 7
        inc cells
        lda cells
        cmp #8
        bne .setup
        rts

Kernel
        lda #0
        sta rowofs
        sta cells
.setup                          ; at most 4 lines
        ldx rowofs
        POINT g0,0
        POINT g1,1
        POINT g2,2
        POINT g3,3
        POINT g4,4
        POINT g5,5
        POINT g6,6
        POINT g7,7
        POINT g8,8
        POINT g9,9
        POINT g10,10
        POINT g11,11
        txa
        clc                     ; the count of the paddle below relies on this too
        adc #12
        sta rowofs
        ldx cells
        ldy styles,x
        lda StyleLo,y
        sta colp
        ldy #ROW_Y              ; the colour for a row of dots is one place up,
        lda (colp),y            ; so that it can be fetched before the dey
        tax
        dey
        clc
        jmp .go
KernelLoop = .pair
        IF >KernelLoop != >(KernelLoopEnd-1)
        ECHO "the kernel's loop crosses a page"
        ERR
        ENDIF
