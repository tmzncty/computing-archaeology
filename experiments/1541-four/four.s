; One C64 with zero to four consecutive 1541s starting at device 8.
.ifndef DRIVES
DRIVES = 4
.endif
.assert DRIVES >= 0 .and DRIVES <= 4, error, "use 0 to 4 drives"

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
base = $05d0
entry:  lda $78
        eor #$60
        sta $77             ; restore the unit's own listener
        and #3
        tay                 ; 8 through 11 become workers 0 through 3
.include "rectangle.inc"
.assert * - entry <= base - $0500, error, "code overlaps work area"
.assert jobs < $0600, error, "work exceeds buffer 2"
.endscope

.segment "HOST"
        .word $0801
        .word endline, 10
        .byte $9e, "2061", 0
endline:.word 0
main:   lda #0
        sta STATUS
.if DRIVES > 1
        lda #9
        sta device
alias_next:
        lda device
        jsr set_listener
        inc device
        lda device
        cmp #8+DRIVES
        bcc alias_next
.endif
install:nop
.if DRIVES > 0
        lda #8
        jsr upload
.endif
launch: nop
.if DRIVES > 0
        lda #8
        jsr start
.endif
local:  ldy #DRIVES
        jsr host_solve
join:   lda STATUS
        bne failure
        lda host_count
        sta total
        lda host_count+1
        sta total+1
.if DRIVES > 0
        lda #8
read:   jsr result
        bcs failure
        lda device
        sec
        sbc #8
        asl
        tax
        lda value
        sta replies,x
        clc
        adc total
        sta total
        lda value+1
        sta replies+1,x
        adc total+1
        sta total+1
added:  inc device
        lda device
        cmp #8+DRIVES
        beq done
        ldx #0              ; turnaround between talkers
rest:   dex
        bne rest
        lda device
        jmp read
.endif
done:   lda total
        cmp #<7828
        bne failure
        lda total+1
        cmp #>7828
        bne failure
        jsr display
success:rts
failure:ldx #error-texts
        jmp print

display:ldx #0
        jsr print
        ldx host_count
        lda host_count+1
        jsr number
.if DRIVES > 0
        lda #0
        sta offset
show:   ldx #unit-texts
        jsr print
        lda offset
        lsr
        clc
        adc #8
        tax
        lda #0
        jsr LINPRT
        ldx #space-texts
        jsr print
        ldy offset
        ldx replies,y
        lda replies+1,y
        jsr number
        inc offset
        inc offset
        lda offset
        cmp #DRIVES*2
        bcc show
.endif
        ldx #sum-texts
        jsr print
        ldx total
        lda total+1
        jmp number

.include "../1541-pair/broadcast.inc"

; Read exactly two binary bytes, then the DOS carriage return.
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
        lda #2
        jsr CIOUT
        jsr UNLSN
        lda device
        jsr TALK
        lda #$6f
        jsr TKSA
        jsr ACPTR
        sta value
        jsr ACPTR
        sta value+1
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
        rts
bad:    sec
        rts

number: jsr LINPRT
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
value:  .word 0
terminator: .byte 0
total:  .word 0
replies:.res 8,0
.scope host
base = $c000
.include "rectangle.inc"
.endscope
host_solve = host::solve
host_count = host::count
job_end = host::job_end
texts:  .byte 13,"EIGHT QUEENS ON AN 8 BY 10 BOARD",13,13,"C64        ",0
unit:   .byte "1541 NO. ",0
space:  .byte "   ",0
sum:    .byte 13,"TOTAL      ",0
error:  .byte "CHECK DRIVE CONFIGURATION",13,0
.assert * - texts < 256, error, "text offsets must fit in X"
.export main, install, launch, local, job_end, join, done, success, failure, replies, total
.if DRIVES > 0
.export added
.endif
