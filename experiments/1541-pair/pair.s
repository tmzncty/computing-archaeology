; One C64, two idle 1541s at device 8 and 9. Use a fresh VICE session.
; MODE 0 sends separate commands, 1 shares the start, 2 also shares the upload.
.ifndef MODE
MODE = 2
.endif
.assert MODE >= 0 .and MODE <= 2, error, "unknown launch mode"

MASK8   = $43                ; A B G
MASK9   = $8c                ; C D H
HOST    = $30                ; E F
.assert (MASK8 | MASK9 | HOST) = 255, error, "missing column"
.assert (MASK8 & MASK9) | (HOST & (MASK8 | MASK9)) = 0, error, "duplicate column"

LISTEN  = $ffb1
SECOND  = $ff93
CIOUT   = $ffa8
UNLSN   = $ffae
TALK    = $ffb4
TKSA    = $ff96
ACPTR   = $ffa5
UNTLK   = $ffab
CHROUT  = $ffd2
LINPRT  = $bdcd
STATUS  = $90
.import __DRIVE_LOAD__, __DRIVE_SIZE__

.segment "DRIVE"
.scope disk
base = $05c0
entry:  lda $78             ; TALK address stays unique
        eor #$60
        sta $77             ; restore normal LISTEN address immediately
        tax
        lda #MASK8
        cpx #$28
        beq run
        lda #MASK9
run:
.include "../1541-team/search.inc"
.assert * - entry <= base - $0500, error, "code overlaps search state"
.endscope

.segment "HOST"
        .word $0801
        .word endline, 10
        .byte $9e, "2061", 0
endline:.word 0
main:   lda #0
        sta STATUS
.if MODE = 2
        jsr alias
.else
        lda #9
        jsr upload
.endif
        lda #8
        jsr upload
ready:  nop
.if MODE = 1
        jsr alias
.endif
launch: lda #8
        jsr start
after8: nop
.if MODE = 0
        lda #9
        jsr start
.endif
local:  lda #HOST
        jsr host_search
join:   lda STATUS
        bne failure
        lda #8
        jsr result
        bcs failure
        sta eight
        ldx #0              ; allow turnaround between talkers
rest:   dex
        bne rest
        lda #9
        jsr result
        bcs failure
        sta nine
        clc
        adc eight
        adc host_count
        sta total
done:   cmp #92
        bne failure
        ldx #0
        jsr print
        ldx host_count
        jsr number
        ldx #unit8-texts
        jsr print
        ldx eight
        jsr number
        ldx #unit9-texts
        jsr print
        ldx nine
        jsr number
        ldx #sum-texts
        jsr print
        ldx total
        jsr number
success:rts
failure:ldx #error-texts
        jmp print

; Give device 9 the same listener byte as 8, leaving the talk byte alone.
alias:  lda #9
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

result: sta device
        lda #0
        sta STATUS
        lda device
        jsr send
        lda #'M'
        jsr CIOUT
        lda #'-'
        jsr CIOUT
        lda #'R'
        jsr CIOUT
        lda #<disk::count
        jsr CIOUT
        lda #>disk::count
        jsr CIOUT
        jsr UNLSN
        lda device
        jsr TALK
        lda #$6f
        jsr TKSA
        jsr ACPTR
        sta value
        jsr ACPTR
        sta terminator
        jsr UNTLK
        lda STATUS
        cmp #$40
        bne bad
        lda terminator
        cmp #13
        bne bad
        clc
        lda value
        rts
bad:    sec
        rts

number: lda #0
        jsr LINPRT
        lda #13
        jmp CHROUT
print:  lda texts,x
        beq exit
        jsr CHROUT
        inx
        bne print
exit:   rts
device: .byte 0
offset: .byte 0
remaining: .byte 0
value:  .byte 0
terminator: .byte 0
eight:  .byte 0
nine:   .byte 0
total:  .byte 0
.scope host
base = $c000
.include "../1541-team/search.inc"
.endscope
host_search = host::search
host_count = host::count
hit = host::match
texts:  .byte 13,"EIGHT QUEENS / THREE PROCESSORS",13,13,"C64         ",0
unit8:  .byte "1541 NO. 8  ",0
unit9:  .byte "1541 NO. 9  ",0
sum:    .byte "TOTAL       ",0
error:  .byte "CHECK DRIVES 8 AND 9",13,0
.assert * - texts < 256, error, "text offsets must fit in X"
.export main, ready, launch, after8, local, hit, join, done, success, failure, eight
