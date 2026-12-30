; Sparrow 2600, milestone 2: the tile test. No game is in it.
;
;   KEY     what the groups of tiles look like. Fire starts the quiz
;   QUIZ    all 42 tiles in a shuffled order. Say the name, press fire to see
;           it, then right for yes or left for no
;   END     how many were right, and the ones that were missed
;   BOARD   a full solitaire board. Left and right change how a raised tile is
;           marked, up and down change the colours, of which the last set is
;           high contrast. The quiz uses the colours that are showing
;
; SELECT goes between KEY and BOARD. RESET goes to KEY.
; Build with -DPAL=1 for PAL60.

        processor 6502
        include "vcs.h"
        include "e7.inc"
        include "frame.inc"

    IFNCONST PAL
PAL     = 0
    ENDIF
PADDLE  = 0
GLYPH_ROWS = 10
SCREEN  = 0                     ; the screen's place in RAM bank 0: 96 bytes
TILES   = 42
B_SCREENS = 4                   ; ROM banks 0 to 3 are the four markers' glyphs

        SEG.U vars
        ORG $80
g0      ds 2                    ; the kernel's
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
pcount  ds 1                    ; not used here
styles  ds 8

part    ds 1                    ; P_KEY and so on
todo    ds 1                    ; 2: copy the part's screen. 1: fill it in. 0: nothing
marker  ds 1                    ; 0-3
colours ds 1                    ; 0 to SETS-1
frame   ds 1
held    ds 1
rnd     ds 1
mix     ds 1                    ; where the shuffle is
asked   ds 1                    ; 0-41: which question
shown   ds 1                    ; 1: the name is on screen
good    ds 1
ptr     ds 2
tmp     ds 1
order   ds TILES                ; the tiles in the order asked. Bit 7: missed
VarsEnd
        IF VarsEnd > $F0
        ECHO "no room for the stack"
        ERR
        ENDIF

        SEG code
; =======================================================================
; Banks 0 to 3: the glyphs, a bank for each marker, all with the same layout,
; so that the kernel works with any of them in.
; =======================================================================
        ORG $0000, $FF
        RORG $F000
        include "glyphs_line.asm"
Styles
        include "m2_styles.asm"
StyleLo = Styles+SETS*4*11
Bank0End
        ECHO "M2: bytes free in each glyph bank:", [$F800 - Bank0End]d
        IF >Styles != >(StyleLo-1) || Bank0End > $F800
        ECHO "a glyph bank is too full, or a style crosses a page"
        ERR
        ENDIF

        ORG $0800, $FF
        RORG $F000
        incbin "glyphs_corners.bin"
        include "m2_styles.asm"
        ORG $1000, $FF
        RORG $F000
        incbin "glyphs_shadow.bin"
        include "m2_styles.asm"
        ORG $1800, $FF
        RORG $F000
        incbin "glyphs_solid.bin"
        include "m2_styles.asm"

; =======================================================================
; Bank 4: the screens and the names
; =======================================================================
        ORG $2000, $FF
        RORG $F000
        include "m2_screens.asm"
        IF * > $F800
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
Reset   START_UP
        lda #>Styles
        sta colp+1
        lda #$FF
        sta held                ; what is held at power-on does nothing
        sta rnd
        lda #2
        sta todo                ; part is P_KEY
        ldx #TILES-1
.o      txa
        sta order,x
        dex
        bpl .o

Frame   TOP_BLANK
        inc frame
        jsr Fill
        ldx marker
        lda ROMSEL,x            ; the glyphs with that marker
        PICTURE
        jsr Shuffle
        jsr Controls
        BOTTOM_WAIT
        jmp Frame

; ---- one more pair of tiles changes places, unless the quiz is on ---------------
        SUBROUTINE
Shuffle lda part
        cmp #P_QUIZ
        beq .out
        cmp #P_END
        beq .out
        lda rnd                 ; an 8-bit shift register: 255 values, never 0
        lsr
        bcc .n
        eor #$B8
.n      sta rnd
        and #63
        cmp #TILES
        bcc .j
        sbc #TILES
.j      tay
        inc mix
        ldx mix
        cpx #TILES
        bcc .x
        ldx #0
        stx mix
.x      lda order,x
        sta tmp
        lda order,y             ; absolute,y: there is no zero page,y
        sta order,x
        lda tmp
        sta order,y
.out    rts

; ---- put a part's screen in cartridge RAM, over two frames ---------------------------
        SUBROUTINE
Fill    ROM_BANK B_SCREENS
        ldx part
        lda todo
        beq .out
        dec todo
        lsr
        bcs .in                 ; it was 1
        lda ScreenLo,x
        sta ptr
        lda ScreenHi,x
        sta ptr+1
        lda colours             ; four styles in each set of colours
        asl
        asl
        sta tmp
        ldx #0
        ldy #0
