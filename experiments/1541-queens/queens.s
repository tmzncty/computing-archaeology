; Eight queens for Commodore drive buffer 2. Link at $0500.
.export start, placed, found, total, board

total   = $058f
first   = total + 1
visits  = first + 8
board   = visits + 64
cols    = board + 8
left    = cols + 8
right   = left + 8
pending = right + 8

start:  cld
        lda #0
        ldx #$70
clear:  sta total,x
        dex
        bpl clear
        inx                 ; row zero

enter:  lda cols,x
        ora left,x
        ora right,x
        eor #$ff
        sta pending,x

retry:  lda pending,x
        beq back
        sta board,x
        dec pending,x
        and pending,x       ; clear the lowest available bit
        sta pending,x
        eor board,x         ; recover that bit alone
        sta board,x
placed: cpx #7
        beq found

        ora cols,x
        sta cols+1,x
        lda board,x
        ora left,x
        asl
        sta left+1,x
        lda board,x
        ora right,x
        lsr
        sta right+1,x
        inx
        bne enter
back:   dex
        bpl retry
        rts

found:  lda total
        bne tally
        ldy #7
copy:   lda board,y
        sta first,y
        dey
        bpl copy

tally:  inc total
        ldx #0
        ldy #0
row:    lda board,x
column: lsr
        bcs hit
        iny
        bne column
hit:    lda visits,y        ; carry still holds the queen bit
        adc #0
        sta visits,y
        tya
        ora #7              ; last square of this row
        tay
        iny
        inx
        cpx #8
        bne row
        dex
        jmp retry

.assert * - start <= total - $0500, error, "code overlaps result"
.assert pending + 8 = $0600, error, "workspace must end at page boundary"
