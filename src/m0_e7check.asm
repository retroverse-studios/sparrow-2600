; Sparrow 2600, milestone 0: does this console and cartridge run the E7 format?
;
; A 16K E7 (M-Network) cartridge that tests itself. It fills and checks the
; four 256-byte RAM banks, checks every byte of the seven switchable ROM banks
; and runs code in each, and checks the ROM that is always present. The spare
; 1K of RAM is tested too, but does not count towards PASS.
;
; All the code and the font are in the last 1.5K, $FA00-$FFFF, which every E7
; cartridge shows at power-on. The screen is up for a second before the first
; bank switch, and the row being tested turns white before it is touched. If a
; cartridge locks up, the last white row says where.
;
; Build with -DPAL=1 for PAL60: the same 262 lines, with PAL colour numbers.
; tools/m0_rom.py makes the filler for the banks, and puts the sums in at the end.
;
; The six-characters-wide display is the usual delayed-sprite method, worked
; out by the 2600's programmers long ago. The code is our own.

        processor 6502
        include "vcs.h"

    IFNCONST PAL
PAL     = 0
    ENDIF

    IF PAL
C_WAIT  = $06
C_RUN   = $2A
C_OK    = $58
C_BAD   = $66
    ELSE
C_WAIT  = $06
C_RUN   = $1A
C_OK    = $C8
C_BAD   = $46
    ENDIF
C_NOW   = $0E                   ; the row being tested

; ---- E7 ---------------------------------------------------------------
; Reading a hotspot switches. It is always a read here, never a write: a
; cartridge drives the bus at these addresses, so a write would fight it.
ROMSEL  = $FFE0                 ; +n: 2K ROM bank n (0-6) at $F000
RAM1K   = $FFE7                 ; the 1K of RAM there instead
RAMSEL  = $FFE8                 ; +n: 256-byte RAM bank n (0-3)
RAM_W   = $F800                 ; the RAM bank is written here
RAM_R   = $F900                 ; and read here
LOW_W   = $F0                   ; pages of the 1K: written
LOW_R   = $F4                   ; and read

; ---- rows on the screen ------------------------------------------------
R_TITLE = 0
R_RAM   = 1                     ; 1-4
R_ROM   = 5                     ; 5-11
R_FIX   = 12
R_1K    = 13
R_RES   = 14                    ; 14 TEST, 15 PASS, 16 FAIL: one of them shows
ROWS    = 15

; ---- status of a row ----------------------------------------------------
S_WAIT  = 0
S_RUN   = 1
S_OK    = 2
S_BAD   = 3
S_TITLE = 4

; ---- steps: high nibble what, low nibble which ---------------------------
T_FILL  = $00
T_CHECK = $10
T_ROM   = $20
T_FIX   = $30
T_FILLK = $40
T_CHKK  = $50
T_END   = $FF

CHUNK   = 64                    ; bytes handled in one go
SLOW    = 30                    ; half frames each row waits on the first round

        SEG.U vars
        ORG $80
p0      ds 12                   ; six glyph pointers
tmpy    ds 1
line    ds 1                    ; row being drawn
st      ds 17                   ; status of each row
now     ds 1                    ; row being tested
res     ds 1                    ; R_RES, R_RES+1 or R_RES+2
tens    ds 1                    ; rounds passed, as glyph offsets
ones    ds 1
bcd     ds 1                    ; rounds passed
step    ds 1
phase   ds 1                    ; 0: name the row, 1: work on it
delay   ds 1                    ; half frames to wait
wait    ds 1                    ; what delay is set to
arg     ds 1
pos     ds 1                    ; how far through a bank
hi      ds 1
s1      ds 1                    ; the running sum
s2      ds 1
key     ds 1
flip    ds 1                    ; 0, then $FF, so that every bit is tried both ways
bad     ds 1                    ; this step has failed
ptr     ds 2
VarsEnd
        IF VarsEnd > $F0
        ECHO "no room for the stack"
        ERR
        ENDIF

