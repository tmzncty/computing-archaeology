; A = starting row (0..4). Render every fifth row, working out from
; the real axis. Both machines use this code with private absolute RAM.
cx      = work
cy      = work+2
zx      = work+4
zy      = work+6
ax      = work+8
ay      = work+10
xx      = work+12
yy      = work+14
factor  = work+16
high    = work+17
low     = work+18
steps   = work+19
packed  = work+20
pixels  = work+21
offset  = work+22
rows    = work+23

render: cld
        asl
        sta cy
        asl
        adc cy
        adc #3
        sta cy
        lda #0
        sta cy+1
        sta rows
        sta offset
        lda #>output
        sta put+2
line:   lda #<(-552)
        sta cx
        lda #>(-552)
        sta cx+1
        lda #160
        sta pixels
pixel:  ldx #3
copy:   lda cx,x
        sta zx,x
        dex
        bpl copy
        lda #1
        sta steps
        jsr escape
        asl packed
        asl packed
        ora packed
        sta packed
        clc
        lda cx
        adc #5
        sta cx
        bcc same
        inc cx+1
same:   dec pixels
        lda pixels
        and #3
        bne pixel
        ldx offset
        lda packed
put:    sta output,x
        inc offset
        lda pixels
        bne pixel

.if .defined(ON_C64)
        jsr paint
.endif
        inc rows
sample: lda rows
        cmp #10
        beq finished
        cmp #5
        bne more
        inc put+2             ; start a fresh page after five lines
        lda #0
        sta offset
more:   clc
        lda cy
        adc #30
        sta cy
        bcc advance
        inc cy+1
advance:jmp line
finished:
        rts

; Signed components in units of 1/256. Reject magnitudes >= 2 before
; multiplying so both unsigned factors always fit in nine bits.
escape: ldx #2
absval: lda zx+1,x
        bmi negative
        sta ax+1,x
        lda zx,x
        sta ax,x
        jmp range
negative:
        sec
        lda #0
        sbc zx,x
        sta ax,x
        lda #0
        sbc zx+1,x
        sta ax+1,x
range:  lda ax+1,x
        cmp #2
        bcs outside
        dex
        dex
        beq absval
        ldx #0
        ldy #0
        jsr mul
        sta xx
        lda high
        sta xx+1
        ldx #2
        ldy #2
        jsr mul
        sta yy
        clc
        adc xx
        lda high
        sta yy+1
        adc xx+1
        cmp #4
        bcc update
outside:
        lda steps
        cmp #4
        bcc dark
        cmp #7
        bcc light
        lda #3
        rts
light:  lda #2
        rts
dark:   lda #1
        rts
update: inc steps
        lda steps
        cmp #25
        bcc product
        lda #0
        rts
product:
        ; Restore the sign after truncation, then double xy.
        ldx #0
        ldy #2
        jsr mul
        asl
        sta low
        rol high
        lda zx+1
        eor zy+1
        bmi subtract
        clc
        lda cy
        adc low
        sta zy
        lda cy+1
        adc high
        jmp set_y
subtract:
        sec
        lda cy
        sbc low
        sta zy
        lda cy+1
        sbc high
set_y:  sta zy+1
        sec
        lda xx
        sbc yy
        sta zx
        lda xx+1
        sbc yy+1
        sta zx+1
        clc
        lda zx
        adc cx
        sta zx
        lda zx+1
        adc cx+1
        sta zx+1
        jmp escape

; floor(abs[X] * abs[Y] / 256) in high:A. After eight right shifts
; the ninth bit of the multiplier contributes a whole multiplicand.
mul:    lda ax,x
        sta factor
        lda ax+1,x
        sta ninth
        ldx #8
        lda #0
        sta high
bitloop:lsr factor
        bcc shift
        clc
        adc ax,y
        sta low
        lda high
        adc ax+1,y
        sta high
        lda low
shift:  lsr high
        ror
        dex
        bne bitloop
        ldx ninth
        beq return
        clc
        adc ax,y
        sta low
        lda high
        adc ax+1,y
        sta high
        lda low
return: rts
ninth   = work+24
