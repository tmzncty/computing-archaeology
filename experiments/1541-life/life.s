; Five 40-by-5 strips of Life, with a C64 coordinating the 1541s.
SOLO = 0
FULL = 1
EDGES = 2
CUT = 3
.ifndef MODE
MODE = EDGES
.endif
.ifndef DEMO
DEMO = 1
.endif
.ifndef STEPS
STEPS = 64
.endif
.assert MODE >= SOLO .and MODE <= CUT, error, "MODE must be 0 to 3"
.assert STEPS >= 1 .and STEPS <= 255, error, "STEPS must be 1 to 255"

LISTEN  = $ffb1
SECOND  = $ff93
CIOUT   = $ffa8
UNLSN   = $ffae
TALK    = $ffb4
TKSA    = $ff96
ACPTR   = $ffa5
UNTLK   = $ffab
STATUS  = $90
.import __DRIVE_LOAD__, __DRIVE_SIZE__

.segment "DRIVE"
.scope disk
input   = $0300
band    = $0384
bits    = $03b0
bytes   = $03b1
count   = $03b2
cells   = $03c0
entry:  jmp worker            ; U3
restore:lda $78               ; U4
        eor #$60
        sta $77
        rts
worker: lda $78               ; distinct TALK addresses survive a broadcast
        and #3
        tax
.if ::MODE = ::EDGES .or ::MODE = ::CUT
        lda generation
        bne edges
.endif
        ; Wrap row zero after row 24 so drive 11 also reads 35 bytes.
whole:  ldy #4
wrap:   lda input,y
        sta input+125,y
        dey
        bpl wrap
        ldy start,x
        ldx #0
copy:   lda input,y
        sta band,x
        iny
        inx
        cpx #35
        bne copy
.if ::MODE = ::EDGES
        beq advance
edges:  ldy edge,x
        ldx #0
halos:  lda input,y
        sta band,x
        lda input+20,y
        sta band+30,x
        iny
        inx
        cpx #5
        bne halos
.elseif ::MODE = ::CUT
        ; Negative control. Discard the two incoming neighbor rows.
edges:  ldx #4
        lda #0
clear:  sta band,x
        sta band+30,x
        dex
        bpl clear
.endif
advance:
        inc generation
        jmp update
generation: .byte 0
start:  .byte 20,45,70,95
edge:   .byte 0,5,10,15
.include "step.inc"
.endscope
.assert __DRIVE_SIZE__ < 256, lderror, "shared uploader needs a one-byte length"

.segment "HOST"
        .word $0801
        .word endline, 10
        .byte $9e, "2061", 0
endline:.word 0

; Keep all 125 bytes of the previous generation intact until the last
; strip arrives. Pad the first and last rows for wraparound.
board   = $c105
future  = $c200
borders = $c300
main:   lda #0
        sta STATUS
        sta tick
        sta $d020
        sta $d021
        lda #1
        sta $cc
        ldx #124
seed:   lda pattern,x
        sta board,x
        dex
        bpl seed
        ldx #199
palette:
.repeat 5, I
        lda colors+I
        sta $d800+200*I,x
.endrepeat
        dex
        cpx #255
        bne palette
        jsr show
.if MODE <> SOLO
        lda #9
        jsr set_listener
        lda #10
        jsr set_listener
        lda #11
        jsr set_listener
        lda #8
        jsr upload
        lda STATUS
        beq round
        jmp failure
.endif

round:  lda #0
        sta STATUS
        sta pos
        ldx #4
wrap:   lda board+120,x
        sta board-5,x
        lda board,x
        sta board+125,x
        dex
        bpl wrap
.if MODE <> SOLO
        jsr broadcast
launch: lda #8
        jsr start
.endif

local:  ldy pos
        ldx #0
fill:   lda board-5,y
        sta working,x
        iny
        inx
        cpx #35
        bne fill
.if MODE = CUT
        ldx #4
        lda #0
clear:  sta working,x
        sta working+30,x
        dex
        bpl clear
.endif
        jsr host_update
        ldy pos
        ldx #0
save:   lda working+5,x
        sta future,y
        iny
        inx
        cpx #25
        bne save
        sty pos
.if MODE = SOLO
        cpy #125
        bne local
.else
        ; All four drives prepare a reply to this single M-R command.