; =======================================================================
; Banks 0-6. Each starts with a routine that says which bank it is.
; =======================================================================
        SEG code
        MAC ROMBANK             ; {1}: which
        ORG {1} * $800
        RORG $F000
        lda #$C0+{1}
        rts
        ENDM

        ROMBANK 0
        INCBIN "m0_fill0.bin"
        ROMBANK 1
        INCBIN "m0_fill1.bin"
        ROMBANK 2
        INCBIN "m0_fill2.bin"
        ROMBANK 3
        INCBIN "m0_fill3.bin"
        ROMBANK 4
        INCBIN "m0_fill4.bin"
        ROMBANK 5
        INCBIN "m0_fill5.bin"
        ROMBANK 6
        INCBIN "m0_fill6.bin"

; =======================================================================
; The last 2K. Its first 512 bytes are never seen: the RAM bank sits there.
; =======================================================================
        ORG $3800
        RORG $F800
        ds 512, $FF

; ---- the font, upside down, eight bytes each, all in one page -----------------
Font
G_SP    = 0
        .byte $00,$00,$00,$00,$00,$00,$00,0
G_DOT   = 8
        .byte $18,$18,$00,$00,$00,$00,$00,0
G_0     = 16
        .byte $3C,$66,$76,$7E,$6E,$66,$3C,0
G_1     = 24
        .byte $3C,$18,$18,$18,$18,$38,$18,0
G_2     = 32
        .byte $7E,$30,$18,$0C,$06,$66,$3C,0
G_3     = 40
        .byte $3C,$66,$06,$1C,$06,$66,$3C,0
G_4     = 48
        .byte $0C,$0C,$7E,$4C,$2C,$1C,$0C,0
G_5     = 56
        .byte $3C,$66,$06,$06,$7C,$60,$7E,0
G_6     = 64
        .byte $3C,$66,$66,$7C,$60,$60,$3C,0
G_7     = 72
        .byte $18,$18,$18,$0C,$0C,$06,$7E,0
G_8     = 80
        .byte $3C,$66,$66,$3C,$66,$66,$3C,0
G_9     = 88
        .byte $3C,$06,$06,$3E,$66,$66,$3C,0
G_A     = 96
        .byte $66,$66,$7E,$66,$66,$3C,$18,0
G_E     = 104
        .byte $7E,$60,$60,$7C,$60,$60,$7E,0
G_F     = 112
        .byte $60,$60,$60,$7C,$60,$60,$7E,0
G_I     = 120
        .byte $3C,$18,$18,$18,$18,$18,$3C,0
G_K     = 128
        .byte $66,$6C,$78,$70,$78,$6C,$66,0
G_L     = 136
        .byte $7E,$60,$60,$60,$60,$60,$60,0
G_M     = 144
        .byte $42,$42,$42,$5A,$7E,$66,$42,0
G_N     = 152
        .byte $42,$46,$4E,$5E,$7A,$72,$62,0
G_O     = 160
        .byte $3C,$66,$66,$66,$66,$66,$3C,0
G_P     = 168
        .byte $60,$60,$60,$7C,$66,$66,$7C,0
G_R     = 176
        .byte $66,$6C,$78,$7C,$66,$66,$7C,0
G_S     = 184
        .byte $3C,$66,$06,$3C,$60,$66,$3C,0
G_T     = 192
        .byte $18,$18,$18,$18,$18,$18,$7E,0
G_X     = 200
        .byte $66,$66,$3C,$18,$3C,$66,$66,0
FontEnd
        IF Font != $FA00
        ECHO "the font must start a page"
        ERR
        ENDIF

; ---- the picture: six characters, seven lines -----------------------------
; Y counts the lines down. The four late writes land on cycles 47, 50, 53
; and 56, which suits sprites that start at pixel 60 to 65.
        SUBROUTINE
Glyphs
        ldy #6
.k      sty tmpy                ; 67
        lda (p0),y              ; 72
        sta WSYNC               ; 75
        sta GRP0                ; 3
        lda (p0+2),y            ; 8
        sta GRP1                ; 11
        lda (p0+4),y            ; 16
        sta GRP0                ; 19
        lda (p0+6),y            ; 24
        sta ptr                 ; 27   ptr is free while the picture is drawn
        lda (p0+8),y            ; 32
        tax                     ; 34
        lda (p0+10),y           ; 39
        tay                     ; 41
        lda ptr                 ; 44
        sta GRP1                ; 47
        stx GRP0                ; 50
        sty GRP1                ; 53
        sta GRP0                ; 56
        ldy tmpy                ; 59
        dey                     ; 61
        bpl .k                  ; 64
