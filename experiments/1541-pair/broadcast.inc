; C64 serial output for the two-drive and four-drive experiments.
; A holds the device for each call. The caller supplies device, offset,
; remaining, the KERNAL entry points and the linker's DRIVE segment.
; set_listener changes one unit's LISTEN address to 8, leaving TALK intact.
set_listener:
        jsr send
        ldx #0
loop:   txa
        pha
        lda packet,x
        jsr CIOUT
        pla
        tax
        inx
        cpx #7
        bne loop
        jmp UNLSN
packet: .byte "M-W",$77,0,1,$28

upload: sta device
        lda #0
        sta offset
chunk:  lda device
        jsr send
        lda #'M'
        jsr CIOUT
        lda #'-'
        jsr CIOUT
        lda #'W'
        jsr CIOUT
        lda offset
        jsr CIOUT
        lda #5
        jsr CIOUT
        lda #<__DRIVE_SIZE__
        sec
        sbc offset
        cmp #32
        bcc size_ok
        lda #32
size_ok:sta remaining
        jsr CIOUT
copy:   ldx offset
        lda __DRIVE_LOAD__,x
        jsr CIOUT
        inc offset
        dec remaining
        bne copy
        jsr UNLSN
        lda offset
        cmp #<__DRIVE_SIZE__
        bcc chunk
        rts

send:   jsr LISTEN
        lda #$6f
        jmp SECOND
start:  jsr send
        lda #'U'
        jsr CIOUT
        lda #'3'
        jsr CIOUT
        jmp UNLSN