join:   lda #8
        jsr send
        ldx #0
command:
        txa
        pha
        lda read,x
        jsr CIOUT
        pla
        tax
        inx
        cpx #6
        bne command
        jsr UNLSN
        lda STATUS
        bne failure
        lda #8
        sta device
listen: jsr receive
        bcs failure
        inc device
        lda device
        cmp #12
        bne listen
.endif
commit: ldx #124
install:lda future,x
        sta board,x
        dex
        bpl install
        jsr show
        inc tick
drawn:  lda tick
        cmp #STEPS
        beq finish
        jmp round
finish:
.if MODE <> SOLO
        jsr restore
.endif
done:   lda #0
        sta $c6
        ldx #3
raster: bit $d011
        bpl raster
blank:  bit $d011
        bmi blank
        dex
        bne raster
ready:  jsr $ffe4
        cmp #32
        bne ready
        jsr $ff81
        rts
failure:
.if MODE <> SOLO
        jsr restore
.endif
        lda #2
        sta $d020
        jmp ready

; Screen code $20 for a dead cell, $a0 for a live one.
show:   lda #4
        sta plot+2
        ldx #0
        ldy #0
group:  lda board,x
        sta mask
        lda #8
        sta bits
point:  asl mask
        lda #$20
        bcc plot
        lda #$a0
plot:   sta $0400,y
        iny
        bne same
        inc plot+2
same:   dec bits
        bne point
        inx
        cpx #125
        bne group
        rts

.scope host
band    = $c000
bits    = $c030
bytes   = $c031
count   = $c032
cells   = $c400
.include "step.inc"
.endscope
host_update = host::update
working = host::band

.if MODE <> SOLO
.include "../1541-pair/broadcast.inc"

; The first round distributes the seed. FULL repeats the entire board.
; Otherwise two 20-byte packets carry the rows above and below the drives.
broadcast:
.if MODE <> FULL
        lda tick
        beq whole
        ldx #4
gather:
.repeat 4, I
        lda board+20+25*I,x
        sta borders+5*I,x
        lda board+((50+25*I) .mod 125),x
        sta borders+20+5*I,x
.endrepeat
        dex
        bpl gather
        lda #<borders
        ldy #>borders
        ldx #20
        jsr configure
        jsr write
        jmp write
.endif
whole:  lda #<board
        ldy #>board
        ldx #25
        jsr configure
again:  jsr write
        lda index
        cmp #125
        bne again
        rts

configure:
        sta get+1
        sty get+2
        stx size
        lda #0
        sta index
        rts
write:  lda #8
        jsr send
        lda #'M'
        jsr CIOUT
        lda #'-'
        jsr CIOUT
        lda #'W'
        jsr CIOUT
        lda index
        jsr CIOUT
        lda #3
        jsr CIOUT
        lda size
        sta remaining
        jsr CIOUT
more:   ldx index
get:    lda $ffff,x
        jsr CIOUT
        inc index
        dec remaining
        bne more
        jmp UNLSN

receive:lda #0
        sta STATUS
        sta index
        lda device
        jsr TALK
        lda #$6f
        jsr TKSA
byte:   jsr ACPTR
        ldx pos
        sta future,x
        lda STATUS
        bne bad
        inc pos
        inc index
        lda index
        cmp #25
        bne byte
        jsr ACPTR
        sta terminator
        jsr UNTLK
        lda STATUS
        cmp #$40
        bne error
        lda terminator
        cmp #13
        bne error
        clc
        rts
bad:    jsr UNTLK
error:  sec
        rts

restore:lda #8
        jsr send
        lda #'U'
        jsr CIOUT
        lda #'4'
        jsr CIOUT
        jmp UNLSN

read:   .byte "M-R", <(disk::band+5), >(disk::band+5), 25
device: .byte 0
offset: .byte 0
remaining: .byte 0
size:   .byte 0
index:  .byte 0
terminator: .byte 0
.export launch, join
.endif

pos:    .byte 0
tick:   .byte 0
mask:   .byte 0
bits:   .byte 0
colors: .byte 3,13,7,10,4
pattern:
.include "seeds.inc"
drive_tick = disk::generation
.export main, round, local, commit, drawn, finish, done, ready, failure, tick, drive_tick