GlyphsEnd
        sta WSYNC
        lda #0
        sta GRP0
        sta GRP1
        sta GRP0
        rts
        IF >Glyphs != >GlyphsEnd
        ECHO "the glyph loop crosses a page"
        ERR
        ENDIF

; =======================================================================
        SUBROUTINE
Reset
        sei
        cld
        ldx #0
        txa
.clr    sta $00,x               ; the TIA and all of RAM
        inx
        bne .clr
        dex
        txs

        lda #>Font
        ldx #10
.hi     sta p0+1,x
        dex
        dex
        bpl .hi
        lda #R_RES
        sta res
        lda #S_TITLE
        sta st+R_TITLE
        lda #S_RUN
        sta st+R_RES
        lda #S_OK
        sta st+R_RES+1
        lda #S_BAD
        sta st+R_RES+2
        lda #120                ; a second of picture before any switching
        sta delay
        lda #SLOW
        sta wait
        ; tens and ones start as 0, which is the blank glyph

        lda #3                  ; three copies, close together
        sta NUSIZ0
        sta NUSIZ1
        lsr                     ; 1
        sta VDELP0
        sta VDELP1
        sta WSYNC
        ldx #7                  ; 2
.pos    dex
        bne .pos                ; 36
        bit tmpy                ; 39
        sta RESP0               ; 42: pixel 63
        sta RESP1               ; 45: pixel 72, moved left to 71 below
        lda #$10
        sta HMP1
        sta WSYNC
        sta HMOVE

; =======================================================================
Frame
        lda #2
        sta VBLANK
        sta WSYNC
        sta VSYNC
        sta WSYNC
        sta WSYNC
        lda #0
        sta WSYNC
        sta VSYNC
        lda #43
        sta TIM64T
        jsr Work
.vb     bit TIMINT              ; bit 7 is set when the time is up
        bpl .vb
        lda #0
        sta WSYNC
        sta VBLANK
        ldx #6                  ; 180 lines of rows, 6 above and 6 below
.top    sta WSYNC
        dex
        bne .top

        stx line
; one row: 12 lines
.row    sta WSYNC               ; 1
        ldx line
        cpx #R_RES
        bne .lab
        ldx res
.lab    lda LabA,x
        sta p0
        lda LabB,x
        sta p0+2
        lda LabC,x
        sta p0+4
        lda LabD,x
        sta p0+6
        sta WSYNC               ; 2
        lda st,x
        asl
        tay
        lda Marks,y
        sta p0+8
        lda Marks+1,y
        sta p0+10
        cpx #R_RES
        bcc .col
        lda tens                ; the last row ends in the count
        sta p0+8
        lda ones
        sta p0+10
.col    sta WSYNC               ; 3
        ldy st,x
        lda Colours,y
        cpx now
        bne .set
        lda #C_NOW
.set    sta COLUP0
        sta COLUP1
        jsr Glyphs              ; 4-11
        sta WSYNC               ; 12
        inc line
        lda line
        cmp #ROWS
        bne .row

        ldx #6
.bot    sta WSYNC
        dex
        bne .bot
        lda #2
        sta VBLANK
        lda #35
        sta TIM64T
        jsr Work
.os     bit TIMINT
        bpl .os
        jmp Frame

; =======================================================================
; Work: one small piece of the test. Called twice a frame, off screen.
; =======================================================================
        SUBROUTINE
Work    lda delay
        beq .on
        dec delay
        rts
.on     ldx step
        lda Steps,x
        and #$0F
        sta arg
        lda phase
        bne .do
        ; first call for this step: put the row on screen, touch nothing
        inc phase
        lda Rows,x
        tay
        sty now
        lda st,y
        cmp #S_BAD              ; a failure stays on screen
        beq .keep
        lda #S_RUN
        sta st,y
