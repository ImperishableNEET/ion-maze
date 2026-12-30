.global user
.equ finez,z+72


.include "sizes.inc"
.equ z,0x100c00
.equ gate,z+2
.equ lift,z+4
.equ last,z+6
.equ motion,z+8
.equ eyeaddr,z+10
.equ planeaddr,z+14
.equ ondeck,z+18
.equ level,z+20
.equ tick,z+22
.equ quality,z+24
.equ cost,z+26
.equ clock,z+28
.equ oldclock,z+30
.equ cool,z+32
.equ target,z+34
.equ bolt,z+36
.equ X,0x100000
.equ Y,X+2
.equ angle,X+4
.equ buffer,X+8
.long 0x10f300,0xc00402
.rept 23
.long fault
.endr
.long blank,timer,ack
.rept 36
.long fault
.endr
.ascii "NEO-GEO"
.byte 0
.word 0x7777
.long 0x500000,0x101000
.word 0x100
.byte 1,0
.long title,title,title
jmp user.l
jmp respond.l
jmp respond.l
jmp respond.l
.org 0x182
.word 0x4eb9,0x00c1,0x52da,0x4a80,0x6708,0x4eb9,0x00c1,0x52da,0x4e75
.org 0x200
title:
.ascii "ION MAZE        "
.long 0xffffffff,0,0,0
fault: bra fault
timer: move.w #2,0x3c000c
rte
ack: move.w #1,0x3c000c
rte
blank:
btst #7,0x10fd80
bne local
jmp 0xc00438
local:
addq.w #1,clock
move.w #4,0x3c000c
rte
respond: rts
user:
move.w #0x2700,%sr
move.b %d0,0x300001
cmp.b #2,0x10fdae
bhs game
jmp 0xc00444
game:
move.b #1,0x10fdb6
bset #7,0x10fd80
move.b %d0,0x3a001b
move.b %d0,0x3a000f
move.b %d0,0x3a0013
lea 0x3c0000,%a6
move.w #1,4(%a6)
move.w #0x8200,(%a6)
move.w #511,%d0
hide: move.w #0,2(%a6)
dbra %d0,hide
move.w #0x7000,(%a6)
move.w #1279,%d0
clear: move.w #0,2(%a6)
dbra %d0,clear
lea colors,%a0
lea 0x400000,%a1
move.w #4095,%d0
pal: move.w (%a0)+,(%a1)+
dbra %d0,pal
clr.w X+6
move.w #0x8001,(%a6)
move.w #159,%d0
zoom: move.w #0x03ff,2(%a6)
dbra %d0,zoom
move.w #0x8401,(%a6)
moveq #1,%d2
bank:
moveq #0,%d0
moveq #79,%d1
pos: move.w %d0,2(%a6)
add.w #512,%d0
dbra %d1,pos
dbra %d2,bank
bsr initgun
| Only every fourth strip samples headers. The other header types stay zero.
lea buffer+16,%a0
moveq #79,%d0
clearHeaders:
clr.w (%a0)
lea 26(%a0),%a0
dbra %d0,clearHeaders
reset:
move.w #-1,z+192
move.b %d0,0x300001
move.w #0x280,X
move.w #0x780,Y
lea z,%a0
moveq #39,%d0
wipe: clr.w (%a0)+
dbra %d0,wipe
clr.w extra
move.w #8,lift

