; Assemble the same search twice. A is the mask of allowed first-row columns.
; Each row remembers its remaining choices and the attacks it inherited.
count   = base
cols    = base + 1
left    = base + 9
right   = base + 17
pending = base + 25
queen   = base + 33

search: cld
        ldx #0
        stx count
        stx cols
        stx left
        stx right
        jmp choices

enter:  lda cols,x
        ora left,x
        ora right,x
        eor #$ff
choices: sta pending,x
retry:  lda pending,x
        beq back
        sta queen
        dec pending,x
        and pending,x      ; remove lowest choice
        sta pending,x
        eor queen          ; isolate its bit
        sta queen
        cpx #7
        bne extend
        inc count
match:  jmp retry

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
        bne enter
back:   dex
        bpl retry
finish: rts