.keep   lda wait
        sta delay
        lda #0
        sta pos
        sta hi
        sta s1
        sta s2
        sta bad
        rts
.do     lda Steps,x
        lsr
        lsr
        lsr
        lsr
        tax
        lda JumpHi,x
        pha
        lda JumpLo,x
        pha
        rts

; ---- the four RAM banks --------------------------------------------------
; Each byte gets its own address, crossed with a number for its bank. All
; four banks are filled before any is checked, so a bank that is really
; another one shows up.
        SUBROUTINE
DoFill  jsr RamKey
.l      txa
        eor key
        sta RAM_W,x
        inx
        dey
        bne .l
        beq RamNext
DoCheck jsr RamKey
.l2     txa
        eor key
        cmp RAM_R,x
        bne .no
.back   inx
        dey
        bne .l2
RamNext stx pos
        cpx #0
        beq .fin
        rts
.fin    jmp Done
.no     lda #1
        sta bad
        bne .back

; Map the RAM bank and work out its key. X: where to start. Y: how many.
RamKey  ldx arg
        lda RAMSEL,x
        lda Keys,x
        eor flip
        sta key
        ldx pos
        ldy #CHUNK
        rts

; ---- a switchable ROM bank -------------------------------------------------
        SUBROUTINE
DoRom   lda $FFE5               ; go elsewhere first. These bytes, AD E5 FF, are
        ldx arg                 ; also what emulators and carts know E7 by.
        lda ROMSEL,x
        lda hi
        ora #$F0
        jsr Sum
        lda hi
        cmp #8
        bne Rts
        ldx arg
        jsr Compare
        lda bad
        bne .d                  ; do not run code that is not there
        jsr $F000
        sec
        sbc #$C0
        cmp arg
        beq .d
        inc bad
.d      jmp Done

; ---- the ROM that is always there: $FA00-$FFBF --------------------------------
        SUBROUTINE
DoFix   lda hi
        clc
        adc #$FA
        jsr Sum
        lda hi
        cmp #5
        bne Rts
        lda pos
        cmp #$C0
        bne Rts
        ldx #7
        jsr Compare
        jmp Done

; Add CHUNK bytes from page A, offset pos, to the sums, and move on.
        SUBROUTINE
Sum     sta ptr+1
        lda pos
        sta ptr
        ldy #0
.l      lda (ptr),y
        clc
        adc s1
        sta s1
        clc
        adc s2
        sta s2
        iny
        cpy #CHUNK
        bne .l
        lda pos
        clc
        adc #CHUNK
        sta pos
        bcc Rts
        inc hi
Rts     rts

        SUBROUTINE
Compare lda s1
        cmp Sums1,x
        bne .no
        lda s2
        cmp Sums2,x
        beq Rts
.no     inc bad
        rts

; ---- the spare 1K, a page at a time ------------------------------------------
        SUBROUTINE
DoFillK lda #LOW_W
        jsr LowKey
.l      tya
        eor key
        sta (ptr),y
        iny
        dex
        bne .l
        beq LowNext
DoChkK  lda #LOW_R
        jsr LowKey
.l2     tya
        eor key
        cmp (ptr),y
        beq .ok
        lda #1
        sta bad
.ok     iny
        dex
        bne .l2
LowNext sty pos
        cpy #0
        bne Rts
        beq Done

LowKey  clc
        adc arg
        sta ptr+1
        lda #0
        sta ptr
        lda RAM1K
        ldx arg
        lda Keys+4,x
        eor flip
        sta key
        ldy pos
        ldx #CHUNK
        rts

; ---- the end of a step ------------------------------------------------------
        SUBROUTINE
Done    ldy now
        lda bad
        beq .good
        lda #S_BAD
        sta st,y
        cpy #R_1K               ; the game does not need the 1K
        beq .next
        lda #R_RES+2
        sta res
        lda #0
        sta tens
        sta ones
        beq .next
.good   lda st,y
        cmp #S_BAD
        beq .next
        ldx step
        lda Steps,x             ; a fill proves nothing yet
        and #$F0
        beq .next
        cmp #T_FILLK
        beq .next
        lda #S_OK
        sta st,y
