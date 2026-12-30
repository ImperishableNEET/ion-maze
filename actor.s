.equ hp,z+38
.equ flash,z+40
.equ sx,z+42
.equ sy,z+44
.equ size,z+46
.equ graphic,z+48
.equ blink,z+50

| Camera-space dot products, then a depth test against the live DDA.
projectbot:

| Each record is HP, flash timer, screen X/Y, scale, first tile, depth.
lea hp,%a1
move.w #0x9f0,%d1
move.w #0x780,%d2
bsr projectone
lea sentry,%a1
| The nearer portal can occupy the ray's single header slot and
| conceal the shutter depth. Cull its sentry from the west in that case.
cmp.w #7,gate
bhs.s projecteast
cmp.w #0xb00,X
bhs.s projecteast
clr.w 8(%a1)
move.w #32767,12(%a1)
tst.w 2(%a1)
beq.s westonly
subq.w #1,2(%a1)
bra.s westonly
projecteast:
move.w #0xd60,%d1
move.w #0x780,%d2
bsr projectone
westonly:
lea scout,%a1
move.w #0x208,%d1
move.w #0xa60,%d2
bsr projectone
| Sort front to back for hits, then render the nearest two in reverse.
lea hp,%a1
lea sentry,%a2
lea scout,%a3
bsr order
exg %a2,%a3
bsr order
exg %a1,%a2
exg %a2,%a3
bsr order
exg %a1,%a2
exg %a1,%a3
move.l %a1,front
move.l %a2,rear
| One pulse clock drives damage, muzzle, recoil and mirror, even on a tap.
tst.w cool
beq.s trigger
subq.w #1,cool
bne gone
trigger:
btst #4,last+1
beq gone
move.w #8,cool
bsr shoot
bne gone
movea.l rear,%a1
bra shoot
order:
move.w 12(%a1),%d0
cmp.w 12(%a2),%d0
bls.s ordered
exg %a1,%a2
ordered: rts
shoot:
move.w 8(%a1),%d0
beq.s miss
move.w #160,%d3
sub.w 4(%a1),%d3
mulu #6,%d0
cmp.w %d0,%d3
bhs.s miss
moveq #0,%d2
move.w %d3,%d2
divu 8(%a1),%d2
eor.b #7,%d2
subq.w #2,%d2
btst %d2,15(%a1)
beq.s miss
tst.w 2(%a1)
bne.s hit
subq.w #1,(%a1)
move.w #7,2(%a1)
move.w 8(%a1),%d0
bsr burst
hit: moveq #1,%d0
rts
miss: moveq #0,%d0
rts
.equ sentry,z+112
.equ scout,z+128
.equ front,z+144
.equ rear,z+148
projectone:
move.w #32767,12(%a1)
clr.w 8(%a1)
tst.w 2(%a1)
beq ready
subq.w #1,2(%a1)
ready:
tst.w 0(%a1)
bne alive
tst.w 2(%a1)
beq gone
alive:
move.w angle,%d0
lsl.w #2,%d0
lea aim,%a0
adda.w %d0,%a0

sub.w X,%d1