move.w #3,hp
move.l #0x30000,sentry
move.l #0x30000,scout
clr.w stridephase
clr.w angle
lea maze,%a5
moveq #0,%d7
moveq #0,%d0
bra prepare
frame:
move.b %d0,0x300001
lea maze,%a5
move.b 0x300000,%d7
not.b %d7
| The spare port supplies simultaneous keyboard strafe, movement and use.
moveq #0,%d6
move.b 0x340000,%d6
not.b %d6
move.w %d6,extra
and.w #0x23,%d6
or.b %d6,%d7
| P2 C/D supply Q/R. Merge with P1 left/right so aliases never double turn.
move.w extra,%d6
lsr.w #4,%d6
and.w #12,%d6
or.b %d6,%d7
btst #0,0x380000
bne.s released
tst.b started
bne.s prepare
bra pause
released: clr.b started
prepare:
move.w %d7,%d0
not.w %d0
or.w last,%d0
not.w %d0
move.w %d7,last
btst #5,%d0
beq noaction
cmp.w #0x0c00,Y
blo door
cmp.w #0x0700,X
blo door
cmp.w #0x0900,X
bhs door
eori.w #8,target
bra noaction
door: eori.w #16,motion
noaction:
addq.w #1,tick
move.w tick,%d0
and.w #3,%d0
bne controls
move.w motion,%d0
cmp.w gate,%d0
beq elev
blo closing
addq.w #1,gate
bra elev
closing:
cmp.w #0xb00,X
blo shut
cmp.w #0xc00,X
blo elev
shut: subq.w #1,gate
elev:
move.w target,%d0
eori.w #8,%d0
cmp.w lift,%d0
beq controls
blo descend
addq.w #1,lift
bra controls
descend: subq.w #1,lift
controls:
move.w angle,%d0
move.w extra,%d6
btst #6,%d7
beq.s turning
or.w %d7,%d6
bra.s dir
turning:
btst #2,%d7
beq right
subq.w #1,%d0
right: btst #3,%d7
beq dir
addq.w #1,%d0
dir: and.w #127,%d0
move.w %d0,angle
add.w %d0,%d0
lea rays,%a4
adda.l %d0,%a4
bsr vector
| Choose the heading offset, using the existing unit vector table for
| diagonals so forward + strafe is not faster than straight movement.
and.w #12,%d6
move.w %d7,%d0
and.w #3,%d0
or.w %d0,%d6
lea offsets,%a0
move.b (%a0,%d6.w),%d0
cmp.b #127,%d0
beq draw
tst.b %d0
beq.s speed
add.w angle,%d0
and.w #127,%d0
add.w %d0,%d0
lea rays,%a0
adda.l %d0,%a0
move.b (%a0)+,%d2
ext.w %d2
move.b (%a0),%d3
ext.w %d3
speed:
addq.w #1,stridephase
btst #7,%d7
beq.s walk
addq.w #1,stridephase
add.w %d2,%d2
add.w %d3,%d3
walk:
move.w X,%d0
move.w Y,%d1
add.w %d2,%d0
bsr collide
bne slide
move.w %d0,X
slide: move.w X,%d0
add.w %d3,%d1
bsr collide
bne draw
move.w %d1,Y
draw:
move.w clock,oldclock
move.w #0x2000,%sr
lea buffer,%a3
lea depths,%a2
move.w X,%d0
move.w Y,%d1
bsr cell
lea (%a5,%d4.w),%a1
lea solidpaths,%a0
lsl.w #5,%d4
adda.w %d4,%a0
lsr.w #5,%d4
move.l %a0,z+88
bsr altitude
bsr smooth
| Recolour the floor panel lights while riding, even mid-travel.
move.w #0x0456,%d0
move.w #0x0334,%d1
cmp.b #9,(%a1)
bne.s floortone
move.w #0x0b72,%d0
move.w #0x0fc2,%d1
floortone:
move.w %d0,0x401c38
move.w %d1,0x401c3a
clr.w incline
cmp.w #0xa00,X
blo.s rampdone
cmp.w #0x200,Y
blo.s rampdone
cmp.w #0x400,Y
bhs.s rampdone
move.w angle,%d1
sub.w #48,%d1
cmp.w #32,%d1
bhi.s rampdone
move.w #1,incline
move.l %a1,%d4
sub.l %a5,%d4
lea ramp+87040,%a1
adda.w %d4,%a1
rampdone:
moveq #0,%d0
move.w finez,%d0
move.w %d0,%d1
and.w #7,%d1
mulu #12800,%d1
lsr.w #3,%d0
lsl.w #8,%d0
lsl.w #1,%d0
lea planes+4096,%a0
adda.l %d1,%a0
suba.w %d0,%a0
move.l %a0,planeaddr
moveq #0,%d0
move.w finez,%d0
lsl.w #3,%d0
lea elevationTable,%a0
move.l (%a0,%d0.w),eyeaddr
move.w 4(%a0,%d0.w),z+214
lea starts,%a2
moveq #0,%d0
move.b X+1,%d0
mulu #640,%d0
adda.l %d0,%a2
lea starts,%a5
moveq #0,%d0
move.b Y+1,%d0
mulu #640,%d0
adda.l %d0,%a5
move.w Y,%d0
lsr.w #4,%d0
move.w %d0,yphase