.l      lda (ptr),y
        CART_STA_X SCREEN
        iny
        inx
        cpx #96
        bne .l
        ldx #0
        clc
.s      lda (ptr),y
        adc tmp
        sta styles,x
        iny
        inx
        cpx #8
        bne .s
.out    rts
.in     dex
        beq FillQuiz
        dex
        beq FillEnd
        dex
        beq FillBoard
        rts                     ; the key has nothing that changes

        SUBROUTINE
FillBoard
        lda marker
        asl
        asl
        asl
        tay
        ldx #0
.m      lda Markers,y
        CART_STA_X SCREEN
        iny
        inx
        cpx #8
        bne .m
        lda colours
        clc
        adc #CH_0+1
        ldx #11
        CART_STA_X SCREEN
        rts

        SUBROUTINE
FillEnd lda good
        ldx #0
        jsr Number
        ldx #0
        ldy #0
.t      lda order,x
        bpl .n
        and #$7F
        sta RAM_W+SCREEN+2*12,y
        iny
.n      inx
        cpx #TILES
        bne .t
        rts

        SUBROUTINE
FillQuiz
        ldx asked
        lda order,x
        ldx #5
        CART_STA_X SCREEN+3*12
        lda asked
        clc
        adc #1
        ldx #0
        jsr Number
        ldx #35                 ; rows 5 to 7
        lda shown
        bne .told
.a      lda Ask,x
        CART_STA_X SCREEN+5*12
        dex
        bpl .a
        rts
.told   lda Told,x
        CART_STA_X SCREEN+5*12
        dex
        cpx #11
        bne .told
        ldx asked
        lda order,x
        tax
        lda NameLo,x
        sta ptr
        lda NameHi,x
        sta ptr+1
        ldx #0
        ldy #0
.n      lda (ptr),y
        CART_STA_X SCREEN+5*12
        iny
        inx
        cpx #12
        bne .n
        rts

; A, 0 to 99, in two places from SCREEN+X
        SUBROUTINE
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

; ---- the controls, on the frame they go down -------------------------------------------
K_RESET  = $01
K_SELECT = $02
K_FIRE   = $04
K_UP     = $10
K_DOWN   = $20
K_LEFT   = $40
K_RIGHT  = $80

        SUBROUTINE
Controls
        lda SWCHB               ; 0 when down
        eor #$FF
        and #K_RESET+K_SELECT
        sta tmp
        lda SWCHA
        eor #$FF
        and #$F0
        ora tmp
        bit INPT4
        bmi .nf
        ora #K_FIRE
.nf     tax
        eor held
        stx held
        and held                ; only what has just gone down
        beq .out
        sta tmp
        lda rnd                 ; the moment it is pressed is the only chance
        eor frame               ; there is in the shuffle
        bne .r
        lda #1
.r      sta rnd
        lda tmp
        lsr
        bcs .key
        lsr
        bcs .select
        ldx part
        beq OnKey
        dex
        beq OnQuiz
        dex
        beq OnEnd
        jmp OnBoard
.select lda #P_BOARD
        ldx part
        beq Go                  ; from the key
.key    lda #P_KEY
Go      sta part
Again   lda #2
        sta todo
.out    rts

        SUBROUTINE
OnKey   lda tmp
        and #K_FIRE
        beq .out
        ldx #TILES-1
.c      lda order,x
        and #$7F
        sta order,x
        dex
        bpl .c
        lda #0
        sta asked
        sta good
        sta shown
        lda #P_QUIZ
        jmp Go
.out    rts

OnEnd   lda tmp
        and #K_FIRE
        beq .out
        lda #P_KEY
        jmp Go

        SUBROUTINE
OnQuiz  lda shown
        bne .marked
        lda tmp
        and #K_FIRE
        beq .out
        inc shown
        lda #1                  ; only the words change
        sta todo
.out    rts
.marked lda tmp
        and #K_LEFT+K_RIGHT
        beq .out
        bmi .yes
        ldx asked
        lda order,x
        ora #$80
        sta order,x
        bne .next
.yes    inc good
.next   lda #0
        sta shown
        inc asked
        lda asked
        cmp #TILES
        lda #P_QUIZ
        bcc Go2
        lda #P_END
Go2     jmp Go

        SUBROUTINE
OnBoard lda tmp
        bmi .right
        and #K_LEFT
        bne .left
        lda tmp
        and #K_UP
        bne .up
        lda tmp
        and #K_DOWN
        beq .out
        dec colours
        bpl .again
        lda #SETS-1
        bne .c
.up     inc colours
        lda colours
        cmp #SETS
        bcc .again
        lda #0
.c      sta colours
.again  jmp Again
.left   dec marker
        jmp .m
.right  inc marker
.m      lda marker
        and #3
        sta marker
        jmp Again
.out    rts
CodeEnd
        ECHO "M2: bytes free in the fixed ROM:", [$FFE0 - CodeEnd]d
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