sub.w Y,%d2
move.w %d1,%d3
move.w %d2,%d4
muls (%a0),%d1
muls 2(%a0),%d2
add.l %d2,%d1
asr.l #8,%d1
cmp.w #64,%d1
blt gone
muls 2(%a0),%d3
muls (%a0),%d4
sub.l %d3,%d4
asr.l #8,%d4
muls #208,%d4
divs %d1,%d4
add.w #160,%d4
cmp.w #320,%d4
bhs gone
| Test each sprite strip against a four-pixel depth sample.
move.w %d1,%d2
add.w %d2,%d2
move.l #6144,%d0
divu %d1,%d0
cmp.w #16,%d0
bls scaled
moveq #16,%d0
scaled:
move.w %d0,%d3
add.w %d3,%d3
sub.w %d3,%d4
sub.w %d0,%d4
move.w %d4,4(%a1)
move.w %d0,%d3
lsr.w #1,%d3
add.w %d3,%d4
lea buffer,%a0
lea sampleoffsets(%pc),%a2
moveq #0,%d5
moveq #5,%d6
clipbot:
add.w %d5,%d5
move.w %d4,%d3
add.w %d3,%d3
move.w (%a2,%d3.w),%d3
cmp.w 20(%a0,%d3.w),%d2
bhs.s hiddenpart
tst.w deckmode
beq.s visiblepart
move.w %d4,%d3
and.w #-4,%d3
add.w %d3,%d3
move.w (%a2,%d3.w),%d3
cmp.w 8(%a0,%d3.w),%d1
bls.s hiddenpart
visiblepart:
bset #0,%d5
hiddenpart:
add.w %d0,%d4
dbra %d6,clipbot
move.w %d5,14(%a1)
beq gone
move.w 4(%a1),%d3
add.w %d0,%d3
add.w %d0,%d3
add.w %d0,%d3
lsr.w #2,%d3
mulu #26,%d3
adda.w %d3,%a0
tst.w 22(%a0)
beq.s solidtest
cmp.w 22(%a0),%d2
bhs gone
solidtest:
cmp.w #7,gate
bhs lineclear
cmp.w #10,16(%a0)
bne lineclear
cmp.w 14(%a0),%d2
bhi gone
lineclear:
move.w finez,%d2
mulu #832,%d2
divu %d1,%d2
cmp.w #51,%d2
bhi gone
move.w %d1,12(%a1)
move.w %d0,8(%a1)
move.w #108,%d4
add.w %d2,%d4
sub.w %d0,%d4
sub.w %d0,%d4
move.w tick,%d1
lsr.w #1,%d1
and.w #15,%d1
lea bob,%a0
move.b (%a0,%d1.w),%d1
ext.w %d1
add.w %d1,%d4
move.w %d4,6(%a1)
tst.w 2(%a1)
beq normal
burst:
moveq #7,%d1
sub.w 2(%a1),%d1
mulu #3,%d1
lsr.w #3,%d1
add.w #24,%d1
bra.s spritepose
normal:
move.w tick,%d1
lsr.w #2,%d1
and.w #7,%d1
cmpa.l #hp,%a1
beq.s spritepose
addq.w #8,%d1
cmpa.l #sentry,%a1
beq.s spritepose
addq.w #8,%d1
spritepose:
mulu #384,%d1
add.w #BOT,%d1
tileindex:
subq.w #1,%d0
mulu #24,%d0
add.w %d0,%d1
move.w %d1,10(%a1)
gone: rts
bob: .byte 0,1,2,3,4,3,2,1,0,-1,-2,-3,-4,-3,-2,-1

| Six hardware-shrunk strips above the 80 scenery strips.
.rept 48
.word 0
.endr
sampleoffsets:
.set offbot,0
.rept 80
.word offbot,offbot,offbot,offbot
.set offbot,offbot+26
.endr
.rept 48
.word 2054
.endr
showbot:

movea.l rear,%a1
move.w #161,%d5
bsr showone
movea.l front,%a1
move.w #167,%d5
showone:
move.w #0xfb00,%d6
cmpa.l #sentry,%a1
bne.s checkscout
move.w #0xfd00,%d6
checkscout:
cmpa.l #scout,%a1
bne.s placed
move.w #0xfe00,%d6
placed:
move.w %d5,%d1
add.w #0x8200,%d1
move.w %d1,(%a6)
move.w 8(%a1),%d0
beq hidebot
move.w #496,%d1
sub.w 6(%a1),%d1
lsl.w #7,%d1
| Trim unused tile rows so even two drones end before the weapon.
move.w %d0,%d2
addq.w #3,%d2
lsr.w #2,%d2
or.w %d2,%d1
move.w 14(%a1),%d3
moveq #0,%d4
.rept 6
btst #5,%d3
beq.s 1f
move.w %d1,(%a5)
bra.s 2f
1: move.w %d4,(%a5)
2: add.w %d3,%d3
.endr
move.w %d5,%d1
add.w #0x8400,%d1
move.w %d1,(%a6)
move.w 4(%a1),%d1
lsl.w #7,%d1
move.w %d0,%d2
lsl.w #7,%d2
.rept 6
move.w %d1,(%a5)
add.w %d2,%d1
.endr
move.w %d5,%d1
add.w #0x8000,%d1
move.w %d1,(%a6)
subq.w #1,%d0
lsl.w #8,%d0
or.w #255,%d0
.rept 6
move.w %d0,(%a5)
.endr
move.w %d5,%d1
lsl.w #6,%d1
move.w 10(%a1),%d0
moveq #5,%d2
stripbot:
move.w %d1,(%a6)
add.w #64,%d1
.rept 4
move.w %d0,(%a5)
move.w %d6,(%a5)
addq.w #1,%d0
.endr
dbra %d2,stripbot
rts
hidebot:
.rept 6
move.w %d0,(%a5)
.endr
rts
