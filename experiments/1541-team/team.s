; C64 BASIC stub, KERNAL serial calls and a relocatable drive routine.
.ifndef DRIVE_MASK
DRIVE_MASK = $0f
.endif
.assert DRIVE_MASK > 0 .and DRIVE_MASK < 255, error, "both machines need work"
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
entry:  lda #DRIVE_MASK
.include "search.inc"
.assert * - entry <= base - $0500, error, "drive code exceeds work area"
.endscope

.segment "HOST"
        .word $0801
        .word endline, 10
        .byte $9e, "2061", 0
endline:.word 0
main:   lda #3
        sta rounds
solo_start:
        lda #$ff
        jsr host_search
solo_end:
        lda host_count
        sta solo
        dec rounds
        bne solo_start
        lda #3
        sta rounds

; Four M-W commands install the copy linked to run at $0500.
upload: lda #0
        sta STATUS
        sta offset
chunk:  jsr send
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
        lda STATUS
        beq launch
        jmp failure

launch: lda #0
        sta STATUS
        jsr send
        lda #'U'
        jsr CIOUT
        lda #'3'
        jsr CIOUT
flush:  jsr UNLSN           ; send the buffered 3 and release the bus
local:  lda #($ff ^ DRIVE_MASK)
        jsr host_search

; The first LISTEN can wait for the drive. Read count followed by CR.
join:   jsr send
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
        lda #8
        jsr TALK
        lda #$6f
        jsr TKSA
        jsr ACPTR
        sta remote
        jsr ACPTR
        sta terminator
        jsr UNTLK
        clc
        lda remote
        adc host_count
        sta combined
done:   lda STATUS
        cmp #$40            ; end of information and no serial error
        bne failure
        lda terminator
        cmp #13
        bne failure
        lda combined
        cmp solo
        bne failure
        dec rounds
        bne launch
        ldx #text_solo-texts
        jsr print
        ldx solo
        jsr number
        ldx #text_host-texts
        jsr print
        ldx host_count
        jsr number
        ldx #text_drive-texts
        jsr print
        ldx remote
        jsr number
        ldx #text_both-texts
        jsr print
        ldx combined
        jsr number
success:rts
failure:ldx #text_error-texts
        jmp print
send:   lda #8
        jsr LISTEN
        lda #$6f
        jmp SECOND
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
rounds: .byte 0
offset: .byte 0
remaining: .byte 0
solo:   .byte 0
remote: .byte 0
combined: .byte 0
terminator: .byte 0
.scope host
base = $c000
.include "search.inc"
.endscope
host_search = host::search
host_count = host::count
hit = host::match
texts:
text_solo: .byte 13,"EIGHT QUEENS  /  THREE RUNS",13,13,"SOLO C64      ",0
text_host: .byte "SHARED C64    ",0
text_drive:.byte "SHARED 1541   ",0
text_both: .byte "TOTAL         ",0
text_error:.byte "CHECK DRIVE 8",13,0
.assert * - texts < 256, error, "text offsets must fit in X"
.export main, solo_start, solo_end, upload, launch, flush, local, join, done
.export solo, success, failure, host_count, hit