move.w z,deckmode
cmp.w #8,deckmode
bne.s nodeckmode
tst.w ondeck
bne.s yesdeckmode
nodeckmode: clr.w deckmode
yesdeckmode:
move.w 6(%a6),z+64
| Reuse the last projected scene when all view parameters match.
move.l X,%d0
cmp.l z+192,%d0
bne.s recast
move.w angle,%d1
cmp.w z+196,%d1
bne.s recast
move.l gate,%d1
cmp.l z+198,%d1
bne.s recast
move.w finez,%d1
cmp.w z+202,%d1
bne.s recast
move.w z,%d1
cmp.w z+204,%d1
beq.w upload
recast:
move.l %d0,z+192
move.w angle,z+196
move.l gate,z+198
move.w finez,z+202
move.w z,z+204
movea.l z+88,%a6
lea pairs,%a1
moveq #0,%d7
move.b X+1,%d7
swap %d7
lsr.l #4,%d7
moveq #0,%d0
move.b Y+1,%d0
swap %d0
lsr.l #4,%d0
movea.l %d0,%a4
move.w angle,%d0
move.w %d0,%d1
lsr.w #5,%d1
addq.w #4,%d1
move.w %d1,0x2ffff0
and.l #31,%d0
swap %d0
lsr.l #1,%d0
lea 0x200000,%a0
adda.l %d0,%a0
move.w #0x2700,%sr
move.l %sp,z+180
lea 30720(%a0),%sp
jmp (%a0)
wallcomplete:
movea.l z+180,%sp
move.w #0x2000,%sr
move.w z+214,0x2ffff0
upload: lea 0x3c0000,%a6

| Fill the hidden sprite bank before VBlank, then swap only SCB3.
lea buffer,%a3
moveq #64,%d0
tst.w X+6
beq startupload
add.w #5120,%d0
startupload:
move.w 6(%a6),z+66
lea floorcoords,%a4
move.w angle,%d2
mulu #80,%d2
adda.l %d2,%a4
move.l %a4,groundptr
lea 2(%a6),%a5
bsr setupplanes
tst.w deckmode
beq.s standard
cmp.w #64,finez
bne.s 9f
jmp fusedDeck
9:
standard:
lea buffer+2080,%a2
bra.s sendspan
nextspan:
lea 24(%a4),%a4
lea 20(%a3),%a3
add.w #64,%d0
cmpa.l %a2,%a3
blo.s sendspan
bra.w sentall
sendspan:
move.w %d0,(%a6)
movea.l (%a3)+,%a0
move.w (%a3)+,%d1
move.w 28(%a0),%d6

