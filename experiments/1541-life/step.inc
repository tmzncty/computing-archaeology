; Expand seven packed rows, including one row from each neighbor.
; The two extra columns on each row wrap horizontally.
update: cld
        lda #>cells
        sta store+2
        ldy #0
        ldx #0
row:    lda band+4,y
        and #1
        jsr put
        lda #5
        sta bytes
octet:  lda band,y
        sta bits
        lda #8
        sta count
unpack: asl bits
        lda #0
        rol
        jsr put
        dec count
        bne unpack
        iny
        dec bytes
        bne octet
        lda band-5,y
        asl
        lda #0
        rol
        jsr put
        cpy #35
        bne row

; X points to the northwest neighbor of each target. The largest
; possible sum is eight. Write only to the packed middle five rows.
        ldx #0
        ldy #5
line:   lda #40
        sta count
cell:   clc
        lda cells,x
        adc cells+1,x
        adc cells+2,x
        adc cells+42,x
        adc cells+44,x
        adc cells+84,x
        adc cells+85,x
        adc cells+86,x
        cmp #3
        beq pack              ; exactly three sets the carry
        cmp #2
        bne dead
        lda cells+43,x
        lsr                   ; with two, keep the old bit
        jmp pack
dead:   clc
pack:   lda band,y
        rol
        sta band,y
        inx
        dec count
        lda count
        and #7
        bne cell
        iny
        lda count
        bne cell
        inx
        inx
        cpy #30
        bne line
        rts

put:
store:  sta cells,x
        inx
        bne done
        inc store+2
done:   rts
