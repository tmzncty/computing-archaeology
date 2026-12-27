; Y is the worker number, 0 through DRIVES. The host gets the last number.
; The gaps count occupied rows before each of the two empty rows.
count   = base
gap1    = base + 2
gap2    = base + 3
cols    = base + 4
left    = base + 12
right   = base + 20
pending = base + 28
queen   = base + 36
jobs    = base + 37

solve:  cld
        lda #0
        sta count
        sta count+1
        sta jobs
        sta gap1
outer:  lda gap1
        sta gap2
inner:  dey
        bpl next
        jsr search
        inc jobs
job_end:ldy #DRIVES          ; skip the other workers' jobs
next:   inc gap2
        lda gap2
        cmp #9
        bcc inner
        inc gap1
        lda gap1
        cmp #9
        bcc outer
        rts

; As in the one-drive solver, one bit per column, low bit first.
search: ldx #0
        stx cols
        stx left
        stx right
enter:  lda cols,x
        ora left,x
        ora right,x
        eor #$ff
        sta pending,x
retry:  lda pending,x
        beq back
        sta queen
        dec pending,x
        and pending,x
        sta pending,x
        eor queen
        sta queen
        cpx #7
        bne extend
        inc count
        bne retry
        inc count+1
        jmp retry

extend: ora cols,x
        sta cols+1,x
        lda queen
        ora left,x
        asl
        sta left+1,x
        lda queen
        ora right,x
        lsr
        sta right+1,x
        inx
        cpx gap1
        bne second
        asl left,x           ; an empty row shifts both diagonals once more
        lsr right,x
second: cpx gap2
        bne enter
        asl left,x           ; both gaps may precede this same occupied row
        lsr right,x
        jmp enter
back:   dex
        bpl retry
        rts