jmp (transfer_code,%pc,%d6.w)
.include "transfers.inc"
sentall:
move.w 6(%a6),z+68
tst.w deckmode
bne upperpass
tst.w incline
beq.s flat
bsr climb
bra.s actor
flat: bsr layers
actor: bra actors
upperpass:
bsr platform
bra.w actors
actors: bsr projectbot
bsr reflection
measured:
move.w 6(%a6),z+70
move.w #0x2700,%sr
move.w clock,%d0
sub.w oldclock,%d0
move.w %d0,cost
move.w #7,12(%a6)
stop #0x2000
move.w #0x2700,%sr
move.w #0xf80e,%d0
moveq #0,%d1
tst.w X+6
beq flip
exg %d0,%d1
flip:
lea 2(%a6),%a5
move.w #0x8201,(%a6)
.rept 80
move.w %d0,(%a5)
.endr
.rept 80
move.w %d1,(%a5)
.endr
bsr showbot
bsr showsuit
bsr showgun
move.w tick,%d0
lsr.w #2,%d0
and.w #30,%d0
move.w glow(%pc,%d0.w),%d1
cmp.w #6,cool
blo.s lit
move.w #0x0fb5,%d1
lit:
move.w %d1,0x401c1e
move.w %d1,0x401c3e
move.w %d1,0x401c5e
eori.w #1,X+6
bra frame
glow:
.word 0x0157,0x0168,0x0179,0x018a,0x029b,0x02ac,0x03bd,0x04de
.word 0x06ef,0x04de,0x03bd,0x02ac,0x029b,0x018a,0x0179,0x0168
| Undo the camera quadrant, leaving 32 unique headings for square panels.
setupplanes:
move.w X,%d2
move.w Y,%d3
move.w angle,%d1
btst #6,%d1
beq.s halfturn
neg.w %d2
neg.w %d3
halfturn:
btst #5,%d1
beq.s quarter
neg.w %d2
exg %d2,%d3
quarter:
| Keep two packed coordinates. Word overflow wraps the texture.
move.w %d2,%d5
move.w %d3,%d4
addq.w #2,%d5
lsr.w #2,%d5
and.w #63,%d5
lsl.w #4,%d4
sub.w %d5,%d4
add.w #32,%d4
and.w #4032,%d4
or.w %d4,%d5
lsl.w #4,%d5
| 128 x 128 positions and four slope slots per near page.
addq.w #1,%d2
lsr.w #1,%d2
and.w #127,%d2
lsl.w #6,%d3
sub.w %d2,%d3
add.w #64,%d3
and.w #16256,%d3
or.w %d3,%d2
lsl.w #2,%d2
and.w #31,%d1
lea lastphase,%a4
cmp.w #31,%d1
beq.s phaseok
mulu #1920,%d1
lea 0x2f1780,%a4
adda.l %d1,%a4
phaseok:
rts
vector:
move.b (%a4)+,%d2
ext.w %d2
move.b (%a4)+,%d3
ext.w %d3
rts
cell:
move.w %d1,%d4
lsr.w #8,%d4
lsl.w #4,%d4
move.w %d0,%d5
lsr.w #8,%d5
add.w %d5,%d4
move.b (%a5,%d4.w),%d5
rts
.include "layers.s"
.include "actor.s"
.include "gun.s"
wallattrs: .incbin "walls.bin"
.include "reflection.s"
.include "controls.s"
.equ groundptr,z+52
.equ count,z+56
.include "feature.inc"
.include "solidpaths.inc"
trim: .incbin "trim.bin"
upperEdge: .incbin "upper.bin"
underEdge: .incbin "underside.bin"
underExit: .incbin "exit.bin"
elevationTable: .incbin "elevation.bin"
aim: .incbin "aim.bin"
planes: .incbin "planes.bin"
colors: .incbin "pal.bin"
maze: .incbin "map.bin"
rays: .incbin "cast.bin"
.balign 16384
lookup: .incbin "lookup.bin"
.even

pairs: .incbin "pairs.bin"
wallOffsets: .incbin "offsets.bin"
depths: .incbin "depth.bin"
starts: .incbin "start.bin"
floorcoords: .incbin "floor.bin"








ramp: .incbin "ramp.bin"


lastphase: .incbin "lastphase.bin"




fusedDeck:
lea upperEdge,%a2
lea deckLookup,%a1
moveq #79,%d7
deckGroup:
move.w 8(%a3),%d6
lsr.w #4,%d6
moveq #0,%d4
move.b (%a2,%d6.w),%d4
deckSend:
move.w %d0,(%a6)
movea.l (%a3)+,%a0
move.w (%a3)+,%d1
move.w 28(%a0),%d6
move.w (%a1,%d6.w),%d6
jmp (capJump,%pc,%d6.w)
capJump:
deckNext:
lea 24(%a4),%a4
lea 20(%a3),%a3
add.w #64,%d0
subq.w #1,%d7
bmi.s deckDone
bra.w deckGroup
deckDone:
move.w 6(%a6),z+68
jmp actors

.include "deck.inc"


.include "kernels.inc"
