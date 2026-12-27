; ca65. Define SOLO=1 to make the C64 draw all five sets of lines.
.ifndef SOLO
SOLO = 0
.endif
.ifndef BATCH
BATCH = 5
.endif
.assert BATCH = 1 .or BATCH = 5, error, "read one or five rows"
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
work    = $06e0
output  = $0300
entry:  lda $78
        eor #$60
        sta $77
        and #3
        clc
        adc #1               ; drives 8..11 take workers 1..4
.include "render.inc"
.assert * - entry <= work - $0500, error, "overlap with work area"
.endscope

.segment "HOST"
        .word $0801
        .word endline, 10
        .byte $9e, "2061", 0
endline:.word 0
main:   jsr graphics
        lda #0
        sta STATUS
        sta worker
.if !SOLO
        lda #9
        sta device
alias:  lda device
        jsr send
        lda #<listen8
        ldy #>listen8
        ldx #7
        jsr packet
        inc device
        lda device
        cmp #12
        bne alias
        jsr upload
launch: lda #8
        jsr send
        lda #'U'
        jsr CIOUT
        lda #'3'
        jsr CIOUT
        jsr UNLSN
        lda STATUS
        beq local
        jmp failure
.endif
local:  lda worker
        sta row
        jsr host_render
        inc worker
.if SOLO
        lda worker
        cmp #5
        bne local
.else
join:   lda #8
        sta device
next:   lda worker
        sta row
        lda #3
        sta page
newpage:lda #0
        sta origin
block:  jsr receive
        bcs failure
incoming:lda #0
        sta source+1
        lda #$c0
        sta source+2
        lda #BATCH
        sta lines
draw:   jsr paint_line
        dec lines
        bne draw
        clc
        lda origin
        adc #40*BATCH
        sta origin
        cmp #200
        bne block
        inc page
        lda page
        cmp #5
        bne newpage
fetched:inc worker
        inc device
        lda device
        cmp #12
        bne next
.endif
done:   lda #0
        sta $d020
        sta $c6              ; ignore keys buffered during the calculation
        ; Let the VIC-II scan a complete frame before capture.
        ldx #3
frame:  bit $d011
        bpl frame
blank:  bit $d011
        bmi blank
        dex
        bne frame
ready:  jsr $ffe4
        cmp #32
        bne ready
        jsr $ff81            ; restore standard screen
        rts
failure:lda #2
        sta $d020
        jmp ready

graphics:
        lda #1
        sta $cc              ; disable the text cursor
        lda #0
        sta $d021
        tay
clear:
.repeat 32, I
        sta $2000+256*I,y
.endrepeat
        iny
        bne clear
colors: lda #$6e              ; blue, light blue
.repeat 4, I
        sta $0400+256*I,y
.endrepeat
        lda #3                ; cyan
.repeat 4, I
        sta $d800+256*I,y
.endrepeat
        iny
        bne colors
        lda #$18
        sta $d018
        sta $d016
        lda #$3b
        sta $d011
        lda #14
        sta $d020
        rts

; Scatter one packed row into two pairs of VIC-II raster lines.
paint:  lda host_put+2
        sta source+2
        sec
        lda host_offset
        sbc #40
        sta source+1
paint_line:
        ldx row
        lda top_lo,x
        sta $fb
        lda top_hi,x
        sta $fc
        lda bottom_lo,x
        sta $fd
        lda bottom_hi,x
        sta $fe
        ldx #0
        ldy #0
source: lda $c000,x
        sta ($fb),y
        sta ($fd),y
        iny
        sta ($fb),y
        sta ($fd),y
        tya
        clc
        adc #7
        tay
        bcc across
        inc $fc
        inc $fe
across: inx
        cpx #40
        bne source
        clc
        lda source+1
        adc #40
        sta source+1
        clc
        lda row
        adc #5
        sta row
        rts

.define vic(raster) ($2000 + ((raster) / 8) * 320 + ((raster) .mod 8))
top_lo:
.repeat 50, J
        .byte <vic(98-2*J)
.endrepeat
top_hi:
.repeat 50, J
        .byte >vic(98-2*J)
.endrepeat
bottom_lo:
.repeat 50, J
        .byte <vic(100+2*J)
.endrepeat
bottom_hi:
.repeat 50, J
        .byte >vic(100+2*J)
.endrepeat
.scope host
work    = $c200
output  = $c000
ON_C64  = 1
.include "render.inc"
.endscope

; Serial routines use channel 15. KERNAL calls can clobber registers.
send:   jsr LISTEN
        lda #$6f
        jmp SECOND
packet: sta fetch+1
        sty fetch+2
        stx left
send_byte:
fetch:  lda $ffff
        jsr CIOUT
        inc fetch+1
        bne sent
        inc fetch+2
sent:   dec left
        bne send_byte
        jmp UNLSN

; Send 32-byte chunks and a final short packet, one copy for all drives.
upload: lda #0
        sta address
        lda #5
        sta address+1
        lda #<__DRIVE_LOAD__
        sta ptr
        lda #>__DRIVE_LOAD__
        sta ptr+1
chunk:  lda #8
        jsr send
        ldx #0
header: txa
        pha
        lda write,x
        jsr CIOUT
        pla
        tax
        inx
        cpx #5
        bne header
        lda #32
        ldx address+1
        cpx #>(__DRIVE_SIZE__+$500-1)
        bne size
        ldx address
        cpx #<((__DRIVE_SIZE__-1) & $ffe0)
        bne size
        lda #<(((__DRIVE_SIZE__-1) & 31)+1)
size:   sta length
        jsr CIOUT
        lda ptr
        ldy ptr+1
        ldx length
        jsr packet
        clc
        lda ptr
        adc length
        sta ptr
        bcc advance
        inc ptr+1
advance:clc
        lda address
        adc length
        sta address
        bcc stop
        inc address+1
stop:   lda address+1
        cmp #>(__DRIVE_SIZE__+$500)
        bne chunk
        lda address
        cmp #<__DRIVE_SIZE__
        bne chunk
        rts

; M-R stays within one page. Only expect CR after the full payload.
receive:lda #0
        sta STATUS
        sta index
        lda device
        jsr send
        lda #<read
        ldy #>read
        ldx #6
        jsr packet
        lda device
        jsr TALK
        lda #$6f
        jsr TKSA
byte:   jsr ACPTR
        ldx index
        sta $c000,x
        lda STATUS
        bne bad
        inc index
        cpx #40*BATCH-1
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

listen8:.byte "M-W",$77,0,1,$28
write:  .byte "M-W"
address:.word 0
read:   .byte "M-R"
origin: .byte 0
page:   .byte 0,40*BATCH
ptr:    .word 0
length: .byte 0
left:   .byte 0
index:  .byte 0
device: .byte 0
worker: .byte 0
row:    .byte 0
lines:  .byte 0
terminator:.byte 0
sample = host::sample
host_render = host::render
host_put = host::put
host_offset = host::offset
.export main, local, sample, done, ready, failure
.if !SOLO
.export launch, join, fetched, incoming, paint
.endif