.next   lda #0
        sta phase
        inc step
        ldx step
        lda Steps,x
        cmp #T_END
        bne .r
        lda #0
        sta step
        lda #1
        sta wait
        lda flip
        eor #$FF
        sta flip
        bne .r                  ; half a round: now the other way up
        lda res
        cmp #R_RES+2
        beq .r
        lda #R_RES+1
        sta res
        lda bcd                 ; count to 99 and stay there
        cmp #$99
        beq .r
        sed
        clc
        adc #1
        cld
        sta bcd
        pha
        lsr
        lsr
        lsr
        lsr
        jsr Digit
        sta tens
        pla
        and #$0F
        jsr Digit
        sta ones
.r      rts

Digit   clc                     ; a number to its glyph
        adc #G_0/8
        asl
        asl
        asl
        rts

; =======================================================================
; Tables
; =======================================================================
JumpHi  .byte >(DoFill-1),>(DoCheck-1),>(DoRom-1),>(DoFix-1),>(DoFillK-1),>(DoChkK-1)
JumpLo  .byte <(DoFill-1),<(DoCheck-1),<(DoRom-1),<(DoFix-1),<(DoFillK-1),<(DoChkK-1)

Steps   .byte T_FILL,T_FILL+1,T_FILL+2,T_FILL+3
        .byte T_ROM,T_ROM+1,T_ROM+2,T_ROM+3,T_ROM+4,T_ROM+5,T_ROM+6
        .byte T_FIX
        .byte T_CHECK,T_CHECK+1,T_CHECK+2,T_CHECK+3
        .byte T_FILLK,T_FILLK+1,T_FILLK+2,T_FILLK+3
        .byte T_CHKK,T_CHKK+1,T_CHKK+2,T_CHKK+3
        .byte T_END
Rows    .byte R_RAM,R_RAM+1,R_RAM+2,R_RAM+3
        .byte R_ROM,R_ROM+1,R_ROM+2,R_ROM+3,R_ROM+4,R_ROM+5,R_ROM+6
        .byte R_FIX
        .byte R_RAM,R_RAM+1,R_RAM+2,R_RAM+3
        .byte R_1K,R_1K,R_1K,R_1K
        .byte R_1K,R_1K,R_1K,R_1K

Keys    .byte $00,$53,$A6,$F9,$35,$66,$93,$CC

Colours .byte C_WAIT,C_RUN,C_OK,C_BAD,C_NOW
Marks   .byte G_SP,G_SP, G_DOT,G_DOT, G_O,G_K, G_N,G_O, G_M,G_0

;             title RAM           ROM                          FIX   1K    TEST  PASS  FAIL
LabA    .byte G_E,  G_R,G_R,G_R,G_R, G_R,G_R,G_R,G_R,G_R,G_R,G_R, G_F,  G_1,  G_T,  G_P,  G_F
LabB    .byte G_7,  G_A,G_A,G_A,G_A, G_O,G_O,G_O,G_O,G_O,G_O,G_O, G_I,  G_K,  G_E,  G_A,  G_A
LabC    .byte G_SP, G_M,G_M,G_M,G_M, G_M,G_M,G_M,G_M,G_M,G_M,G_M, G_X,  G_SP, G_S,  G_S,  G_I
LabD    .byte G_SP, G_0,G_1,G_2,G_3, G_0,G_1,G_2,G_3,G_4,G_5,G_6, G_SP, G_SP, G_T,  G_S,  G_L

CodeEnd
        ECHO "M0: bytes free in the fixed ROM:", [$FFC0 - CodeEnd]d
        IF CodeEnd > $FFC0
        ECHO "too much code"
        ERR
        ENDIF

; The sums, left out of the sum of the fixed ROM. m0_rom.py fills them in.
        ORG $3FC0, $FF
        RORG $FFC0
Sums1   ds 8, 0
Sums2   ds 8, 0

; $FFE0-$FFEB are the hotspots. Nothing may be there, or run up to there.
        ORG $3FFA, $FF
        RORG $FFFA
        .word Reset
        .word Reset
        .word Reset
